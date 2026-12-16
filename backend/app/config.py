import os
from pydantic import BaseModel
from typing import Optional

class Settings(BaseModel):
    PROJECT_NAME: str = "EDGEINTEL"
    VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api"
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./edgeintel.db")
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "edgeintel-master-secret-key-super-secure-production-grade-2026")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 # 24 hours
    
    # Network Sockets for Edge Communication
    EDGE_HOST: str = os.getenv("EDGE_HOST", "127.0.0.1")
    EDGE_TCP_PORT: int = int(os.getenv("EDGE_TCP_PORT", "9001"))
    EDGE_UDP_PORT: int = int(os.getenv("EDGE_UDP_PORT", "9002"))
    
    # Encryption key for UDP Authenticated Payload (32-byte key base64-encoded or raw)
    UDP_AES_KEY: str = os.getenv("UDP_AES_KEY", "0123456789abcdef0123456789abcdef") # 32-bytes
    
    # Storage & Model
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "sample_data")
    DEFAULT_YOLO_MODEL: str = os.getenv("DEFAULT_YOLO_MODEL", "yolov8n.pt")
    
    # Default Inference & Network settings
    DEFAULT_CONFIDENCE: float = 0.45
    DEFAULT_FRAME_RATE: int = 15
    DEFAULT_PACKET_SIZE: int = 1400 # standard MTU friendly

settings = Settings()
