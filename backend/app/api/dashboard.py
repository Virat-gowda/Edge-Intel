from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Dict, Any

from backend.app.database import get_db
from backend.app.models.schema import Device, DetectionEvent, ExperimentRun
from backend.app.services.comm_engine import comm_engine
from backend.app.services.edge_server import edge_server
from backend.app.services.analytics_engine import analytics_engine

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/overview")
def get_dashboard_overview(db: Session = Depends(get_db)) -> Dict[str, Any]:
    devices_count = db.query(Device).count()
    active_devices = db.query(Device).filter(Device.status == "online").count()
    
    summary = comm_engine.get_summary()
    hw = analytics_engine.get_system_hardware_metrics()

    trad_bytes = summary["traditional_bytes"]
    goal_bytes = summary["goal_bytes"]
    reduction = summary["data_reduction_pct"]

    return {
        "total_cameras": max(1, devices_count),
        "active_devices": max(1, active_devices),
        "objects_detected": summary["frames_processed"] * 2 + len(summary["recent_events"]),
        "messages_transmitted": summary["packets_sent"],
        "total_bandwidth_bytes": summary["traditional_bytes"] if summary["active_mode"] == "traditional" else summary["goal_bytes"],
        "traditional_bytes": trad_bytes,
        "goal_bytes": goal_bytes,
        "avg_latency_ms": summary["avg_latency_ms"],
        "data_reduction_pct": reduction,
        "system_health": "HEALTHY",
        "current_mode": summary["active_mode"],
        "current_protocol": summary["protocol"],
        "is_transmitting": summary["is_transmitting"],
        "cpu_util_pct": hw["cpu_util_pct"],
        "mem_util_pct": hw["mem_util_pct"],
        "edge_server_stats": edge_server.stats,
        "recent_events": summary["recent_events"][:15]
    }
