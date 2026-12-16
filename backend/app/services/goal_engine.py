import time
from typing import List, Dict, Any, Tuple, Optional
from datetime import datetime
import numpy as np

class GoalOrientedIntelligenceEngine:
    """
    Goal-Oriented Communication Engine.
    Filters raw AI detections into task-relevant structured events, suppressing redundant
    transmissions and explaining transparently why each event was either TRANSMITTED or IGNORED.
    """
    def __init__(self):
        # Supported Goals
        self.supported_goals = {
            "vehicle_detection": {
                "name": "Vehicle Detection",
                "classes": ["car", "truck", "bus", "motorcycle"],
                "description": "Transmit only motor vehicles for fleet and traffic tracking"
            },
            "people_counting": {
                "name": "People Counting & Pedestrian Monitoring",
                "classes": ["person"],
                "description": "Transmit human detections for crowd density and foot traffic"
            },
            "restricted_zone": {
                "name": "Restricted-Zone Perimeter Security",
                "classes": ["car", "truck", "person", "motorcycle"],
                "roi": [350, 150, 580, 380], # [x1, y1, x2, y2]
                "description": "Transmit only objects that enter or intersect the restricted zone"
            },
            "intrusion_detection": {
                "name": "Object Intrusion Alert",
                "classes": ["person"],
                "roi": [350, 150, 580, 380],
                "description": "High-priority alert for human unauthorized intrusion into security perimeter"
            },
            "traffic_monitoring": {
                "name": "Traffic Congestion & Road Safety",
                "classes": ["car", "bus", "truck"],
                "description": "Transmit vehicle movements and bottleneck alerts"
            },
            "custom": {
                "name": "Custom Goal Configuration",
                "classes": ["car", "person"],
                "description": "Customizable target classes and bounding conditions"
            },
            # ─── INDUSTRIAL & ROBOTICS EXTENSION GOALS ───────────────────────
            "product_inspection": {
                "name": "Industrial Product Inspection",
                "classes": ["product", "component", "assembly", "box", "bottle", "book",
                            "cup", "bowl", "vase", "laptop", "cell phone", "remote", "keyboard"],
                "description": "Transmit product detections for quality inspection pipeline"
            },
            "defect_detection": {
                "name": "Defect Detection & Quality Control",
                "classes": ["product", "component", "assembly", "bottle", "cup", "bowl"],
                "description": "Transmit only objects flagged with defects or quality issues"
            },
            "orientation_check": {
                "name": "Orientation & Pose Verification",
                "classes": ["product", "component", "bottle", "box", "cup", "bowl",
                            "book", "laptop", "keyboard", "remote"],
                "description": "Detect incorrectly oriented or upside-down products"
            },
            "assembly_verification": {
                "name": "Assembly Completeness Verification",
                "classes": ["component", "assembly", "product"],
                "description": "Verify all required components are present and correctly assembled"
            },
            "object_positioning": {
                "name": "Object Position & Coordinate Estimation",
                "classes": ["car", "truck", "bus", "person", "product", "component",
                            "box", "bottle", "cup", "bowl", "book", "laptop",
                            "cell phone", "remote", "keyboard", "pallet"],
                "description": "Transmit precise 2D position and orientation for robotics and tracking"
            },
            "inventory_tracking": {
                "name": "Warehouse Inventory Tracking",
                "classes": ["box", "bottle", "pallet", "product", "component"],
                "description": "Track inventory items, locations and movement events in warehouse zones"
            },
            "proximity_alert": {
                "name": "Human-Robot Proximity Safety Alert",
                "classes": ["person"],
                "description": "Alert when humans enter robot operating zones for collaborative safety"
            },
        }
        
        # State: duplicate suppression memory {obj_key: last_seen_time}
        self.recent_events_cache: Dict[str, float] = {}
        self.duplicate_window_seconds: float = 2.0
        
        # Active configuration
        self.active_goal_key: str = "restricted_zone"
        self.confidence_threshold: float = 0.50
        self.custom_classes: List[str] = ["car", "bus", "person"]
        self.custom_roi: Optional[List[int]] = [350, 150, 580, 380] # [x1, y1, x2, y2]

    def set_goal(self, goal_key: str, confidence_threshold: Optional[float] = None, custom_roi: Optional[List[int]] = None):
        if goal_key in self.supported_goals:
            self.active_goal_key = goal_key
        if confidence_threshold is not None:
            self.confidence_threshold = max(0.1, min(confidence_threshold, 0.99))
        if custom_roi is not None:
            self.custom_roi = custom_roi

    def _is_inside_roi(self, bbox: Dict[str, float], roi: List[int]) -> Tuple[bool, float]:
        """
        Calculates if the bounding box intersects or is contained within the ROI.
        Returns: (is_inside, overlap_ratio)
        """
        bx1, by1 = bbox["x"], bbox["y"]
        bx2, by2 = bx1 + bbox["width"], by1 + bbox["height"]
        rx1, ry1, rx2, ry2 = roi

        # Intersection box
        ix1 = max(bx1, rx1)
        iy1 = max(by1, ry1)
        ix2 = min(bx2, rx2)
        iy2 = min(by2, ry2)

        if ix1 < ix2 and iy1 < iy2:
            intersection_area = (ix2 - ix1) * (iy2 - iy1)
            box_area = bbox["width"] * bbox["height"]
            overlap_ratio = intersection_area / max(box_area, 1.0)
            return True, overlap_ratio
        return False, 0.0

    def evaluate_detection(
        self,
        raw_detection: Dict[str, Any],
        camera_id: str = "CAM-001"
    ) -> Dict[str, Any]:
        """
        Applies Goal-Oriented Rules:
        1. Confidence Threshold Filtering
        2. Object Class Relevance Filtering
        3. Region of Interest (ROI) Spatial Constraint
        4. Temporal Duplicate Event Suppression
        Returns annotated detection with transparent decision & reason.
        """
        obj_class = raw_detection.get("object", "").lower()
        confidence = raw_detection.get("confidence", 0.0)
        pos = raw_detection.get("position", {"x": 0, "y": 0, "width": 0, "height": 0})
        timestamp_str = datetime.utcnow().isoformat()
        
        goal_info = self.supported_goals.get(self.active_goal_key, self.supported_goals["custom"])
        allowed_classes = self.custom_classes if self.active_goal_key == "custom" else goal_info.get("classes", [])
        roi = self.custom_roi or goal_info.get("roi")

        # Decision rule 1: Confidence threshold
        if confidence < self.confidence_threshold:
            return {
                "object": obj_class,
                "confidence": confidence,
                "position": pos,
                "timestamp": timestamp_str,
                "camera_id": camera_id,
                "decision": "IGNORE",
                "decision_reason": f"Below confidence threshold ({confidence:.2f} < {self.confidence_threshold:.2f})",
                "transmitted": False
            }

        # Decision rule 2: Class relevance to configured goal
        if obj_class not in allowed_classes:
            return {
                "object": obj_class,
                "confidence": confidence,
                "position": pos,
                "timestamp": timestamp_str,
                "camera_id": camera_id,
                "decision": "IGNORE",
                "decision_reason": f"Irrelevant class '{obj_class}' for goal '{self.active_goal_key}'",
                "transmitted": False
            }

        # Decision rule 3: Region of Interest (ROI) filtering
        if roi:
            inside, overlap = self._is_inside_roi(pos, roi)
            if not inside:
                return {
                    "object": obj_class,
                    "confidence": confidence,
                    "position": pos,
                    "timestamp": timestamp_str,
                    "camera_id": camera_id,
                    "decision": "IGNORE",
                    "decision_reason": f"Outside restricted ROI area (Zone: [{roi[0]},{roi[1]},{roi[2]},{roi[3]}])",
                    "transmitted": False
                }

        # Decision rule 4: Temporal duplicate suppression
        # Discretize position into a grid bin to recognize the same stationary or slowly moving object
        grid_x = int(pos["x"] // 50)
        grid_y = int(pos["y"] // 50)
        dedup_key = f"{camera_id}_{obj_class}_{grid_x}_{grid_y}"
        current_time = time.time()
        
        if dedup_key in self.recent_events_cache:
            time_since_last = current_time - self.recent_events_cache[dedup_key]
            if time_since_last < self.duplicate_window_seconds:
                return {
                    "object": obj_class,
                    "confidence": confidence,
                    "position": pos,
                    "timestamp": timestamp_str,
                    "camera_id": camera_id,
                    "decision": "IGNORE",
                    "decision_reason": f"Duplicate event suppressed (reported {time_since_last:.1f}s ago)",
                    "transmitted": False
                }

        # Event is approved for transmission!
        self.recent_events_cache[dedup_key] = current_time
        # Clean old cache keys periodically
        if len(self.recent_events_cache) > 500:
            self.recent_events_cache = {
                k: t for k, t in self.recent_events_cache.items()
                if current_time - t < self.duplicate_window_seconds * 2
            }

        reason = "Task-relevant target detected"
        if roi:
            reason = f"High-priority alert: '{obj_class}' inside restricted zone"

        return {
            "object": obj_class,
            "confidence": confidence,
            "position": pos,
            "timestamp": timestamp_str,
            "camera_id": camera_id,
            "decision": "TRANSMIT",
            "decision_reason": reason,
            "transmitted": True
        }

    def process_frame_detections(
        self,
        raw_detections: List[Dict[str, Any]],
        camera_id: str = "CAM-001"
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Returns:
            all_annotated: list of all detections with evaluation tags
            transmitted: list of only the detections approved to be sent
        """
        all_annotated = []
        transmitted = []
        for det in raw_detections:
            evaluated = self.evaluate_detection(det, camera_id)
            all_annotated.append(evaluated)
            if evaluated["decision"] == "TRANSMIT":
                transmitted.append(evaluated)
        return all_annotated, transmitted

# Global Singleton
goal_engine = GoalOrientedIntelligenceEngine()
