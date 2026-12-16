import os
import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from backend.app.database import get_db
from backend.app.models.schema import Device, AuditLog

router = APIRouter(prefix="/devices", tags=["Device Management"])

class DeviceCreate(BaseModel):
    device_id: str
    name: str
    device_type: str = "edge_camera"
    ip_address: str = "127.0.0.1"

class DeviceOut(BaseModel):
    id: int
    device_id: str
    name: str
    device_type: str
    ip_address: str
    status: str
    last_seen: datetime
    created_at: datetime

    class Config:
        from_attributes = True

@router.get("", response_model=List[DeviceOut])
def list_devices(db: Session = Depends(get_db)):
    devices = db.query(Device).all()
    if not devices:
        # Seed default Camera CAM-001 if empty
        default_dev = Device(
            device_id="CAM-001",
            name="Main Perimeter Camera Alpha",
            device_type="edge_camera",
            ip_address="127.0.0.1",
            status="online",
            secret_token=uuid.uuid4().hex
        )
        db.add(default_dev)
        db.commit()
        devices = [default_dev]
    return devices

@router.post("", response_model=DeviceOut)
def register_device(dev_in: DeviceCreate, db: Session = Depends(get_db)):
    existing = db.query(Device).filter(Device.device_id == dev_in.device_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Device with this ID already registered")

    new_device = Device(
        device_id=dev_in.device_id,
        name=dev_in.name,
        device_type=dev_in.device_type,
        ip_address=dev_in.ip_address,
        status="online",
        secret_token=uuid.uuid4().hex
    )
    db.add(new_device)
    db.commit()
    db.refresh(new_device)

    audit = AuditLog(
        action="DEVICE_REGISTERED",
        resource="Device",
        details=f"Device {new_device.device_id} ({new_device.name}) registered",
        status="SUCCESS"
    )
    db.add(audit)
    db.commit()

    return new_device
