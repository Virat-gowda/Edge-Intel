from fastapi import APIRouter
from typing import Dict, Any

from backend.app.services.edge_server import edge_server
from backend.app.services.comm_engine import comm_engine
from backend.app.services.analytics_engine import analytics_engine

router = APIRouter(prefix="/network", tags=["Network Analytics"])

@router.get("/metrics")
def get_network_metrics() -> Dict[str, Any]:
    summary = comm_engine.get_summary()
    hw = analytics_engine.get_system_hardware_metrics()
    
    # Calculate empirical throughput in kbps
    time_elapsed = max(1.0, summary["frames_processed"] / 15.0) # Approx based on frame rate
    active_bytes = summary["goal_bytes"] if summary["active_mode"] == "goal_oriented" else summary["traditional_bytes"]
    throughput_kbps = (active_bytes * 8.0 / 1024.0) / time_elapsed

    return {
        "active_mode": summary["active_mode"],
        "protocol": summary["protocol"],
        "traditional_bytes": summary["traditional_bytes"],
        "goal_bytes": summary["goal_bytes"],
        "data_reduction_pct": summary["data_reduction_pct"],
        "avg_latency_ms": summary["avg_latency_ms"],
        "throughput_kbps": round(throughput_kbps, 2),
        "packet_loss_pct": summary["packet_loss_pct"],
        "packets_sent": summary["packets_sent"],
        "packets_received": summary["packets_received"],
        "security_overhead_ms": summary["security_encryption_overhead_ms"],
        "cpu_util_pct": hw["cpu_util_pct"],
        "mem_util_pct": hw["mem_util_pct"],
        "edge_server": edge_server.stats
    }
