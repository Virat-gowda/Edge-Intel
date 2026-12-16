from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class MetricPoint(BaseModel):
    timestamp: str
    traditional_bytes: int
    goal_bytes: int
    data_reduction_pct: float
    traditional_latency_ms: float
    goal_latency_ms: float
    throughput_kbps: float
    packet_loss_pct: float

class DashboardOverview(BaseModel):
    total_cameras: int
    active_devices: int
    objects_detected: int
    messages_transmitted: int
    total_bandwidth_bytes: int
    avg_latency_ms: float
    data_reduction_pct: float
    system_health: str
    current_mode: str
    cpu_util_pct: float
    mem_util_pct: float
    recent_detections: List[Dict[str, Any]]
    network_metrics_history: List[MetricPoint]

class ExperimentRunCreate(BaseModel):
    name: str
    video_source: str
    goal_type: str
    protocol: str
    duration_sec: float
    simulated_delay_ms: float = 0.0
    simulated_loss_pct: float = 0.0
    notes: Optional[str] = None

class ExperimentRunOut(BaseModel):
    id: int
    experiment_id: str
    name: str
    video_source: str
    goal_type: str
    protocol: str
    duration_sec: float
    traditional_bytes: int
    goal_oriented_bytes: int
    data_reduction_pct: float
    traditional_latency_ms: float
    goal_latency_ms: float
    throughput_kbps: float
    packet_loss_pct: float
    cpu_util_pct: float
    mem_util_pct: float
    security_overhead_pct: float
    simulated_delay_ms: float
    simulated_loss_pct: float
    created_at: datetime
    notes: Optional[str]

    class Config:
        from_attributes = True
