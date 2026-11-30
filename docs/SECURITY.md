# Seguridad y límites

Uso exclusivo académico en banco aislado, sin cargas peligrosas. El PLC conserva control y seguridad; ESP32 no es un componente de seguridad funcional. La parada web no es una parada de emergencia. Mantener dispositivos físicos de seguridad independientes y diseño validado antes de cualquier uso industrial. The V20 dashboard and PLC draft are logical-only: physical V20 I/O binding stays disabled, and an accepted PLC command is not evidence of motor motion.

Controles del borrador: lista de comandos fija, setpoint en rango, permiso local, heartbeat, detección de datos obsoletos, ACK y no reintento, credenciales HMI obligatorias, comandos desactivados por defecto. Basic Auth sobre HTTP carece de cifrado: usar red privada, no producción. Cabecera personalizada y ausencia de CORS reducen peticiones cross-origin normales, no sustituyen un análisis de seguridad. No exponer HTTP/502 a Internet, ni permitir acceso directo a Modbus desde redes de usuarios.

Riesgos pendientes: Modbus no autentica clientes; algunas versiones Siemens exponen imagen de proceso; status registers son lógicamente propiedad del PLC pero no ACL. Aislar y filtrar red industrial, limitar hosts autorizados y revisar CPU. Antes de uso real: TLS/roles, gestión de sesiones, auditoría, límites de solicitudes, almacenamiento seguro, revisión de reinicios/epoch, pruebas de fallos y evaluación formal. No guardar claves reales ni logs sensibles.

Si una escritura se pierde o su confirmación es ambigua, comprobar estado real localmente; no repetir a ciegas. On heartbeat loss, the simulator and SCL draft clear only the logical run state; this does not confirm a physical V20 stop. A real installation needs a process-specific failure policy rather than assuming that stopping is always safe.
