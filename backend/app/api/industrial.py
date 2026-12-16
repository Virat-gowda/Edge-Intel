"""
Industrial Intelligence API — EDGEINTEL Extension
GET/POST /api/industrial/*
"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import numpy as np
import cv2
import base64

from backend.app.services.industrial_engine import industrial_engine
from backend.app.services.object_history import object_history

router = APIRouter(prefix="/industrial", tags=["Industrial Intelligence"])


class IndustrialConfigRequest(BaseModel):
    enabled: bool = True
    enable_pose: bool = True
    enable_defect: bool = True
    defect_sensitivity: float = 0.6


class InspectionRuleRequest(BaseModel):
    rule_name: str
    allowed_orientations: List[str] = ["upright", "horizontal", "vertical"]
    forbidden_defects: List[str] = ["crack", "missing_component", "broken_component"]
    max_angle_deviation_deg: float = 15.0
    require_human_review_on: List[str] = ["marginal", "uncertain"]
    auto_pass_quality_above: float = 0.85
    auto_reject_quality_below: float = 0.4


class AnalyzeFrameRequest(BaseModel):
    frame_b64: str  # base64-encoded JPEG frame
    detections: List[Dict[str, Any]]
    camera_id: str = "CAM-001"


@router.get("/status")
def get_industrial_status():
    return {
        "industrial_engine": industrial_engine.get_stats(),
        "object_history": object_history.get_stats(),
    }


@router.post("/config")
def configure_industrial(req: IndustrialConfigRequest):
    industrial_engine.enabled = req.enabled
    industrial_engine.enable_pose = req.enable_pose
    industrial_engine.enable_defect = req.enable_defect
    industrial_engine.defect_classifier.set_sensitivity(req.defect_sensitivity)
    return {"success": True, "config": industrial_engine.get_stats()}


@router.post("/inspection-rule")
def set_inspection_rule(req: InspectionRuleRequest):
    rule_data = req.model_dump()
    rule_name = rule_data.pop("rule_name")
    industrial_engine.inspection_rules.set_rule(rule_name, rule_data)
    industrial_engine.inspection_rules.active_rule = rule_name
    return {"success": True, "active_rule": rule_name}


@router.post("/analyze")
def analyze_frame_detections(req: AnalyzeFrameRequest):
    """
    Analyze a frame's detections with pose + defect + inspection.
    Accepts base64 JPEG frame and raw detections list.
    """
    try:
        frame_bytes = base64.b64decode(req.frame_b64)
        frame_arr = np.frombuffer(frame_bytes, dtype=np.uint8)
        frame = cv2.imdecode(frame_arr, cv2.IMREAD_COLOR)
        if frame is None:
            raise ValueError("Invalid image data")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid frame: {e}")

    # Run industrial analysis
    enriched = industrial_engine.process_frame(req.detections, frame)
    # Track in object history
    tracked = object_history.process_frame(enriched, req.camera_id)

    return {
        "camera_id": req.camera_id,
        "detections_count": len(tracked),
        "detections": tracked,
    }


@router.get("/inspections")
def get_recent_inspections(limit: int = 50):
    """Get recent inspection results from object history."""
    instances = object_history.list_instances(limit=limit)
    inspections = []
    for inst in instances:
        for obs in inst.get("recent_observations", []):
            ir = obs.get("inspection_result") if isinstance(obs, dict) else None
            if ir:
                inspections.append({
                    "instance_id": inst["instance_id"],
                    "object_class": inst["object_class"],
                    "timestamp": obs.get("timestamp"),
                    "inspection": ir,
                    "defects": obs.get("defects", []),
                })
    return {"inspections": inspections[:limit]}


@router.get("/defects")
def get_defect_summary():
    """Summarize detected defects across all tracked objects."""
    instances = object_history.list_instances()
    defect_counts: Dict[str, int] = {}
    defective_objects = []
    for inst in instances:
        for defect_type in inst.get("known_defects", []):
            defect_counts[defect_type] = defect_counts.get(defect_type, 0) + 1
        if inst.get("current_condition") == "defective":
            defective_objects.append({
                "instance_id": inst["instance_id"],
                "object_class": inst["object_class"],
                "known_defects": inst["known_defects"],
                "last_seen": inst["last_seen"],
            })
    return {
        "total_defective_objects": len(defective_objects),
        "defect_type_counts": defect_counts,
        "defective_objects": defective_objects[:20],
    }
