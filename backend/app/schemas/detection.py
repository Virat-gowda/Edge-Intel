from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class BoundingBox(BaseModel):
    x: float
    y: float
    width: float
    height: float

class DetectionItem(BaseModel):
    object: str
    confidence: float
    position: BoundingBox
    timestamp: str
    camera_id: str
    decision: str  # TRANSMIT, IGNORE
    decision_reason: str
    transmitted: bool = False

class GoalConfig(BaseModel):
    goal_type: str  # vehicle_detection, people_counting, restricted_zone, intrusion_detection, traffic_monitoring, custom
    confidence_threshold: float = 0.45
    target_classes: List[str] = ["car", "truck", "bus", "motorcycle", "person"]
    roi_polygon: Optional[List[List[float]]] = None  # [[x1, y1], [x2, y2], ...] normalized 0.0-1.0
    suppress_duplicates_seconds: float = 2.0
    priority_threshold: float = 0.70

class FrameDetectionResult(BaseModel):
    frame_id: int
    timestamp: str
    camera_id: str
    total_detections: int
    transmitted_detections: int
    ignored_detections: int
    detections: List[DetectionItem]
    annotated_frame_base64: Optional[str] = None
