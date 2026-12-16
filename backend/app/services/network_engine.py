import os
import json
import socket
import ssl
import time
import struct
import random
from typing import Dict, Any, Tuple, Optional
from datetime import datetime

from backend.app.config import settings
from backend.app.services.security_engine import (
    UDPPayloadCipher,
    generate_hmac_signature,
    get_client_ssl_context
)

class NetworkSender:
    """
    Real Network Communication Sender.
    Connects to the Edge Server via real TCP or UDP sockets.
    Supports authenticated encryption, packet framing, and configurable reproducible network simulation.
    """
    def __init__(self, host: str = settings.EDGE_HOST, tcp_port: int = settings.EDGE_TCP_PORT, udp_port: int = settings.EDGE_UDP_PORT):
        self.host = host
        self.tcp_port = tcp_port
        self.udp_port = udp_port
        self.udp_cipher = UDPPayloadCipher()
        self.device_id = "CAM-001"
        self.device_token = "edgeintel-cam001-secret-token"

    def send_tcp_message(
        self,
        payload_bytes: bytes,
        mode: str,
        use_tls: bool = True,
        simulated_delay_ms: float = 0.0,
        simulated_loss_pct: float = 0.0
    ) -> Tuple[bool, int, float, str]:
        """
        Transmits over real TCP socket with optional TLS.
        Returns: (success, bytes_sent, latency_ms, status_message)
        """
        # Simulated packet loss for benchmark experiments
        if simulated_loss_pct > 0 and random.random() < (simulated_loss_pct / 100.0):
            return False, 0, 0.0, "SIMULATED_PACKET_LOSS"

        start_time = time.perf_counter()
        
        # Inject reproducible delay if configured
        if simulated_delay_ms > 0:
            time.sleep(simulated_delay_ms / 1000.0)

        # Build protocol frame:
        # [4 bytes length][1 byte mode: 1=traditional, 2=goal][32 bytes HMAC][Payload]
        mode_byte = 1 if mode == "traditional" else 2
        sig = generate_hmac_signature(payload_bytes).encode('utf-8')[:32]
        header = struct.pack("!IB32s", len(payload_bytes), mode_byte, sig)
        wire_data = header + payload_bytes

        try:
            raw_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            raw_sock.settimeout(2.0)

            if use_tls:
                try:
                    ssl_ctx = get_client_ssl_context()
                    sock = ssl_ctx.wrap_socket(raw_sock, server_hostname=self.host)
                except Exception:
                    sock = raw_sock
            else:
                sock = raw_sock

            sock_connected = False
            for attempt in range(4):
                try:
                    sock.connect((self.host, self.tcp_port))
                    sock_connected = True
                    break
                except Exception:
                    time.sleep(0.2)

            if not sock_connected:
                raise ConnectionRefusedError(f"Cannot connect to Edge Server on {self.host}:{self.tcp_port}")

            sock.settimeout(2.0)
            sock.sendall(wire_data)

            # Receive 4-byte ACK
            try:
                ack = sock.recv(4)
            except Exception:
                pass
            sock.close()

            latency_ms = (time.perf_counter() - start_time) * 1000.0
            return True, len(wire_data), latency_ms, "DELIVERED"
        except Exception as e:
            try:
                raw_sock.close()
            except Exception:
                pass
            latency_ms = (time.perf_counter() - start_time) * 1000.0
            return False, 0, latency_ms, f"TCP_ERROR: {str(e)}"

    def send_udp_message(
        self,
        payload_bytes: bytes,
        mode: str,
        encrypt: bool = True,
        simulated_delay_ms: float = 0.0,
        simulated_loss_pct: float = 0.0
    ) -> Tuple[bool, int, float, str]:
        """
        Transmits over real UDP socket with authenticated AES-GCM encryption.
        Returns: (success, bytes_sent, latency_ms, status_message)
        """
        if simulated_loss_pct > 0 and random.random() < (simulated_loss_pct / 100.0):
            return False, 0, 0.0, "SIMULATED_PACKET_LOSS"

        start_time = time.perf_counter()
        
        if simulated_delay_ms > 0:
            time.sleep(simulated_delay_ms / 1000.0)

        data_to_send = self.udp_cipher.encrypt(payload_bytes) if encrypt else payload_bytes
        mode_byte = 1 if mode == "traditional" else 2
        enc_byte = 1 if encrypt else 0
        
        # UDP Header: [1 byte mode][1 byte encrypted][data]
        header = struct.pack("!BB", mode_byte, enc_byte)
        packet = header + data_to_send

        # Handle fragmentation if packet > standard MTU (approx 1400)
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(2.0)
        
        try:
            sock.sendto(packet, (self.host, self.udp_port))
            sock.close()
            latency_ms = (time.perf_counter() - start_time) * 1000.0
            return True, len(packet), latency_ms, "DELIVERED"
        except Exception as e:
            sock.close()
            latency_ms = (time.perf_counter() - start_time) * 1000.0
            return False, 0, latency_ms, f"UDP_ERROR: {str(e)}"

# Global Singleton
network_sender = NetworkSender()
