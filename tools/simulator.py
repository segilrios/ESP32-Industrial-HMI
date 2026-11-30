#!/usr/bin/env python3
"""Simulador de banco: Modbus TCP limitado y vista web local, sin dependencias."""
import argparse
import json
import socketserver
import struct
import threading
import time
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'firmware' / 'data'
COMMANDS = {'start': 1, 'stop': 2, 'left': 3, 'right': 4, 'setpoint': 7}


def frequency_decihz(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError('invalid frequency')
    scaled = Decimal(str(value)) * 10
    if not scaled.is_finite() or not 0 <= scaled <= 600 or scaled != scaled.to_integral_value():
        raise ValueError('invalid frequency')
    return int(scaled)

class Plant:
    def __init__(self, enable=False):
        self.lock = threading.RLock()
        self.r = [0] * 20
        self.r[19] = 2
        self.local_enable = enable
        self.last_heartbeat = None
        self.last_tick = time.monotonic()

    def ack_settled(self):
        return ((self.r[1] == 0 and self.r[16] == 0)
                or (self.r[1] == self.r[16] != 0 and self.r[17] != 0))

    def reinitialize(self):
        with self.lock:
            command_id, prior_ack, prior_result = self.r[1], self.r[16], self.r[17]
            self.r[8:10] = [0, 0]
            self.r[10:16] = [0, 0, int(self.local_enable), 0, 0, 0]
            self.r[16] = command_id
            if command_id == 0:
                self.r[17] = 0
            elif command_id == prior_ack:
                self.r[17] = prior_result
            else:
                self.r[17] = 6
            self.r[18] = 0
            self.r[19] = 2
            self.last_heartbeat = None
            self.last_tick = time.monotonic()

    def update(self):
        with self.lock:
            now = time.monotonic()
            ticks = int((now - self.last_tick) / .25)
            self.r[18] = int(self.local_enable and self.last_heartbeat is not None and now-self.last_heartbeat < 3)
            self.r[12] = int(self.local_enable)
            self.r[14] = int(self.last_heartbeat is None or now-self.last_heartbeat >= 3)
            if not self.r[18]: self.r[8] = 0
            code, ident, value = self.r[:3]
            if ident and ident != self.r[16]:
                self.r[16], self.r[17] = ident, 1
                if code == 2: self.r[8] = 0
                elif not self.r[18]: self.r[17] = 2
                elif code == 1:
                    if self.r[9] in (1, 2): self.r[8] = 1
                    else: self.r[17] = 5
                elif code in (3,4): self.r[8],self.r[9] = 0,code-2
                elif code == 7 and value <= 600: self.r[11] = value
                else: self.r[17] = 3 if code == 7 else 4
            if ticks:
                self.last_tick += ticks*.25
                self.r[15] = (self.r[15]+ticks)%65536
            self.r[10] = 0
            self.r[13] = 0

    def write(self, start, values):
        with self.lock:
            if (start,len(values)) not in ((0,3),(3,1)): raise ValueError('rango protegido por simulador')
            if start==3 and values[0]!=self.r[3]: self.last_heartbeat=time.monotonic()
            self.r[start:start+len(values)]=values
            self.update()

    def pdu(self, p):
        if not p: return b'\x80\x03'
        fc=p[0]
        try:
            if fc==3 and len(p)==5:
                start,count=struct.unpack('>HH',p[1:]); self.update()
                if not 1<=count<=125: return bytes([fc|128,3])
                if start+count>20: return bytes([fc|128,2])
                with self.lock: return bytes([3,count*2])+struct.pack('>'+'H'*count,*self.r[start:start+count])
            if fc==16 and len(p)>=6:
                start,count,bc=struct.unpack('>HHB',p[1:6]);
                if not 1<=count<=123 or bc!=count*2 or len(p)!=6+bc: return bytes([fc|128,3])
                self.write(start,list(struct.unpack('>'+'H'*count,p[6:])))
                return p[:5]
            return bytes([fc|128,3 if fc in (3,16) else 1])
        except (ValueError,struct.error): return bytes([fc|128,2])

class ModbusHandler(socketserver.BaseRequestHandler):
    def readn(self,n):
        data=b''
        while len(data)<n:
            b=self.request.recv(n-len(data))
            if not b: return None
            data+=b
        return data
    def handle(self):
        self.request.settimeout(3)
        try:
            while (h:=self.readn(7)) is not None:
                tx,proto,n,unit=struct.unpack('>HHHB',h)
                if proto or not 2<=n<=254: return
                p=self.readn(n-1)
                if p is None: return
                reply=self.server.plant.pdu(p)
                self.request.sendall(struct.pack('>HHHB',tx,0,len(reply)+1,unit)+reply)
        except (OSError,TimeoutError): return

class ModbusServer(socketserver.ThreadingTCPServer):
    allow_reuse_address=True
    daemon_threads=True

class WebHandler(BaseHTTPRequestHandler):
    def reply(self,code,d):
        body=json.dumps(d).encode(); self.send_response(code); self.send_header('Content-Type','application/json'); self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
    def do_GET(self):
        if self.path=='/api/status':
            p=self.server.plant
            with p.lock:
                p.write(3,[(p.r[3]+1)%65536]);r=p.r
                self.reply(200,dict(connected=True,plc_live=True,commands_enabled=bool(r[18]) and p.ack_settled(),uncertain=not p.ack_settled(),pending_id=0,latency_ms=0,age_ms=0,running=bool(r[8]),direction=r[9],frequency_hz=r[11]/10,inputs=r[12],drive_io_binding_enabled=bool(r[13]),alarm=r[14],ack_id=r[16],result=r[17],remote_enable=bool(r[18]),protocol_version=2));return
        files={'/':('index.html','text/html'),'/style.css':('style.css','text/css'),'/app.js':('app.js','application/javascript')}
        if self.path not in files: self.send_error(404);return
        f,t=files[self.path];b=(ROOT/f).read_bytes();self.send_response(200);self.send_header('Content-Type',t+'; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_POST(self):
        if self.path!='/api/commands': self.reply(404,{'error':'Ruta no encontrada'});return
        if self.headers.get('X-HMI-Request')!='1' or not self.headers.get('Content-Type','').startswith('application/json'): self.reply(415,{'error':'JSON requerido'});return
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=256: raise ValueError()
            d=json.loads(self.rfile.read(n));cmd=d['command'];code=COMMANDS[cmd]
            v=frequency_decihz(d.get('value')) if code==7 else 0
        except (ValueError,KeyError,TypeError,AttributeError): self.reply(422,{'error':'Comando o valor inválido'});return
        p=self.server.plant
        with p.lock:
            p.update()
            if not p.r[18]: self.reply(403,{'error':'Permiso local ausente'});return
            if not p.ack_settled(): self.reply(409,{'error':'Comando pendiente o incierto; verificar localmente'});return
            ident=p.r[16]%65535+1;p.write(0,[code,ident,v if code==7 else 0]);self.reply(202,{'accepted':True,'id':ident,'state':'pending'})

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--modbus-port',type=int,default=1502);ap.add_argument('--web-port',type=int,default=8080);ap.add_argument('--bind',default='127.0.0.1');ap.add_argument('--enable',action='store_true');ap.add_argument('--modbus-only',action='store_true');a=ap.parse_args()
    if a.bind!='127.0.0.1' and not a.modbus_only: ap.error('Vista web solo en loopback; use --modbus-only para pruebas LAN aisladas')
    p=Plant(a.enable);mb=ModbusServer((a.bind,a.modbus_port),ModbusHandler);mb.plant=p
    print(f'Modbus simulado: {a.bind}:{a.modbus_port}',flush=True)
    if a.modbus_only: mb.serve_forever();return
    threading.Thread(target=mb.serve_forever,daemon=True).start()
    web=ThreadingHTTPServer((a.bind,a.web_port),WebHandler);web.plant=p;print(f'Vista local simulada: http://{a.bind}:{a.web_port}',flush=True)
    try: web.serve_forever()
    except KeyboardInterrupt: pass
    finally: web.server_close();mb.shutdown();mb.server_close()
if __name__=='__main__': main()
