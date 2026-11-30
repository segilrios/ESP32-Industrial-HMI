# API and protocol V2

The ESP32 serves the local HTTP API with Basic Auth. The loopback simulator has no authentication. Static files are `/`, `/style.css`, and `/app.js`; status responses use `Cache-Control: no-store`.

## Status

`GET /api/status` returns connection and safety state: `connected`, `plc_live`, `commands_enabled`, `uncertain`, `pending_id`, `latency_ms`, and `age_ms`. When PLC data has been read, it also returns `running` (logical PLC state only), `direction` (0 unselected, 1 left, 2 right), `frequency_hz` (PLC setpoint in engineering Hz), `inputs`, `drive_io_binding_enabled`, `alarm`, `ack_id`, `result`, `remote_enable`, and `protocol_version`.

`frequency_hz` is the requested setpoint echoed by the PLC, not measured motor speed. The physical V20 I/O binding remains disabled; no drive feedback or physical output is represented.

## Commands

`POST /api/commands` requires `Content-Type: application/json` and `X-HMI-Request: 1`.

Supported requests:

```json
{"command":"start"}
{"command":"stop"}
{"command":"left"}
{"command":"right"}
{"command":"setpoint","value":45.5}
```

The setpoint is a JSON number from 0 to 60 Hz in 0.1 Hz increments. The ESP32 encodes it as 0..600 deci-Hz in the WORD command value. The PLC owns any future conversion to the V20's analog-reference representation; this prototype does not perform or bind that physical conversion.

HTTP 202 returns `{"accepted":true,"id":1,"state":"pending"}` and means the request was transmitted for PLC acknowledgement, not that the drive or motor moved. The ESP32 considers a command settled only when both `ack_id` matches the command ID and `result` is nonzero; result 0 is unresolved/unknown and must not be treated as an acknowledgement. Results are: 1 accepted, 2 no local permission, 3 frequency range, 4 unknown command, 5 direction not selected, and 6 a command already in flight at PLC startup was ignored without execution. Start requires a selected direction; changing direction stops the logical run state. HTTP 400 indicates malformed JSON, 401 missing authentication, 403 disabled commands, 409 pending/uncertain command, 413 oversized request, 415 invalid headers, 422 invalid command/value, 502 ambiguous write, and 503 unavailable PLC/permission. Never retry an ambiguous write automatically.

## Modbus register contract

The ESP32 reads the fixed 20-WORD map using FC03, writes the heartbeat at zero-based offset 3 using FC16, and writes a command tuple `(code, ID, value)` at offsets 0..2 using FC16. IDs are nonzero and advance from the last PLC ACK. Protocol version is 2. Reserved offset 10 carries no feedback; offset 13 is `drive_io_binding_enabled` and remains 0. The map is defined in `plc/register_map.csv`.
