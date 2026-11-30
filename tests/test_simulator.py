import sys
import pathlib
import unittest
import threading
import struct
import time
import urllib.request
import urllib.error
import json

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from simulator import Plant, ModbusServer, ModbusHandler, WebHandler, ThreadingHTTPServer
from probe import read, exchange


class TestPlant(unittest.TestCase):
    def setUp(self):
        self.p = Plant(True)

    def test_requires_heartbeat(self):
        self.p.write(0, [1, 1, 0])
        self.assertEqual(self.p.r[17], 2)
        self.assertEqual(self.p.r[8], 0)

    def test_direction_required_and_change_stops_run(self):
        self.p.write(3, [1])
        self.p.write(0, [1, 1, 0])
        self.assertEqual(self.p.r[17], 5)
        self.assertEqual(self.p.r[8], 0)

        self.p.write(0, [3, 2, 0])
        self.assertEqual(self.p.r[9], 1)
        self.assertEqual(self.p.r[8], 0)
        self.p.write(0, [1, 3, 0])
        self.assertEqual(self.p.r[8], 1)

        self.p.write(0, [4, 4, 0])
        self.assertEqual(self.p.r[9], 2)
        self.assertEqual(self.p.r[8], 0)

    def test_duplicate_command_id_is_ignored(self):
        self.p.write(3, [1])
        self.p.write(0, [3, 1, 0])
        self.p.write(0, [1, 2, 0])
        self.assertEqual(self.p.r[8], 1)
        self.p.write(0, [2, 2, 0])
        self.assertEqual(self.p.r[8], 1)
        self.p.write(0, [2, 3, 0])
        self.assertEqual(self.p.r[8], 0)

    def test_reinitialize_ignores_in_flight_command(self):
        self.p.r[16:18] = [11, 1]
        self.p.r[0:3] = [7, 12, 450]

        self.p.reinitialize()

        self.assertEqual(self.p.r[16], 12)
        self.assertEqual(self.p.r[17], 6)
        self.assertEqual(self.p.r[8], 0)
        self.assertEqual(self.p.r[11], 0)
        self.p.update()
        self.assertEqual(self.p.r[17], 6)
        self.assertEqual(self.p.r[11], 0)

    def test_reinitialize_preserves_result_for_already_acknowledged_id(self):
        self.p.r[0:3] = [1, 12, 0]
        self.p.r[16:18] = [12, 5]

        self.p.reinitialize()

        self.assertEqual(self.p.r[16], 12)
        self.assertEqual(self.p.r[17], 5)
        self.p.update()
        self.assertEqual(self.p.r[17], 5)

    def test_reinitialize_with_zero_command_id_has_no_result(self):
        self.p.r[16:18] = [12, 1]
        self.p.r[1] = 0

        self.p.reinitialize()

        self.assertEqual(self.p.r[16], 0)
        self.assertEqual(self.p.r[17], 0)

    def test_frequency_range(self):
        self.p.write(3, [1])
        self.p.write(0, [7, 1, 600])
        self.assertEqual(self.p.r[11], 600)
        self.p.write(0, [7, 2, 601])
        self.assertEqual(self.p.r[17], 3)
        self.assertEqual(self.p.r[11], 600)

    def test_timeout_stops_logical_run(self):
        self.p.write(3, [1])
        self.p.write(0, [3, 1, 0])
        self.p.write(0, [1, 2, 0])
        self.p.last_heartbeat = time.monotonic() - 4
        self.p.update()
        self.assertEqual(self.p.r[8], 0)
        self.assertEqual(self.p.r[18], 0)

    def test_physical_binding_and_reserved_feedback_are_zero(self):
        self.p.write(3, [1])
        self.p.write(0, [3, 1, 0])
        self.p.write(0, [1, 2, 0])
        self.assertEqual(self.p.r[10], 0)
        self.assertEqual(self.p.r[13], 0)

    def test_status_register_protected_in_sim(self):
        with self.assertRaises(ValueError):
            self.p.write(8, [1])

    def test_zero_result_for_nonzero_matching_id_is_unresolved(self):
        self.p.r[1] = 12
        self.p.r[16] = 12
        self.p.r[17] = 0
        self.assertFalse(self.p.ack_settled())

    def test_tcp(self):
        with ModbusServer(('127.0.0.1', 0), ModbusHandler) as server:
            server.plant = self.p
            threading.Thread(target=server.serve_forever, daemon=True).start()
            port = server.server_address[1]
            try:
                registers = read('127.0.0.1', port)
                self.assertEqual(registers[19], 2)
                exchange('127.0.0.1', port, struct.pack('>BHHBH', 16, 3, 1, 2, 1))
                exchange('127.0.0.1', port, struct.pack('>BHHBHHH', 16, 0, 3, 6, 7, 1, 575))
                self.assertEqual(read('127.0.0.1', port)[11], 575)
                with self.assertRaises(IOError):
                    read('127.0.0.1', port, 19, 2)
            finally:
                server.shutdown()

    def test_http_commands_acknowledge_logical_state(self):
        with ThreadingHTTPServer(('127.0.0.1', 0), WebHandler) as server:
            server.plant = self.p
            threading.Thread(target=server.serve_forever, daemon=True).start()
            base = f'http://127.0.0.1:{server.server_port}'
            try:
                with urllib.request.urlopen(base + '/') as response:
                    self.assertIn(b'SINAMICS V20', response.read())

                with urllib.request.urlopen(base + '/api/status') as response:
                    status = json.load(response)
                self.assertTrue(status['commands_enabled'])
                self.assertEqual(status['protocol_version'], 2)
                self.assertFalse(status['drive_io_binding_enabled'])
                self.assertNotIn('mode', status)
                self.assertNotIn('level', status)

                def post(command, value=None):
                    body = {'command': command}
                    if value is not None:
                        body['value'] = value
                    request = urllib.request.Request(
                        base + '/api/commands',
                        data=json.dumps(body).encode(),
                        headers={
                            'Content-Type': 'application/json',
                            'X-HMI-Request': '1'
                        }
                    )
                    return urllib.request.urlopen(request)

                with post('left') as response:
                    left_ack = json.load(response)
                    self.assertEqual(response.status, 202)
                self.assertEqual(self.p.r[16], left_ack['id'])
                self.assertEqual(self.p.r[9], 1)

                with post('start') as response:
                    start_ack = json.load(response)
                self.assertEqual(self.p.r[16], start_ack['id'])
                self.assertEqual(self.p.r[17], 1)
                self.assertEqual(self.p.r[8], 1)

                with post('right') as response:
                    json.load(response)
                self.assertEqual(self.p.r[9], 2)
                self.assertEqual(self.p.r[8], 0)

                with post('setpoint', 57.5) as response:
                    setpoint_ack = json.load(response)
                self.assertEqual(self.p.r[16], setpoint_ack['id'])
                self.assertEqual(self.p.r[11], 575)

                with urllib.request.urlopen(base + '/api/status') as response:
                    status = json.load(response)
                self.assertEqual(status['direction'], 2)
                self.assertEqual(status['frequency_hz'], 57.5)
                self.assertEqual(status['ack_id'], setpoint_ack['id'])
                self.assertEqual(status['result'], 1)

                with post('setpoint', 0) as response:
                    zero_ack = json.load(response)
                self.assertEqual(self.p.r[16], zero_ack['id'])
                self.assertEqual(self.p.r[11], 0)

                with self.assertRaises(urllib.error.HTTPError) as error:
                    post('setpoint', 60.1)
                self.assertEqual(error.exception.code, 422)
                error.exception.close()
                with self.assertRaises(urllib.error.HTTPError) as error:
                    post('setpoint', 45.55)
                self.assertEqual(error.exception.code, 422)
                error.exception.close()
            finally:
                server.shutdown()

    def test_http_commands_require_local_permission(self):
        plant = Plant(False)
        with ThreadingHTTPServer(('127.0.0.1', 0), WebHandler) as server:
            server.plant = plant
            threading.Thread(target=server.serve_forever, daemon=True).start()
            base = f'http://127.0.0.1:{server.server_port}'
            try:
                request = urllib.request.Request(
                    base + '/api/commands',
                    data=json.dumps({'command': 'start'}).encode(),
                    headers={
                        'Content-Type': 'application/json',
                        'X-HMI-Request': '1'
                    }
                )
                with self.assertRaises(urllib.error.HTTPError) as error:
                    urllib.request.urlopen(request)
                self.assertEqual(error.exception.code, 403)
                error.exception.close()
            finally:
                server.shutdown()


if __name__ == '__main__':
    unittest.main()
