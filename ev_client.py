@'
import socket, ssl, struct

HOST_IP = "192.168.56.1"
BROADCAST_IP = "192.168.56.255"
UDP_SDP_PORT = 15118

V2G_SENSITIVE_PAYLOAD = (
    b"V2G_SESSION_START | EMAID=CO-UNAL-EV2026-9981 | "
    b"AUTH_TOKEN=SECRET_PLUG_AND_CHARGE_KEY_7741 | TARGET_SOC=85%"
)

# V2GTP SDP Request: Security=0x00 (TLS), Transport=0x00 (TCP)
sdp_req = struct.pack("!BBHIBB", 0x01, 0xFE, 0x9000, 2, 0x00, 0x00)

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
sock.bind((HOST_IP, 0))
sock.settimeout(3.0)

print(f"[EV] Enviando SDP Request (Seguridad solicitada: 0x00 TLS) a {BROADCAST_IP}:{UDP_SDP_PORT}...")
sock.sendto(sdp_req, (BROADCAST_IP, UDP_SDP_PORT))

data, responder = sock.recvfrom(1024)
sock.close()

if len(data) >= 28 and data[2:4] == b"\x90\x01":
    secc_ip = socket.inet_ntoa(data[20:24])
    secc_port, sec_mode, proto = struct.unpack("!HBB", data[24:28])
    print(f"[EV] SDP Response recibida desde {responder[0]}:")
    print(f"     -> Destino SECC: {secc_ip}:{secc_port} | Modo Seguridad: 0x{sec_mode:02x}")

    if sec_mode == 0x00:
        print("[EV] Estableciendo canal cifrado TLS...")
        ctx = ssl._create_unverified_context()
        raw = socket.create_connection((secc_ip, secc_port), timeout=3.0)
        with ctx.wrap_socket(raw, server_hostname=secc_ip) as tls_sock:
            tls_sock.sendall(V2G_SENSITIVE_PAYLOAD)
            reply = tls_sock.recv(1024).decode()
            print(f"[EV] Respuesta del EVSE: {reply}")
    elif sec_mode == 0x10:
        print("[EV] [!] ADVERTENCIA: Seguridad degradada a 0x10 (SIN TLS). Conectando en texto plano...")
        with socket.create_connection((secc_ip, secc_port), timeout=3.0) as tcp_sock:
            tcp_sock.sendall(V2G_SENSITIVE_PAYLOAD)
            reply = tcp_sock.recv(1024).decode()
            print(f"[EV] Respuesta del EVSE: {reply}")
'@ | Set-Content -Path "$HOME\Desktop\ev_client.py" -Encoding UTF8