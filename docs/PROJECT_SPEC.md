# Especificación del proyecto

## Problema y propuesta
The project targets the confirmed Siemens S7-1500 CPU 1516-3 PN/DP (order no. 6ES7 516-3AN02-0AB0). The ESP32 is the standalone web server and HMI/API host, and the intended Modbus TCP client; process logic remains in the PLC. The contribution is integrating the HMI layer and evolving toward generic configuration and multiple devices; no scientific novelty is claimed. Any earlier S7-1200-specific web-server statement does not establish equivalent behavior on the S7-1500; no S7-1500 web-server capability is assumed.

## Objetivo general
Diseñar, implementar y evaluar una plataforma de supervisión y control de alto nivel, económica y local, sobre ESP32 para uno o varios PLC.

## Arquitectura
```
Celular / PC -> Wi-Fi router -> ESP32 (HTTP, API, cache, Modbus client)
                                      |
                            Wi-Fi / router Ethernet
                                      |
                              S7-1500 CPU 1516-3 PN/DP
                                      |
                         lógica de proceso y enclavamientos
```
The browser never connects directly to Modbus. The ESP32 sends requests; the PLC validates and acknowledges them. The V20 dashboard models logical run, direction, and frequency setpoint state only; physical drive I/O remains disabled and no motor motion is represented. V4 separates the mobile Wi-Fi AP from industrial Ethernet (W5500 or integrated Ethernet), without bridging or NAT.

PLC-side/TIA status: the TIA Portal version, CPU firmware, and applicable MB_SERVER variant/configuration are unconfirmed and must be established before final PLC-side/TIA instructions. Existing S7-1200 guidance in `plc/CONFIG_TIA.md` is unvalidated for this target. The operator confirmed V20 macro Cn007 (external digital inputs and analog reference), but PLC I/O modules, analog scaling/calibration, addresses, terminals, and wiring remain unconfirmed; do not infer them.

## Requisitos
| ID | Requisito | Versión |
|---|---|---|
| R01 | Comunicación FC03/FC16 con PLC configurado | V1 |
| R02 | Web local responsive sin CDN | V1 |
| R03 | Estado lógico PLC, dirección y consigna de frecuencia en Hz | V1 |
| R04 | Solicitudes de arranque/parada, izquierda/derecha y consigna con ACK del PLC | V1 |
| R05 | Caché, datos obsoletos, heartbeat, reconexión | V1 |
| R06 | Autenticación de laboratorio y permiso local | V1 |
| R07 | Diagnóstico básico de enlace, ACK y permiso | V1 |
| R08 | Alarmas e historial de eventos extendido | V2 |
| R09 | Persistencia de configuración, API de tags permitidos | V3 |
| R10 | Dos PLC, planificador de polling, editor HMI | V3 |
| R11 | Ethernet + Wi-Fi AP autónomo | V4 |
| R12 | Roles, gestión de credenciales, TLS/segmentación | antes de uso real |

## Decisiones de implementación
- Arduino/PlatformIO, confirmed ESP32 DevKitC target, LittleFS, WebServer, ArduinoJson 7. Dependencies are partially pinned; record exact versions after compilation.
- Se sustituyó eModbus del plan conceptual por cliente mínimo FC03/FC16 para un borrador autocontenido y fácil de auditar. Abre una conexión por transacción; migrar a eModbus/ESP-Modbus y conexiones persistentes si se justifica. No hay soporte Modbus general ni multitarea todavía.
- Polling 500 ms, heartbeat 1000 ms, validez de cache 1800 ms, timeout PLC 3 s. El loop es síncrono; los tiempos son objetivos/configuraciones, no garantías.
- One PLC and a fixed 20-WORD contract; protocol version 2 uses deci-Hz for the frequency setpoint. No 32-bit REAL is used in V1.
- The ESP32 does not retry writes or assume execution from a Modbus response; it checks the PLC ACK. Start requires a selected direction, and changing direction stops the logical run state. Restart/ID coordination tests remain pending.
- V20 macro Cn007 is confirmed, but physical digital/analog I/O binding remains disabled until modules, scaling, addresses, terminals, wiring, and target-specific TIA details are verified. The PLC-side draft stores engineering units only; it does not generate a V20 analog reference or physical direction signals.

## Entregables de proyecto final
Firmware reproducible, proyecto TIA compilado, HMI móvil, mapa de registros, esquemas, reporte de resultados, manual de usuario, video y repositorio. Solo se entregan borradores y simulador en este punto.
