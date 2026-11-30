# Instrucciones para el agente local

## Misión
Build a reusable embedded HMI, controllable from a phone, targeting Siemens S7-1500 CPU 1516-3 PN/DP (order no. 6ES7 516-3AN02-0AB0) with an ESP32 DevKitC. Keep process logic in the PLC. Do not add Raspberry Pi, cloud, or Node-RED runtime dependencies. This is a laboratory project, not production.

## Leer primero
README.md, docs/PROJECT_SPEC.md, docs/DEVELOPMENT_PLAN.md, docs/API_SPEC.md, plc/register_map.csv, plc/CONFIG_TIA.md y docs/SECURITY.md. `tests/results.txt` es la evidencia inicial, no evidencia de funcionamiento del hardware.

## Estilo y reglas
- Código sencillo, legible, modular; comentarios útiles, sin sobreingeniería. Cambios pequeños, pruebas por fase.
- No inventar pinout, firmware Siemens, identificación de CPU, IP real ni capacidad de hardware. Confirmarlos con el operador.
- El contrato de 20 WORD y sus offsets cero-basados es la fuente de verdad de V1. Cambiarlo coordinadamente en C++, SCL, Python, docs y pruebas.
- Nunca mapear la API a salidas físicas arbitrarias, escribir a PLC desconocidos ni descubrir dispositivos de una red industrial por escaneo. Usar un banco aislado, autorización y variables simuladas.
- Comandos deshabilitados por defecto; habilitación explícita local y en firmware. Sin reintentos automáticos de escrituras ambiguas. No guardar claves en Git.
- No declarar superada una prueba que no se ejecutó. No agregar dependencias remotas al frontend. Verificar licencias antes de incorporar código externo.

## Primeras tareas
1. Ejecutar pruebas Python y abrir vista local. Revisar contrato.
2. CPU firmware, TIA Portal version, and applicable MB_SERVER variant/configuration are currently unconfirmed; confirm them with the operator before final PLC-side/TIA instructions. Also verify network and power details.
3. Compilar firmware (`pio run`) y corregir incompatibilidades; probar ESP32 contra simulador con `--modbus-only`.
4. Validate the S7-1500 PLC-side configuration and SCL in TIA, then verify read-only with probe.py. Existing S7-1200 TIA/MB_SERVER guidance is unvalidated for this target and must not be treated as final.
5. Validar heartbeat, comandos, rechazo, pérdida de enlace y reinicio en banco sin cargas.
6. Registrar resultados medidos; después abordar V2/V3/V4.

## Criterio de finalización de cada tarea
Código y documentos coherentes, evidencia de pruebas, pendientes y riesgos explícitos. Mantener README actualizado. No automatizar carga a PLC real sin autorización del operador.
