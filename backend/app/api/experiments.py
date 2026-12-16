from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from backend.app.database import get_db
from backend.app.models.schema import ExperimentRun
from backend.app.schemas.analytics import ExperimentRunCreate, ExperimentRunOut
from backend.app.services.analytics_engine import analytics_engine

router = APIRouter(prefix="/experiments", tags=["Experiments"])

@router.get("/history", response_model=List[ExperimentRunOut])
def get_experiment_history(db: Session = Depends(get_db)):
    return db.query(ExperimentRun).order_by(ExperimentRun.created_at.desc()).limit(50).all()

@router.post("/run", response_model=ExperimentRunOut)
def run_experiment(req: ExperimentRunCreate, db: Session = Depends(get_db)):
    try:
        exp = analytics_engine.run_comparative_experiment(
            db=db,
            name=req.name,
            video_source=req.video_source,
            goal_type=req.goal_type,
            protocol=req.protocol,
            frames_to_test=int(max(10, req.duration_sec * 15)),
            simulated_delay_ms=req.simulated_delay_ms,
            simulated_loss_pct=req.simulated_loss_pct,
            notes=req.notes or ""
        )
        return exp
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Experiment failed: {str(e)}")
