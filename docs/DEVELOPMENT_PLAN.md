# Plan de desarrollo (8 semanas propuestas)

| Semana | Trabajo | Criterio de cierre |
|---|---|---|
| 1 | Record the confirmed ESP32 DevKitC and S7-1500 target; confirm TIA Portal version, CPU firmware, and applicable MB_SERVER variant/configuration | Target-specific PLC/TIA details recorded; map approved |
| 2 | Validate PLC-side configuration, SCL, demo FB, and probe | FC03 consistent with Watch Table using the confirmed target configuration |
| 3 | Compilar firmware, Wi-Fi, pruebas con simulador | lecturas válidas y reconexión |
| 4 | LittleFS, HTTP, API y comandos | interfaz cargada en móvil, ACK real de simulación |
| 5 | Integración PLC, gráfica, diagnóstico y pruebas de fallos | operación de laboratorio sin cargas |
| 6 | Configuración persistente, tags, roles y alarmas | validación de esquema y cambios sin recompilar |
| 7 | Dos PLC y, si hay hardware, W5500 + AP | redes separadas, sin enrutamiento; fallo independiente |
| 8 | Pruebas 24 h, rendimiento, documentación y demo | resultados reproducibles y reporte |

## Checklist actual
- [x] Especificación inicial, referencias y topología.
- [x] Mapa V1 coordinado entre C++/Python/SCL.
- [x] Borrador firmware con cliente, API y frontend.
- [x] V20 simulator behavior; 14 Python tests and JavaScript syntax check passed.
- [x] Confirmed target: ESP32 DevKitC and Siemens S7-1500 CPU 1516-3 PN/DP (6ES7 516-3AN02-0AB0).
- [x] V20 dashboard contract updated to logical direction and a 0..60 Hz engineering setpoint; physical drive I/O remains disabled.
- [ ] TIA Portal version, CPU firmware, and applicable MB_SERVER variant/configuration remain unconfirmed; confirm before final PLC-side/TIA instructions.
- [ ] Bank authorization confirmed.
- [x] PlatformIO build passed with `espressif32@6.10.0`; image built, not flashed.
- [ ] Cargar LittleFS y verificar celular real.
- [ ] After confirming the TIA Portal version, CPU firmware, and applicable MB_SERVER variant/configuration, validate the S7-1500 PLC setup and SCL in TIA; existing S7-1200 guidance remains unvalidated for this target.
- [ ] Confirm PLC I/O modules, analog scaling/calibration, addresses, V20 terminals, and wiring before defining any physical drive output binding.
- [ ] Verificar FC03, heartbeat, FC16 y ACK en banco.
- [ ] Validar desconexión, reinicio, permiso local, simultaneidad y datos obsoletos.
- [ ] Medir p50/p95/p99, memoria, rendimiento 24 h.
- [ ] V2: historial limitado, alarmas, UI y diagnóstico extendido.
- [ ] V3: tags JSON validados, configuración NVS/LittleFS, múltiples PLC, editor.
- [ ] V4: W5500/AP, aislamiento, alimentación/gabinete.
- [ ] Seguridad de red, HTTPS/roles adecuados antes de entorno real.
- [ ] Manual, reporte, video y repositorio final.

## Priorización
Entregar primero el flujo completo en simulación, luego un PLC físico sin cargas. V2/V3/V4 no son requisito para demostrar MVP. Si el tiempo no alcanza, conservar un solo PLC y red con router. No comenzar con el editor visual ni Ethernet dedicado hasta validar el contrato.
