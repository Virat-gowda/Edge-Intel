"""
Object History API — EDGEINTEL Extension
GET /api/history/*
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from backend.app.services.object_history import object_history

router = APIRouter(prefix="/history", tags=["Object History"])


class HumanVerificationRequest(BaseModel):
    instance_id: str
    verified_by: str
    verdict: str  # correct, defective, uncertain
    notes: str = ""


@router.get("/stats")
def get_history_stats():
    return object_history.get_stats()


@router.get("/instances")
def list_instances(
    camera_id: Optional[str] = None,
    object_class: Optional[str] = None,
    condition: Optional[str] = None,
    limit: int = 100,
):
    return {
        "instances": object_history.list_instances(
            camera_id=camera_id,
            object_class=object_class,
            condition=condition,
            limit=limit,
        )
    }


@router.get("/instances/{instance_id}")
def get_instance(instance_id: str):
    inst = object_history.get_instance(instance_id)
    if not inst:
        raise HTTPException(status_code=404, detail=f"Instance '{instance_id}' not found")
    return inst


@router.post("/verify")
def human_verify(req: HumanVerificationRequest):
    inst_data = object_history.get_instance(req.instance_id)
    if not inst_data:
        raise HTTPException(status_code=404, detail="Instance not found")
    # Apply verification to in-memory instance
    inst = object_history._instances.get(req.instance_id)
    if inst:
        inst.add_human_verification(req.verified_by, req.verdict, req.notes)
    return {"success": True, "instance_id": req.instance_id, "verdict": req.verdict}


@router.delete("/cleanup")
def cleanup_stale():
    removed = object_history.cleanup_stale()
    return {"removed_stale_instances": removed}
