from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

from backend.app.services.ai_engine import detection_engine
from backend.app.services.goal_engine import goal_engine
from backend.app.services.comm_engine import comm_engine

router = APIRouter(prefix="/detection", tags=["AI Detection & Goals"])

class GoalConfigRequest(BaseModel):
    goal_type: str
    confidence_threshold: Optional[float] = None
    custom_classes: Optional[List[str]] = None
    custom_roi: Optional[List[int]] = None  # [x1, y1, x2, y2]

class ModelSwitchRequest(BaseModel):
    adapter: str # yolo, cv_contour

@router.get("/config")
def get_detection_config():
    return {
        "active_goal": goal_engine.active_goal_key,
        "supported_goals": goal_engine.supported_goals,
        "confidence_threshold": goal_engine.confidence_threshold,
        "custom_roi": goal_engine.custom_roi,
        "active_model_adapter": detection_engine.active_adapter_name,
        "supported_classes": detection_engine.get_supported_classes()
    }

@router.post("/goal")
def set_detection_goal(req: GoalConfigRequest):
    if req.goal_type not in goal_engine.supported_goals:
        raise HTTPException(status_code=400, detail="Invalid goal type")
    
    goal_engine.set_goal(
        goal_key=req.goal_type,
        confidence_threshold=req.confidence_threshold,
        custom_roi=req.custom_roi
    )
    if req.custom_classes:
        goal_engine.custom_classes = req.custom_classes

    return {
        "status": "UPDATED",
        "active_goal": goal_engine.active_goal_key,
        "confidence_threshold": goal_engine.confidence_threshold,
        "custom_roi": goal_engine.custom_roi
    }

@router.post("/model")
def switch_model_adapter(req: ModelSwitchRequest):
    success = detection_engine.set_adapter(req.adapter)
    if not success:
        raise HTTPException(status_code=400, detail=f"Failed to switch to adapter {req.adapter}")
    return {
        "status": "SWITCHED",
        "active_adapter": detection_engine.active_adapter_name
    }

@router.get("/history")
def get_recent_detections():
    return {
        "recent_events": comm_engine.stats["recent_events"]
    }
