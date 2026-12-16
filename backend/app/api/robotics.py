"""
Robotics API — EDGEINTEL Extension
GET/POST /api/robotics/*
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any

from backend.app.services.robotics_engine import robotics_engine

router = APIRouter(prefix="/robotics", tags=["Robotics"])


class RoboticsConfigRequest(BaseModel):
    enabled: bool = True
    auto_execute: bool = False
    min_action_confidence: float = 0.70


class ExecuteTaskRequest(BaseModel):
    task_id: str


class WorkspaceRequest(BaseModel):
    image_x_min: float = 50.0
    image_x_max: float = 1200.0
    image_y_min: float = 50.0
    image_y_max: float = 700.0
    min_action_confidence: float = 0.70


@router.get("/status")
def get_robotics_status():
    return {
        "stats": robotics_engine.get_stats(),
        "adapter": robotics_engine.adapter.get_status(),
        "workspace": {
            "image_x": [robotics_engine.workspace.image_x_min, robotics_engine.workspace.image_x_max],
            "image_y": [robotics_engine.workspace.image_y_min, robotics_engine.workspace.image_y_max],
            "min_confidence": robotics_engine.workspace.min_action_confidence,
        },
    }


@router.post("/config")
def configure_robotics(req: RoboticsConfigRequest):
    robotics_engine.enabled = req.enabled
    robotics_engine.auto_execute = req.auto_execute
    robotics_engine.workspace.min_action_confidence = req.min_action_confidence
    return {"success": True, "stats": robotics_engine.get_stats()}


@router.post("/workspace")
def set_workspace(req: WorkspaceRequest):
    robotics_engine.workspace.image_x_min = req.image_x_min
    robotics_engine.workspace.image_x_max = req.image_x_max
    robotics_engine.workspace.image_y_min = req.image_y_min
    robotics_engine.workspace.image_y_max = req.image_y_max
    robotics_engine.workspace.min_action_confidence = req.min_action_confidence
    return {"success": True, "message": "Workspace constraints updated"}


@router.get("/tasks")
def list_tasks(status: Optional[str] = None, limit: int = 50):
    return {"tasks": robotics_engine.list_tasks(status=status, limit=limit)}


@router.post("/execute")
def execute_task(req: ExecuteTaskRequest):
    result = robotics_engine.execute_task(req.task_id)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Task '{req.task_id}' not found in queue")
    return {"result": result}


@router.delete("/queue")
def clear_queue():
    count = robotics_engine.clear_queue()
    return {"cleared": count, "message": f"Removed {count} pending tasks from queue"}
