from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.schema import ExperimentRun
from backend.app.services.analytics_engine import analytics_engine

router = APIRouter(prefix="/reports", tags=["Reports & Export"])

@router.get("/export/csv")
def export_csv_report(db: Session = Depends(get_db)):
    experiments = db.query(ExperimentRun).order_by(ExperimentRun.created_at.desc()).all()
    csv_data = analytics_engine.export_csv_report(experiments)
    
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=edgeintel_benchmark_report.csv"}
    )
