# ESP32 Industrial Web HMI

Academic prototype of a mobile web HMI targeting Siemens S7-1500 CPU 1516-3 PN/DP (order no. 6ES7 516-3AN02-0AB0), with an ESP32 DevKitC hosting the HTML/CSS/JS, HTTP API, and Modbus TCP client. The PLC retains process logic. The V20 dashboard and simulator model logical start/stop, direction, and frequency-setpoint requests only; physical drive I/O is disabled. This is not a safety system or a certified industrial product.

## Inicio rápido sin hardware

Requiere Python 3.10+ y navegador. No necesita dependencias de Python.

```bash
python3 tools/simulator.py --enable
```

Abrir http://127.0.0.1:8080. Desde otra terminal:

```bash
python3 tools/probe.py 127.0.0.1 --port 1502
python3 -m unittest discover -s tests -v
```

La vista usa exactamente los archivos web del firmware; el backend Python emula la API, no ejecuta C++ ni SCL. Sin `--enable` el control está bloqueado. El modo web simulado genera heartbeat por consulta; no usar simultáneamente como servidor de pruebas del ESP32 (usar `--modbus-only`). No expone la interfaz de simulación a la LAN. El ACK simulado confirma la solicitud lógica, no movimiento físico del V20.

## Alcance V20

The operator confirmed V20 macro Cn007, which uses external digital inputs and an analog reference. The dashboard sends engineering-unit frequency in Hz; the PLC contract carries deci-Hz and leaves any V20 representation conversion to the PLC. Physical I/O modules, analog scaling/calibration, addresses, terminals, wiring, and target-specific TIA configuration are unconfirmed. No physical drive output is mapped or enabled.

## Hardware y firmware

1. The TIA Portal version, CPU firmware, and applicable MB_SERVER variant/configuration are currently unconfirmed and must be confirmed before final PLC-side/TIA instructions. The existing S7-1200 guidance in `plc/CONFIG_TIA.md` is unvalidated for this target; prepare only laboratory variables. The V20 physical output binding is separately unverified and remains disabled.
2. Conectar el PLC por Ethernet a un router y el ESP32 a su Wi-Fi; configurar IP fija del PLC, verificar subred. No exponer la red a Internet.
3. Instalar PlatformIO (VS Code o CLI). En Linux/WSL comprobar puerto USB; también se puede cargar desde Windows.
4. Desde `firmware/`, copiar `include/config.example.h` a `include/config.local.h`, editar Wi-Fi, IP, credenciales HMI únicas (mínimo 12 caracteres). Mantener `HMI_ENABLE_COMMANDS 0` hasta validar lectura. No guardar secretos en Git.

```bash
cd firmware
cp include/config.example.h include/config.local.h
# editar config.local.h antes de compilar
pio run
pio run -t upload
pio run -t uploadfs
pio device monitor -b 115200
```

El monitor imprime la IP asignada por DHCP. Desde el celular conectado a la misma red, abrir `http://IP_DEL_ESP32` y autenticarse. Si se cambia HTML/CSS/JS, volver a ejecutar `uploadfs`. No se necesita Internet para operar; sí para descargar dependencias por primera vez. Usar una red de laboratorio privada y confiable: HTTP Basic no cifra credenciales.

## Probar ESP32 contra simulador

En un computador de la misma LAN de laboratorio: `python3 tools/simulator.py --modbus-only --enable --bind IP_LOCAL_PC --modbus-port 1502`. En `config.local.h` usar esa IP y puerto 1502. Autorizar el puerto en firewall exclusivamente para ESP32 y cerrar al terminar. Habilitar comandos solo para esta simulación. Comprobar heartbeat y confirmaciones en el dashboard. No conectar este montaje de pruebas a una red industrial operativa.

## Índice

- `AGENTS.md`: contexto y reglas para agentes de desarrollo.
- `docs/PROJECT_SPEC.md`: objetivos, arquitectura, alcance, decisiones.
- `docs/DEVELOPMENT_PLAN.md`: hitos y checklist.
- `docs/REFERENCES.md`: antecedentes y fuentes técnicas.
- `docs/API_SPEC.md`, `plc/register_map.csv`: contrato compartido.
- `docs/SECURITY.md`, `docs/TEST_PLAN.md`: límites y pruebas.
- `hardware/NETWORK.md`: topologías y materiales.
- `plc/FB_HMI_Demo.scl`: logical-only V20 state draft with physical I/O disabled; `plc/CONFIG_TIA.md`: unvalidated manual TIA guidance.
- `firmware/`: borrador C++ y frontend local responsive.
- `tools/`, `tests/`: simulador y diagnóstico ejecutables.
- `examples/`: idea de configuración de versión posterior.

## Estado real de entrega

Python: 14 tests passed; JavaScript syntax check passed. The required PlatformIO build succeeded in 8.22 seconds with `espressif32@6.10.0` (RAM 37,492/327,680 bytes; flash 476,949/1,310,720 bytes). The firmware image was built but not flashed. SCL was not imported or compiled in TIA. No browser visual, hardware, mobile-network, or latency validation was performed. No native TIA project is included. V1 uses a router; W5500 + AP, a second PLC, dynamic tags, roles, and TLS remain pending.
