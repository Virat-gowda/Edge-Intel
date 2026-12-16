from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, Dict, Any

from backend.app.services.comm_engine import comm_engine
from backend.app.schemas.communication import TransmissionStartRequest

router = APIRouter(prefix="/communication", tags=["Communication Optimization Engine"])

@router.get("/status")
def get_communication_status() -> Dict[str, Any]:
    return comm_engine.get_summary()

@router.post("/start")
def start_communication(req: TransmissionStartRequest):
    sess_id = comm_engine.start_transmission(
        mode=req.mode,
        protocol=req.protocol,
        camera_id=req.camera_id,
        target_goal=req.target_goal,
        encryption=req.encryption,
        simulated_delay_ms=req.simulated_delay_ms,
        simulated_loss_pct=req.simulated_packet_loss_pct
    )
    return {
        "status": "STARTED",
        "session_id": sess_id,
        "mode": req.mode,
        "protocol": req.protocol
    }

@router.post("/stop")
def stop_communication():
    summary = comm_engine.stop_transmission()
    return {
        "status": "STOPPED",
        "summary": summary
    }

@router.post("/step")
def step_transmission():
    """
    Triggers one single frame inference and transmission step.
    Useful for manual testing, step debugging, or frontend polling fallback.
    """
    return comm_engine.process_and_transmit_single_step()
