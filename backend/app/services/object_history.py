"""
Object History & Identity Service — EDGEINTEL Extension
Tracks physical object identities over time, links repeated detections,
records defects, pose history and robot operations per object.
Stored in-memory with SQLite persistence via new DB tables.
"""
import uuid
import time
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import numpy as np

# Non-fatal DB persistence (deferred import to avoid circular imports)
try:
    from backend.app.services import db_persistence as _db
    _DB_AVAILABLE = True
except Exception:
    _DB_AVAILABLE = False


def _iou(box_a: Dict, box_b: Dict) -> float:
    """Intersection over Union for two bounding boxes {x, y, width, height}."""
    ax1, ay1 = box_a["x"], box_a["y"]
    ax2, ay2 = ax1 + box_a["width"], ay1 + box_a["height"]
    bx1, by1 = box_b["x"], box_b["y"]
    bx2, by2 = bx1 + box_b["width"], by1 + box_b["height"]

    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    if ix2 <= ix1 or iy2 <= iy1:
        return 0.0
    inter = (ix2 - ix1) * (iy2 - iy1)
    union = (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1) - inter
    return inter / max(union, 1.0)


class ObjectInstance:
    """
    Represents a tracked physical object identity over time.
    Contains full observation + defect + pose + robot operation history.
    """

    def __init__(self, object_class: str, camera_id: str, first_detection: Dict[str, Any]):
        self.instance_id: str = str(uuid.uuid4())[:12].upper()
        self.object_class: str = object_class
        self.product_id: Optional[str] = None  # Set if barcode/QR scan available
        self.serial_number: Optional[str] = None
        self.camera_id: str = camera_id
        self.first_seen: str = datetime.utcnow().isoformat()
        self.last_seen: str = self.first_seen
        self.observation_count: int = 0
        self.identity_confidence: str = "uncertain"  # certain, probable, uncertain

        # History records
        self.observations: List[Dict[str, Any]] = []
        self.defect_history: List[Dict[str, Any]] = []
        self.pose_history: List[Dict[str, Any]] = []
        self.robot_operations: List[Dict[str, Any]] = []
        self.human_verifications: List[Dict[str, Any]] = []

        # Current state
        self.current_position: Dict = first_detection.get("position", {})
        self.current_condition: str = "nominal"  # nominal, defective, unknown
        self.known_defects: List[str] = []
        self.last_known_angle: Optional[float] = None

        # Add first observation
        self.add_observation(first_detection)

    def add_observation(self, detection: Dict[str, Any]) -> Dict[str, Any]:
        self.observation_count += 1
        self.last_seen = datetime.utcnow().isoformat()
        self.current_position = detection.get("position", self.current_position)

        obs = {
            "observation_id": self.observation_count,
            "timestamp": self.last_seen,
            "camera_id": detection.get("camera_id", self.camera_id),
            "confidence": detection.get("confidence", 0.0),
            "position": detection.get("position", {}),
            "pose": detection.get("pose"),
            "defects": detection.get("defects", []),
            "decision": detection.get("decision"),
            "application_profile": detection.get("application_profile"),
        }
        self.observations.append(obs)

        # Keep only last 100 observations per object
        if len(self.observations) > 100:
            self.observations = self.observations[-100:]

        # Update defect tracking
        new_defects = detection.get("defects", [])
        for d in new_defects:
            defect_type = d.get("type", "unknown")
            is_repeat = defect_type in self.known_defects and self.observation_count > 1
            if defect_type not in self.known_defects:
                self.known_defects.append(defect_type)
            self.defect_history.append({
                "timestamp": self.last_seen,
                "observation_id": self.observation_count,
                "defect": d,
                "is_repeat": defect_type in self.known_defects,
            })
            self.current_condition = "defective"
            # Persist defect to DB
            if _DB_AVAILABLE:
                _db.persist_defect_record(self.instance_id, None, d, is_repeat=is_repeat)

        # Pose history
        pose = detection.get("pose")
        if pose:
            self.last_known_angle = pose.get("angle_deg")
            self.pose_history.append({
                "timestamp": self.last_seen,
                "observation_id": self.observation_count,
                "pose": pose,
            })
            if len(self.pose_history) > 50:
                self.pose_history = self.pose_history[-50:]
            # Persist pose to DB (only occasionally to avoid flooding: every 5th observation)
            if _DB_AVAILABLE and self.observation_count % 5 == 1:
                _db.persist_pose_estimate(self.instance_id, pose)

        return obs

    def add_robot_operation(self, operation: Dict[str, Any]) -> None:
        self.robot_operations.append({
            "timestamp": datetime.utcnow().isoformat(),
            **operation,
        })

    def add_human_verification(self, verified_by: str, verdict: str, notes: str = "") -> None:
        self.human_verifications.append({
            "timestamp": datetime.utcnow().isoformat(),
            "verified_by": verified_by,
            "verdict": verdict,
            "notes": notes,
        })
        if verdict == "correct":
            self.identity_confidence = "certain"
            self.current_condition = "nominal"
        elif verdict == "defective":
            self.current_condition = "defective"

    def get_condition_summary(self) -> str:
        """Return a plain-text inspection history narrative."""
        lines = [f"Object: {self.object_class} [{self.instance_id}]"]
        lines.append(f"First seen: {self.first_seen}")
        lines.append(f"Total observations: {self.observation_count}")
        lines.append(f"Known defects: {', '.join(self.known_defects) if self.known_defects else 'None'}")
        lines.append(f"Current condition: {self.current_condition}")
        return "\n".join(lines)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "instance_id": self.instance_id,
            "object_class": self.object_class,
            "product_id": self.product_id,
            "serial_number": self.serial_number,
            "camera_id": self.camera_id,
            "first_seen": self.first_seen,
            "last_seen": self.last_seen,
            "observation_count": self.observation_count,
            "identity_confidence": self.identity_confidence,
            "current_position": self.current_position,
            "current_condition": self.current_condition,
            "known_defects": self.known_defects,
            "last_known_angle": self.last_known_angle,
            "recent_observations": self.observations[-10:],
            "defect_history": self.defect_history[-20:],
            "pose_history": self.pose_history[-20:],
            "robot_operations": self.robot_operations[-10:],
            "human_verifications": self.human_verifications,
        }


