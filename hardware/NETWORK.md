# Hardware y red

## V1 (implementada en borrador)
Celular y ESP32 al router Wi-Fi 2.4 GHz; PLC al puerto LAN Ethernet. Ejemplo router 192.168.1.1/24, PLC 192.168.1.10 fija, ESP DHCP (reservar si se desea), PC DHCP. Evitar conflicto de IP y aislamiento de clientes Wi-Fi que bloquee la comunicación. TCP 502 PLC, TCP 80 ESP. No se requiere router con Internet.

Materials: ESP32 DevKitC; Siemens S7-1500 CPU 1516-3 PN/DP (order no. 6ES7 516-3AN02-0AB0); power supply according to the verified CPU hardware; USB 5 V for the ESP32; router, RJ45, and a computer with TIA Portal. Do not connect 24 V directly to the ESP32. No actuators are required for simulation.

The TIA Portal version, CPU firmware, and applicable MB_SERVER variant/configuration are unconfirmed. Existing S7-1200 TIA/MB_SERVER guidance is unvalidated for this target; confirm the PLC-specific setup before final instructions.

## V4 (diseño, no implementado)
Celular -> Wi-Fi AP ESP32 (192.168.4.1/24) -> aplicación -> interfaz Ethernet ESP32/W5500 (192.168.1.20/24) -> PLC (192.168.1.10/24). Segundo PLC .11 vía switch. Sin NAT ni forwarding. W5500 requiere SPI, CS, alimentación y posiblemente INT/RST según módulo; confirmar modelo y niveles lógicos antes de definir pines. Alternativa placa ESP32 con Ethernet integrado. No fijar pines sin inventario. Elegir biblioteca/ESP-IDF con coexistencia Wi-Fi AP y Ethernet y probar que el cliente Modbus utiliza la interfaz correcta. No asumir que WiFiClient del MVP funcionará con un módulo SPI externo sin cambios.
