
# Simulación de Ataque SDP Downgrade en ISO 15118

Repositorio con el código fuente y material suplementario del proyecto de investigación: **"Análisis y mitigación de un ataque de degradación en la fase de descubrimiento (SDP) del estándar ISO 15118"** (Universidad Nacional de Colombia, 2026).

## Descripción general
Este proyecto demuestra empíricamente la vulnerabilidad de la fase de descubrimiento **SECC Discovery Protocol (SDP)** en ISO 15118-2. Dado que SDP opera sobre UDP sin autenticación previa, un atacante en la misma red local puede explotar una condición de carrera (*race condition*) para degradar la conexión de TLS a TCP en texto plano, exponiendo credenciales del vehículo.

## Arquitectura del entorno
La simulación se ejecutó en una red aislada **Host-Only (`192.168.56.0/24`)** en VirtualBox con tres nodos:
* **EV / EVCC (`192.168.56.1` - Windows):** Emite solicitudes SDP por broadcast e inicia la sesión V2G.
* **EVSE / SECC (`192.168.56.101` - Ubuntu Server):** Escucha SDP en `UDP 15118`, atiende TLS en `TCP 50443` y puerto heredado sin cifrar en `TCP 50080`.
* **Atacante MitM (`192.168.56.102` - Ubuntu Server):** Intercepta `UDP 15118` en modo promiscuo e inyecta respuestas SDP falsificadas (`Security = 0x10`, puerto `50080`).

## Archivos incluidos
* `evse_server.py`: Servidor multihilo del cargador (UDP 15118, TLS 50443 y TCP plano 50080).
* `sdp_downgrade.py`: Script de intercepción e inyección de respuestas SDP manipuladas.
* `ev_client.py`: Cliente del vehículo que negocia el canal de transporte y transmite la carga útil (`EMAID`, `AUTH_TOKEN`, `TARGET_SOC`).

## Requisitos y ejecución rápida
* Python 3.8+ y OpenSSL (para generar el certificado autofirmado en el EVSE).
* Permisos de administrador/root para captura e inyección en red.

1. **En el EVSE (`192.168.56.101`):**
   ```bash
   python3 evse_server.py

2. **En el Atacante (`192.168.56.102`):**
   ```bash
   sudo python3 sdp_downgrade.py
   ```
   *(Opcional) Para inspeccionar el tráfico en claro:*
   ```bash
   sudo tcpdump -i enp0s3 -nn -A "udp port 15118 or tcp port 50443 or tcp port 50080"
   ```
3. **En el EV (`192.168.56.1`):**
   ```bash
   python ev_client.py
   ```

## Autor
**Catalina Silva Fandiño** – Ingeniería Mecatrónica, Universidad Nacional de Colombia.
