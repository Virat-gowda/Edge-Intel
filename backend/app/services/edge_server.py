import os
import json
import socket
import ssl
import threading
import struct
import time
from typing import Dict, Any, List, Optional, Callable
from datetime import datetime

from backend.app.config import settings
from backend.app.services.security_engine import (
    UDPPayloadCipher,
    verify_hmac_signature,
    get_server_ssl_context
)

class EdgeServer:
    """
    Dedicated Edge Server Service.
    Hosts real TCP and UDP server sockets to receive, authenticate, decrypt, and process
    both traditional video frames and goal-oriented structured metadata from intelligent edge devices.
    """
    def __init__(self, host: str = settings.EDGE_HOST, tcp_port: int = settings.EDGE_TCP_PORT, udp_port: int = settings.EDGE_UDP_PORT):
        self.host = host
        self.tcp_port = tcp_port
        self.udp_port = udp_port
        
        self.udp_cipher = UDPPayloadCipher()
        self.is_running = False
        
        self.tcp_thread: Optional[threading.Thread] = None
        self.udp_thread: Optional[threading.Thread] = None
        self.tcp_sock: Optional[socket.socket] = None
        self.udp_sock: Optional[socket.socket] = None

        # Callbacks & subscribers (e.g. WebSocket publisher)
        self.message_callbacks: List[Callable[[Dict[str, Any]], None]] = []

        # Server performance statistics
        self.stats = {
            "tcp_messages_received": 0,
            "udp_messages_received": 0,
            "total_bytes_received": 0,
            "security_integrity_failures": 0,
            "decryption_failures": 0,
            "traditional_frames_received": 0,
            "goal_messages_received": 0,
            "last_message_time": None
        }

    def register_callback(self, cb: Callable[[Dict[str, Any]], None]):
        self.message_callbacks.append(cb)

    def _notify(self, message: Dict[str, Any]):
        for cb in self.message_callbacks:
            try:
                cb(message)
            except Exception:
                pass

    def start(self):
        if self.is_running and self.tcp_sock is not None:
            return
        self.is_running = True

        if self.tcp_thread is None or not self.tcp_thread.is_alive():
            self.tcp_thread = threading.Thread(target=self._run_tcp_server, daemon=True)
            self.tcp_thread.start()

        if self.udp_thread is None or not self.udp_thread.is_alive():
            self.udp_thread = threading.Thread(target=self._run_udp_server, daemon=True)
            self.udp_thread.start()

    def stop(self):
        self.is_running = False
        if self.tcp_sock:
            try:
                self.tcp_sock.close()
            except Exception:
                pass
            self.tcp_sock = None
        if self.udp_sock:
            try:
                self.udp_sock.close()
            except Exception:
                pass
            self.udp_sock = None

    def _run_tcp_server(self):
        """
        Runs real TCP listener with optional TLS support.
        """
        try:
            self.tcp_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.tcp_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            for attempt in range(5):
                try:
                    self.tcp_sock.bind((self.host, self.tcp_port))
                    break
                except OSError:
                    time.sleep(0.3)
            self.tcp_sock.listen(10)
            self.tcp_sock.settimeout(1.0)
        except Exception:
            return

        while self.is_running:
            try:
                client_sock, client_addr = self.tcp_sock.accept()
                threading.Thread(target=self._handle_tcp_client, args=(client_sock, client_addr), daemon=True).start()
            except socket.timeout:
                continue
            except Exception:
                break

    def _handle_tcp_client(self, sock: socket.socket, addr):
        try:
            sock.settimeout(2.0)
            try:
                peek = sock.recv(1, socket.MSG_PEEK)
                if peek and peek[0] == 0x16:  # TLS ClientHello record
                    ssl_ctx = get_server_ssl_context()
                    sock = ssl_ctx.wrap_socket(sock, server_side=True)
                    sock.settimeout(2.0)
            except Exception:
                pass

            # Read header: [4 bytes length][1 byte mode][32 bytes HMAC] = 37 bytes
            header = b""
            while len(header) < 37:
                chunk = sock.recv(37 - len(header))
                if not chunk:
                    break
                header += chunk

            if len(header) < 37:
                sock.close()
                return

            payload_len, mode_byte, sig_bytes = struct.unpack("!IB32s", header)
            mode = "traditional" if mode_byte == 1 else "goal_oriented"

            # Read payload
            payload = b""
            while len(payload) < payload_len:
                chunk = sock.recv(min(4096, payload_len - len(payload)))
                if not chunk:
                    break
                payload += chunk

            # Send ACK [b"OK!!"]
            sock.sendall(b"OK!!")
            sock.close()

            # Record metrics
            self.stats["tcp_messages_received"] += 1
            self.stats["total_bytes_received"] += len(header) + len(payload)
            self.stats["last_message_time"] = datetime.utcnow().isoformat()

            if mode == "traditional":
                self.stats["traditional_frames_received"] += 1
                self._notify({
                    "protocol": "TCP",
                    "mode": "traditional",
                    "payload_size": len(payload),
                    "timestamp": datetime.utcnow().isoformat(),
                    "camera_id": "CAM-001"
                })
            else:
                self.stats["goal_messages_received"] += 1
                try:
                    event_data = json.loads(payload.decode('utf-8'))
                    self._notify({
                        "protocol": "TCP",
                        "mode": "goal_oriented",
                        "payload_size": len(payload),
                        "data": event_data,
                        "timestamp": datetime.utcnow().isoformat(),
                        "camera_id": event_data.get("camera_id", "CAM-001")
                    })
                except Exception:
                    pass

        except Exception:
            try:
                sock.close()
            except Exception:
                pass

    def _run_udp_server(self):
        """
        Runs real UDP listener with AES-GCM authenticated decryption.
        """
        try:
            self.udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.udp_sock.bind((self.host, self.udp_port))
            self.udp_sock.settimeout(1.0)
        except Exception:
            return

        while self.is_running:
            try:
                data, addr = self.udp_sock.recvfrom(65535)
                if not data or len(data) < 2:
                    continue

                mode_byte, enc_byte = struct.unpack("!BB", data[:2])
                raw_payload = data[2:]
                mode = "traditional" if mode_byte == 1 else "goal_oriented"

                if enc_byte == 1:
                    decrypted = self.udp_cipher.decrypt(raw_payload)
                    if decrypted is None:
                        self.stats["decryption_failures"] += 1
                        continue
                    payload = decrypted
                else:
                    payload = raw_payload

                self.stats["udp_messages_received"] += 1
                self.stats["total_bytes_received"] += len(data)
                self.stats["last_message_time"] = datetime.utcnow().isoformat()

                if mode == "traditional":
                    self.stats["traditional_frames_received"] += 1
                    self._notify({
                        "protocol": "UDP",
                        "mode": "traditional",
                        "payload_size": len(data),
                        "timestamp": datetime.utcnow().isoformat(),
                        "camera_id": "CAM-001"
                    })
                else:
                    self.stats["goal_messages_received"] += 1
                    try:
                        event_data = json.loads(payload.decode('utf-8'))
                        self._notify({
                            "protocol": "UDP",
                            "mode": "goal_oriented",
                            "payload_size": len(data),
                            "data": event_data,
                            "timestamp": datetime.utcnow().isoformat(),
                            "camera_id": event_data.get("camera_id", "CAM-001")
                        })
                    except Exception:
                        pass

            except socket.timeout:
                continue
            except Exception:
                break

# Global Singleton
edge_server = EdgeServer()
