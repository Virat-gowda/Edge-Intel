import os
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import Optional

from backend.app.config import settings
from backend.app.services.video_engine import video_engine
from backend.app.utils.sample_generator import DATASET_REGISTRY, generate_all_datasets

router = APIRouter(prefix="/video", tags=["Video Engine"])

# ── Dataset registry endpoint ─────────────────────────────────────────────────

@router.get("/datasets")
def list_datasets():
    """
    Return all available sample datasets with file size, profile mapping,
    and whether they are ready on disk.
    """
    result = []
    for profile_id, meta in DATASET_REGISTRY.items():
        path = os.path.join(settings.UPLOAD_DIR, meta["file"])
        exists = os.path.exists(path) and os.path.getsize(path) > 1000
        result.append({
            "profile_id":   profile_id,
            "label":        meta["label"],
            "filename":     meta["file"],
            "source_key":   path,          # pass to /video/control set_source
            "size_kb":      round(os.path.getsize(path) / 1024, 1) if exists else 0,
            "ready":        exists,
        })
    return {"datasets": result, "total": len(result)}


@router.post("/datasets/generate")
def generate_datasets():
    """
    (Re-)generate all 7 synthetic domain datasets on demand.
    Returns list of generated files and their sizes.
    """
    # Temporarily delete existing to force re-generation
    # (only regenerates if file is missing or too small — fast if already present)
    results = generate_all_datasets(settings.UPLOAD_DIR)
    output = []
    for profile_id, path in results.items():
        if path and os.path.exists(path):
            output.append({
                "profile_id": profile_id,
                "file": os.path.basename(path),
                "size_kb": round(os.path.getsize(path) / 1024, 1),
                "status": "ready",
            })
        else:
            output.append({"profile_id": profile_id, "status": "failed"})
    return {"generated": output}

class VideoControlRequest(BaseModel):
    action: str  # play, pause, set_source, set_fps
    source: Optional[str] = None
    fps: Optional[int] = None

@router.get("/status")
def get_video_status():
    return video_engine.get_status()

@router.post("/control")
def control_video(req: VideoControlRequest):
    if req.action == "play":
        video_engine.resume()
    elif req.action == "pause":
        video_engine.pause()
    elif req.action == "set_source":
        if not req.source:
            raise HTTPException(status_code=400, detail="Source path or name required")
        success = video_engine.open_source(req.source)
        if not success:
            raise HTTPException(status_code=400, detail=f"Could not open video source: {req.source}")
    elif req.action == "set_fps":
        if req.fps:
            video_engine.set_fps(req.fps)
    else:
        raise HTTPException(status_code=400, detail="Unknown action")
    return video_engine.get_status()

@router.post("/upload")
def upload_video(file: UploadFile = File(...)):
    allowed_exts = [".mp4", ".avi", ".mov", ".mkv"]
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in allowed_exts:
        raise HTTPException(status_code=400, detail=f"Unsupported video format. Allowed: {allowed_exts}")

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    file_path = os.path.join(settings.UPLOAD_DIR, file.filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Automatically set as current video source
    video_engine.open_source(file_path)

    return {
        "filename": file.filename,
        "saved_path": file_path,
        "status": "UPLOADED_AND_LOADED"
    }
