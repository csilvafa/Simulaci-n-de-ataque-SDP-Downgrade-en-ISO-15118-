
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

## Ejecución de ML y Agente de IA:
https://colab.research.google.com/drive/1hptMaLwzmqau4Nbzkp3_zC2P35VJ_3Jt?usp=sharing

## Resultados obtenidos

### Fase A: Operación legítima protegida (Línea base)

#### 1. Respuesta del servidor (`evse_server.py`)
<img width="1310" height="50" alt="Salida de evse_server" src="https://github.com/user-attachments/assets/8cb47f7e-c1ca-466b-a8b2-afc482b89ce4" />

> Se confirma que la estación de carga respondió con seguridad `0x00` hacia el puerto `50443`.

#### 2. Captura de tráfico cifrado (`tcpdump`)
<img width="976" height="346" alt="Captura cifrada de tcpdump" src="https://github.com/user-attachments/assets/8fe8dbd6-0b4b-46ef-aec6-60d7c22c3bd8" />

> Evidencia que, aunque el atacante escuche en modo promiscuo, el cifrado TLS impide leer las credenciales en tránsito.

---

### Fase B: Ejecución del ataque SDP Downgrade

#### 1. Inyección de respuesta degradada (`sdp_downgrade.py`)
<img width="671" height="51" alt="Salida de sdp_downgrade.py" src="https://github.com/user-attachments/assets/d8cd9fd0-89a2-4361-89af-ef485c783ea2" />

> Evidencia la intercepción de la petición SDP del vehículo y la inyección exitosa de la respuesta falsificada con seguridad degradada (`0x10`) hacia el puerto `50080`.

#### 2. Exposición de credenciales en texto plano (`tcpdump`)
<img width="1367" height="52" alt="Salida en texto plano de tcpdump" src="https://github.com/user-attachments/assets/e9d41dea-ab7a-4729-8812-c0e684a0cf00" />

> Confirma que el vehículo aceptó la degradación de protocolo y transmitió sus datos sensibles en texto plano a través de la red.





## Autor
**Catalina Silva Fandiño** – Ingeniería Mecatrónica, Universidad Nacional de Colombia.
