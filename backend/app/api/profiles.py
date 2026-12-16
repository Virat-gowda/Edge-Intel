"""
Application Profiles API — EDGEINTEL Extension
GET/POST /api/profiles/*
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from backend.app.services.application_profiles import profile_manager

router = APIRouter(prefix="/profiles", tags=["Application Profiles"])


class SetProfileRequest(BaseModel):
    profile_id: str


class CreateProfileRequest(BaseModel):
    profile_id: Optional[str] = None
    name: str
    description: str
    icon: str = "⚙️"
    ai_goals: List[str] = ["custom"]
    default_goal: str = "custom"
    transmission_mode: str = "goal_oriented"
    protocol: str = "TCP"
    confidence_threshold: float = 0.50
    enable_pose: bool = False
    enable_defect: bool = False
    enable_tracking: bool = False
    enable_robotics: bool = False
    target_classes: List[str] = ["car", "person"]
    roi: Optional[List[int]] = None
    comm_strategy: str = "metadata_only"
    dashboard_widgets: List[str] = []


@router.get("")
def list_profiles():
    return {
        "profiles": profile_manager.list_profiles(),
        "active_profile_id": profile_manager.active_profile_id,
        "active_profile": profile_manager.get_active_profile_dict(),
    }


@router.get("/active")
def get_active_profile():
    return profile_manager.get_active_profile_dict()


@router.post("/activate")
def activate_profile(req: SetProfileRequest):
    success = profile_manager.set_active_profile(req.profile_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Profile '{req.profile_id}' not found")
    # Also configure the goal engine with the profile's default goal
    from backend.app.services.goal_engine import goal_engine
    profile = profile_manager.active_profile
    goal_engine.set_goal(
        profile.default_goal,
        confidence_threshold=profile.confidence_threshold
    )
    return {
        "success": True,
        "active_profile": profile_manager.get_active_profile_dict(),
        "message": f"Profile '{profile.name}' activated successfully",
    }


@router.get("/{profile_id}")
def get_profile(profile_id: str):
    profile = profile_manager.get_profile(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail=f"Profile '{profile_id}' not found")
    return profile


@router.post("")
def create_custom_profile(req: CreateProfileRequest):
    profile_data = req.model_dump()
    result = profile_manager.create_user_profile(profile_data)
    return {"success": True, "profile": result}
