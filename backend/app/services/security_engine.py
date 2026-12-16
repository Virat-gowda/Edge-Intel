import os
import hmac
import hashlib
import time
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, Tuple
from jose import jwt, JWTError
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
import ssl

from backend.app.config import settings

# Salted SHA256 / PBKDF2 password hashing (cross-platform, reliable, secure)
def get_password_hash(password: str) -> str:
    salt = os.urandom(16).hex()
    key = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
    return f"{salt}${key.hex()}"

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        if "$" not in hashed_password:
            return False
        salt, key = hashed_password.split("$", 1)
        expected_key = hashlib.pbkdf2_hmac('sha256', plain_password.encode('utf-8'), salt.encode('utf-8'), 100000)
        return hmac.compare_digest(key, expected_key.hex())
    except Exception:
        return False

# JWT Access Token
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None

# HMAC Message Integrity
def generate_hmac_signature(payload_bytes: bytes, secret_key: str = settings.SECRET_KEY) -> str:
    return hmac.new(secret_key.encode('utf-8'), payload_bytes, hashlib.sha256).hexdigest()

def verify_hmac_signature(payload_bytes: bytes, signature: str, secret_key: str = settings.SECRET_KEY) -> bool:
    expected = generate_hmac_signature(payload_bytes, secret_key)
    return hmac.compare_digest(expected, signature)

# Authenticated Encryption for UDP Payloads (AES-256-GCM)
class UDPPayloadCipher:
    def __init__(self, key_str: str = settings.UDP_AES_KEY):
        # Derive 32-byte key
        self.key = hashlib.sha256(key_str.encode('utf-8')).digest()
        self.aesgcm = AESGCM(self.key)

    def encrypt(self, plaintext: bytes) -> bytes:
        """
        Returns: 12-byte Nonce + Ciphertext (which includes 16-byte Poly1305/GCM authentication tag)
        """
        nonce = os.urandom(12)
        ciphertext = self.aesgcm.encrypt(nonce, plaintext, None)
        return nonce + ciphertext

    def decrypt(self, encrypted_data: bytes) -> Optional[bytes]:
        """
        Verifies authentication tag and decrypts. Returns None if tampered or corrupt.
        """
        if len(encrypted_data) < 28: # 12 nonce + 16 auth tag minimum
            return None
        nonce = encrypted_data[:12]
        ciphertext = encrypted_data[12:]
        try:
            return self.aesgcm.decrypt(nonce, ciphertext, None)
        except Exception:
            return None

# Self-signed Certificate Generator for real TLS Sockets
CERT_FILE = os.path.join(os.path.dirname(__file__), "..", "..", "server.crt")
KEY_FILE = os.path.join(os.path.dirname(__file__), "..", "..", "server.key")

def ensure_tls_certificates() -> Tuple[str, str]:
    cert_path = os.path.abspath(CERT_FILE)
    key_path = os.path.abspath(KEY_FILE)
    
    if os.path.exists(cert_path) and os.path.exists(key_path):
        return cert_path, key_path

    # Generate RSA key
    key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )

    # Generate self-signed cert
    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, "US"),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "California"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "EDGEINTEL Systems"),
        x509.NameAttribute(NameOID.COMMON_NAME, "127.0.0.1"),
    ])
    cert = x509.CertificateBuilder().subject_name(
        subject
    ).issuer_name(
        issuer
    ).public_key(
        key.public_key()
    ).serial_number(
        x509.random_serial_number()
    ).not_valid_before(
        datetime.utcnow()
    ).not_valid_after(
        datetime.utcnow() + timedelta(days=365)
    ).add_extension(
        x509.SubjectAlternativeName([x509.IPAddress(ipaddress=__import__('ipaddress').ip_address("127.0.0.1"))]),
        critical=False,
    ).sign(key, hashes.SHA256())

    # Write key
    with open(key_path, "wb") as f:
        f.write(key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption(),
        ))

    # Write cert
    with open(cert_path, "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))

    return cert_path, key_path

_SERVER_SSL_CONTEXT = None
_CLIENT_SSL_CONTEXT = None

def get_server_ssl_context() -> ssl.SSLContext:
    global _SERVER_SSL_CONTEXT
    if _SERVER_SSL_CONTEXT is None:
        cert_path, key_path = ensure_tls_certificates()
        context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
        context.load_cert_chain(certfile=cert_path, keyfile=key_path)
        _SERVER_SSL_CONTEXT = context
    return _SERVER_SSL_CONTEXT

def get_client_ssl_context() -> ssl.SSLContext:
    global _CLIENT_SSL_CONTEXT
    if _CLIENT_SSL_CONTEXT is None:
        cert_path, _ = ensure_tls_certificates()
        context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE  # For self-signed local test
        _CLIENT_SSL_CONTEXT = context
    return _CLIENT_SSL_CONTEXT
