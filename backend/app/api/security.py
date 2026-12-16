from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Dict, Any, List

from backend.app.database import get_db
from backend.app.models.schema import AuditLog, Device
from backend.app.services.edge_server import edge_server

router = APIRouter(prefix="/security", tags=["Security Center"])

@router.get("/status")
def get_security_status(db: Session = Depends(get_db)) -> Dict[str, Any]:
    audit_events = db.query(AuditLog).order_by(AuditLog.timestamp.desc()).limit(30).all()
    device_count = db.query(Device).count()

    return {
        "encryption": {
            "tcp_tls": True,
            "udp_authenticated_encryption": "AES-256-GCM (12-byte Nonce + 16-byte Poly/Tag)",
            "message_integrity": "HMAC-SHA256",
            "key_derivation": "PBKDF2-HMAC-SHA256 (100,000 iterations)"
        },
        "statistics": {
            "authenticated_devices": max(1, device_count),
            "integrity_failures": edge_server.stats["security_integrity_failures"],
            "decryption_failures": edge_server.stats["decryption_failures"],
            "total_secured_packets": edge_server.stats["tcp_messages_received"] + edge_server.stats["udp_messages_received"]
        },
        "audit_logs": [
            {
                "id": log.id,
                "timestamp": log.timestamp.isoformat(),
                "action": log.action,
                "resource": log.resource,
                "details": log.details,
                "ip_address": log.ip_address,
                "status": log.status
            }
            for log in audit_events
        ]
    }