class ObjectHistoryService:
    """
    Maintains a registry of tracked ObjectInstances.
    Uses IoU-based spatial matching to link new detections to existing objects.
    Prevents duplicate identity creation for the same physical object.
    """

    def __init__(self):
        # Active tracked objects: {instance_id -> ObjectInstance}
        self._instances: Dict[str, ObjectInstance] = {}
        # Index by camera: {camera_id -> [instance_ids]}
        self._camera_index: Dict[str, List[str]] = {}
        # Matching thresholds
        self.iou_match_threshold: float = 0.35
        self.position_match_radius: float = 80.0  # pixels
        self.lost_timeout_seconds: float = 30.0  # Remove if not seen for 30s

    def _find_matching_instance(
        self, object_class: str, camera_id: str, position: Dict
    ) -> Optional[ObjectInstance]:
        """
        Find the best matching existing ObjectInstance using IoU and class match.
        Returns None if no match above threshold (new object).
        """
        best_match: Optional[ObjectInstance] = None
        best_iou: float = 0.0
        now = time.time()

        for inst in self._instances.values():
            # Must be same class and same camera
            if inst.object_class != object_class:
                continue
            if inst.camera_id != camera_id:
                continue

            # Must have been seen recently (not stale)
            last_ts = datetime.fromisoformat(inst.last_seen).timestamp()
            if now - last_ts > self.lost_timeout_seconds:
                continue

            # Spatial match
            iou = _iou(position, inst.current_position)
            if iou > best_iou and iou >= self.iou_match_threshold:
                best_iou = iou
                best_match = inst

        return best_match

    def process_detection(
        self, detection: Dict[str, Any], camera_id: str = "CAM-001"
    ) -> Tuple[ObjectInstance, bool]:
        """
        Match detection to existing object or create new instance.
        Returns (instance, is_new_object).
        """
        obj_class = detection.get("object", "unknown")
        position = detection.get("position", {"x": 0, "y": 0, "width": 1, "height": 1})

        existing = self._find_matching_instance(obj_class, camera_id, position)

        if existing:
            existing.add_observation({**detection, "camera_id": camera_id})
            # Persist updated instance state
            if _DB_AVAILABLE:
                _db.persist_object_instance(existing.to_dict())
            return existing, False
        else:
            new_inst = ObjectInstance(obj_class, camera_id, {**detection, "camera_id": camera_id})
            self._instances[new_inst.instance_id] = new_inst
            if camera_id not in self._camera_index:
                self._camera_index[camera_id] = []
            self._camera_index[camera_id].append(new_inst.instance_id)
            # Persist new instance
            if _DB_AVAILABLE:
                _db.persist_object_instance(new_inst.to_dict())
            return new_inst, True

    def process_frame(
        self, detections: List[Dict[str, Any]], camera_id: str = "CAM-001"
    ) -> List[Dict[str, Any]]:
        """
        Process all detections in a frame, returning enriched detections
        with instance_id, is_new, observation_count, known_defects, repeat_defect.
        """
        enriched = []
        for det in detections:
            inst, is_new = self.process_detection(det, camera_id)
            # Detect repeat defects
            new_defects = [d.get("type") for d in det.get("defects", [])]
            repeat_defect = any(d in inst.known_defects for d in new_defects if inst.observation_count > 1)
            enriched.append({
                **det,
                "instance_id": inst.instance_id,
                "is_new_object": is_new,
                "observation_count": inst.observation_count,
                "current_condition": inst.current_condition,
                "known_defects": inst.known_defects,
                "repeat_defect_detected": repeat_defect,
                "identity_confidence": inst.identity_confidence,
            })
        return enriched

    def cleanup_stale(self) -> int:
        """Remove objects not seen recently. Returns count removed."""
        now = time.time()
        stale_ids = [
            iid for iid, inst in self._instances.items()
            if now - datetime.fromisoformat(inst.last_seen).timestamp() > 300  # 5 minutes
        ]
        for iid in stale_ids:
            del self._instances[iid]
        return len(stale_ids)

    def get_instance(self, instance_id: str) -> Optional[Dict[str, Any]]:
        inst = self._instances.get(instance_id)
        return inst.to_dict() if inst else None

    def list_instances(
        self, camera_id: Optional[str] = None, object_class: Optional[str] = None,
        condition: Optional[str] = None, limit: int = 100
    ) -> List[Dict[str, Any]]:
        result = list(self._instances.values())
        if camera_id:
            result = [i for i in result if i.camera_id == camera_id]
        if object_class:
            result = [i for i in result if i.object_class == object_class]
        if condition:
            result = [i for i in result if i.current_condition == condition]
        result.sort(key=lambda i: i.last_seen, reverse=True)
        return [i.to_dict() for i in result[:limit]]

    def get_stats(self) -> Dict[str, Any]:
        total = len(self._instances)
        defective = sum(1 for i in self._instances.values() if i.current_condition == "defective")
        nominal = sum(1 for i in self._instances.values() if i.current_condition == "nominal")
        classes: Dict[str, int] = {}
        for inst in self._instances.values():
            classes[inst.object_class] = classes.get(inst.object_class, 0) + 1
        return {
            "total_tracked": total,
            "nominal": nominal,
            "defective": defective,
            "unknown": total - nominal - defective,
            "by_class": classes,
        }


# Global singleton
object_history = ObjectHistoryService()
