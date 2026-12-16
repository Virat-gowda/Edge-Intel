from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class TransmissionStartRequest(BaseModel):
    mode: str = "goal_oriented"  # traditional, goal_oriented
    protocol: str = "TCP"  # TCP, UDP
    camera_id: str = "CAM-001"
    session_id: Optional[str] = None
    target_goal: str = "restricted_zone"
    encryption: bool = True
    simulated_delay_ms: float = 0.0
    simulated_packet_loss_pct: float = 0.0
    application_profile: Optional[str] = None  # e.g. smart_traffic, industrial_inspection

class TransmissionStopRequest(BaseModel):
    session_id: str

class StructuredMetadataPayload(BaseModel):
    message_id: str
    camera_id: str
    session_id: str
    timestamp: str
    goal_type: str
    detections: List[Dict[str, Any]]
    device_signature: str
    frame_sequence: int

class CommunicationStats(BaseModel):
    is_transmitting: bool
    current_mode: str
    current_protocol: str
    session_id: Optional[str]
    total_frames_processed: int
    total_bytes_transmitted: int
    packets_sent: int
    packets_received: int
    packets_lost: int
    avg_latency_ms: float
    current_throughput_kbps: float
    data_reduction_pct: float
