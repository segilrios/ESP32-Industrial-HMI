# Referencias y trabajos previos

Consultados mediante fuentes públicas el 25-11-2026. No se descargó ni incorporó código de estos proyectos. Verificar licencias, versiones y reproducibilidad antes de reutilizar.

The S7-1200 sources below are historical material for the previous target and do not verify compatibility with the confirmed Siemens S7-1500 CPU 1516-3 PN/DP (order no. 6ES7 516-3AN02-0AB0). The TIA Portal version, CPU firmware, and applicable MB_SERVER variant/configuration remain unconfirmed; verify them before final PLC-side/TIA instructions.

| Fuente | Aporte | Diferencia |
|---|---|---|
| [bchien52/iiot-final](https://github.com/bchien52/iiot-final) | Previous-target example: S7-1200, ESP32, Modbus TCP, FreeRTOS, conveyor, and dashboard | ThingsBoard/MQTT; here the server resides on the ESP32 |
| [RHKOLTE/DVP-12SE-ESP32](https://github.com/RHKOLTE/DVP-12SE-ESP32) | ESP32 como panel web Modbus TCP local | PLC Delta, no Siemens |
| [Cost-Effective IIoT Gateway Development Using ESP32 for Industrial Applications](https://www.engj.org/index.php/ej/article/view/4584) | Antecedente académico de gateway IIoT económico con ESP32 | Gateway y evaluación propios, no equivalentes a nuestra HMI |
| [Siemens MB_SERVER, S7-1200 manual](https://docs.tia.siemens.cloud/r/simatic_s7_1200_manual_collection_enus_20/communication-processor-and-modbus-tcp/modbus-communication/modbus-tcp/modbus-tcp-instructions/mb_server-communicate-using-profinet-as-modbus-tcp-server-instruction) | Historical S7-1200 server-block reference: FC03/06/16, connection, and register area | Previous target only; not compatibility evidence for the S7-1500 CPU. Verify the exact version. |
| [Siemens legacy MB_SERVER, S7-1200](https://docs.tia.siemens.cloud/r/simatic_s7_1200_manual_collection_eses_20/communication-processor-and-modbus-tcp/legacy-modbus-tcp-communication/legacy-modbus-tcp-instructions/mb_server-communicate-using-profinet-as-modbus-tcp-server) | Historical alternative configuration reference for the previous S7-1200 target | Unvalidated for the S7-1500 target; do not interchange signatures between versions. |

## Recursos técnicos para desarrollo (enlaces de consulta)
- [Modbus specifications](https://www.modbus.org/modbus-specifications): PDU, MBAP y excepciones.
- [ESP-Modbus](https://github.com/espressif/esp-modbus): migración futura a biblioteca oficial.
- [eModbus](https://github.com/eModbus/eModbus): alternativa Arduino.
- [Arduino ESP32](https://github.com/espressif/arduino-esp32): WiFi, WebServer, LittleFS.
- [ArduinoJson](https://arduinojson.org/v7/): serialización y parsing.
- [Siemens HMI web, EPN](https://bibdigital.epn.edu.ec/handle/15000/25018) e [integración PLC ESP32 HMI](https://doi.org/10.33795/elkolind.v10i2.3254): antecedentes indicados en la investigación previa; verificar ficha y texto completo antes de citarlos académicamente.

## Síntesis
The historical S7-1200/ESP32 sources and Delta panel reference provide prior context only; they do not establish compatibility with the confirmed S7-1500 CPU or prototype performance. The proposed contribution is integrating these ideas with a standalone mobile interface, confirmed command contract, and future reusable configuration.
