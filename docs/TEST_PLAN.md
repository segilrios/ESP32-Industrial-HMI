# Plan de pruebas

## Evidencia actual
`python3 -m unittest discover -s tests -v`: 10 Python tests passed. `node --check firmware/data/app.js`: no syntax errors. PlatformIO build succeeded in 1317.06 seconds with `espressif32@6.10.0` (RAM 37,492/327,680 bytes; flash 476,877/1,310,720 bytes); the image was not flashed. SCL has not been compiled in TIA; no browser visual or hardware validation has been performed.

## Pruebas pendientes
| ID | Prueba | Resultado esperado |
|---|---|---|
| T01 | PlatformIO firmware build; compile SCL in the confirmed TIA target | Firmware build passes; validate SCL only after exact TIA, CPU firmware, and MB_SERVER details are confirmed |
| T02 | FC03 contra DB | 20 WORD coincidentes con Watch Table |
| T03 | Abrir desde celular en LAN sin Internet | archivos locales, diseño usable |
| T04 | Credenciales incorrectas | 401 y sin acción |
| T05 | Permiso local FALSE | no se acepta arranque |
| T06 | FC16/ACK | ID único, aceptación o rechazo real |
| T07 | Frequency setpoint above 60 Hz or not in 0.1 Hz steps | rejection without changing the PLC setpoint |
| T08 | Duplicar ID inmediato | sin reejecución |
| T09 | Cortar red / PLC en STOP | UI obsoleta, control bloqueado, heartbeat timeout |
| T10 | Restaurar enlace | recupera monitor, no arranca solo |
| T11 | Reiniciar PLC/ESP durante comando | estado reconciliado, sin replay |
| T12 | Tres navegadores simultáneos | una sola escritura en vuelo |
| T13 | Operación 24 h | sin reset/fuga progresiva, logs |
| T14 | V3: dos PLC, uno caído | otro permanece accesible |
| T15 | V20 physical I/O binding | blocked until PLC modules, analog scaling, addresses, terminals, and wiring are confirmed |

Medir al menos 1000 lecturas y 100 comandos simulados, p50/p95/p99, mínimos/máximos, errores, edad del dato, memoria libre, recuperación. Latencia de lectura objetivo <100 ms, control extremo a extremo <500 ms, recuperación <5 s, tres clientes y 24 h; metas no garantizadas. Polling a 500 ms puede hacer difícil el objetivo de confirmación <500 ms; medir antes de ajustar. Registrar topología, firmware, CPU, carga, cantidad de tags y condiciones. No medir comandos sobre proceso físico peligroso.
