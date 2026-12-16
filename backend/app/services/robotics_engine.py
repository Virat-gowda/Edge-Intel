"""
Robotics Integration Engine — EDGEINTEL Extension
Implements a simulated robot with:
- Structured command generation (PICK, PLACE, REJECT, INSPECT, WAIT, REVIEW)
- Workspace constraint validation
- Command tracking and execution history
- Extensible adapter pattern for ROS2, MQTT, OPC-UA

SAFETY: Physical robot commands require external hardware safety interlocks.
This service generates validated task instructions; execution is the
responsibility of the downstream robot controller.
"""
import uuid
import time
from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum

# Non-fatal DB persistence
try:
    from backend.app.services import db_persistence as _db
    _DB_AVAILABLE = True
except Exception:
    _DB_AVAILABLE = False


class RobotAction(str, Enum):
    PICK = "PICK"
    PLACE = "PLACE"
    REJECT = "REJECT"
    INSPECT = "INSPECT"
    WAIT = "WAIT"
    REQUEST_HUMAN_REVIEW = "REQUEST_HUMAN_REVIEW"
    HOME = "HOME"
    ABORT = "ABORT"


class TaskStatus(str, Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    REJECTED = "REJECTED"
    AWAITING_REVIEW = "AWAITING_REVIEW"


# Type alias for readability
Tuple_bool_str = tuple  # (bool, str)


class WorkspaceConstraints:
    """
    Defines robot workspace limits in image pixel coordinates and
    (optionally) real-world coordinates.
    All commands must be validated against these before dispatch.
    """

    def __init__(self):
        # Image-space workspace (pixels)
        self.image_x_min: float = 50.0
        self.image_x_max: float = 1200.0
        self.image_y_min: float = 50.0
        self.image_y_max: float = 700.0

        # Real-world workspace (mm) — only used if 3D pose available
        self.real_x_min_mm: float = -500.0
        self.real_x_max_mm: float = 500.0
        self.real_y_min_mm: float = -500.0
        self.real_y_max_mm: float = 500.0
        self.real_z_min_mm: float = 0.0
        self.real_z_max_mm: float = 400.0

        # Confidence requirement for autonomous action
        self.min_action_confidence: float = 0.70

    def validate_image_coords(self, x: float, y: float) -> Tuple_bool_str:
        if not (self.image_x_min <= x <= self.image_x_max):
            return False, f"X={x:.1f} outside workspace [{self.image_x_min}, {self.image_x_max}]"
        if not (self.image_y_min <= y <= self.image_y_max):
            return False, f"Y={y:.1f} outside workspace [{self.image_y_min}, {self.image_y_max}]"
        return True, "OK"

    def validate_confidence(self, confidence: float) -> Tuple_bool_str:
        if confidence < self.min_action_confidence:
            return False, f"Confidence {confidence:.2f} below minimum {self.min_action_confidence}"
        return True, "OK"


# Type alias for readability
Tuple_bool_str = tuple  # (bool, str)


class RobotTask:
    """A single validated robot instruction."""

    def __init__(
        self,
        action: RobotAction,
        object_id: str,
        object_class: str,
        position_x: float,
        position_y: float,
        angle_deg: float,
        confidence: float,
        grasp_x: float,
        grasp_y: float,
        source_camera: str,
        reason: str,
        pose_3d: Optional[Dict] = None,
    ):
        self.task_id: str = f"TASK-{uuid.uuid4().hex[:8].upper()}"
        self.action: RobotAction = action
        self.object_id: str = object_id
        self.object_class: str = object_class
        self.position_x: float = position_x
        self.position_y: float = position_y
        self.angle_deg: float = angle_deg
        self.confidence: float = confidence
        self.grasp_x: float = grasp_x
        self.grasp_y: float = grasp_y
        self.source_camera: str = source_camera
        self.reason: str = reason
        self.pose_3d: Optional[Dict] = pose_3d
        self.status: TaskStatus = TaskStatus.PENDING
        self.created_at: str = datetime.utcnow().isoformat()
        self.updated_at: str = self.created_at
        self.execution_log: List[Dict[str, Any]] = []
        self.validation_passed: bool = True
        self.validation_message: str = "OK"

    def execute_simulated(self) -> Dict[str, Any]:
        """Simulate task execution with realistic timing and outcome."""
        self.status = TaskStatus.IN_PROGRESS
        self.updated_at = datetime.utcnow().isoformat()

        start_t = time.time()
        # Simulate robot movement time (100-500ms per action)
        import time as _time
        _time.sleep(0.1)
        elapsed_ms = (time.time() - start_t) * 1000.0

        # Simulate success probability based on confidence
        success_prob = min(0.98, self.confidence * 1.1)
        import random
        success = random.random() < success_prob

        if success:
            self.status = TaskStatus.COMPLETED
            outcome = "SUCCESS"
        else:
            self.status = TaskStatus.FAILED
            outcome = "GRIPPER_MISS"

        self.updated_at = datetime.utcnow().isoformat()
        event = {
            "timestamp": self.updated_at,
            "outcome": outcome,
            "execution_time_ms": round(elapsed_ms, 1),
            "simulated": True,
        }
        self.execution_log.append(event)
        return event

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "action": self.action.value,
            "object_id": self.object_id,
            "object_class": self.object_class,
            "position": {"x": self.position_x, "y": self.position_y},
            "angle_deg": self.angle_deg,
            "confidence": self.confidence,
            "grasp_point": {"x": self.grasp_x, "y": self.grasp_y},
            "source_camera": self.source_camera,
            "reason": self.reason,
            "pose_3d": self.pose_3d,
            "status": self.status.value,
            "validation_passed": self.validation_passed,
            "validation_message": self.validation_message,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "execution_log": self.execution_log,
        }


class SimulatedRobotAdapter:
    """
    Simulated robot that executes task instructions in-process.
    Replace with ROS2 / MQTT / OPC-UA adapter for real hardware.
    """

    def __init__(self):
        self.name = "SIMULATED_ROBOT_v1"
        self.is_connected = True
        self.current_task: Optional[RobotTask] = None

    def execute(self, task: RobotTask) -> Dict[str, Any]:
        self.current_task = task
        result = task.execute_simulated()
        self.current_task = None
        return result

    def get_status(self) -> Dict[str, Any]:
        return {
            "adapter": self.name,
            "connected": self.is_connected,
            "current_task": self.current_task.task_id if self.current_task else None,
        }


class RoboticsEngine:
    """
    Main robotics integration service.
    - Plans robot actions from enriched detections (with pose + inspection result)
    - Validates coordinates against workspace constraints
    - Dispatches to robot adapter
    - Tracks execution history
    """

    def __init__(self):
        self.workspace = WorkspaceConstraints()
        self.adapter = SimulatedRobotAdapter()
        self.task_queue: List[RobotTask] = []
        self.task_history: List[RobotTask] = []
        self.enabled: bool = True
        self.auto_execute: bool = False  # Set True to auto-dispatch simulated tasks
        self._total_tasks: int = 0
        self._completed: int = 0
        self._failed: int = 0

    def plan_task_from_detection(
        self, detection: Dict[str, Any], camera_id: str = "CAM-001"
    ) -> Optional[RobotTask]:
        """
        Decide what robot action to take based on detection + inspection result.
        Returns None if no action is required.
        """
        if not self.enabled:
            return None

        confidence = detection.get("confidence", 0.0)
        position = detection.get("position", {})
        pose = detection.get("pose", {})
        pose_2d = pose.get("2d", {}) if pose else {}
        pose_3d = pose.get("3d") if pose else None
        inspection = detection.get("inspection_result")
        condition = detection.get("condition", "nominal")
        defects = detection.get("defects", [])
        instance_id = detection.get("instance_id", "UNKNOWN")
        obj_class = detection.get("object", "unknown")

        center_x = pose_2d.get("center_x", position.get("x", 0) + position.get("width", 0) / 2)
        center_y = pose_2d.get("center_y", position.get("y", 0) + position.get("height", 0) / 2)
        angle_deg = pose_2d.get("angle_deg", 0.0)

        # Validate workspace
        valid_coords, coord_msg = self.workspace.validate_image_coords(center_x, center_y)
        valid_conf, conf_msg = self.workspace.validate_confidence(confidence)

        # Determine action
        if inspection and inspection.get("action") == "REJECT":
            action = RobotAction.REJECT
            reason = f"Inspection FAIL: {inspection.get('reason', 'defect detected')}"
        elif inspection and inspection.get("requires_human_review"):
            action = RobotAction.REQUEST_HUMAN_REVIEW
            reason = f"Human review required: {inspection.get('reason', '')}"
        elif condition == "defective":
            action = RobotAction.REJECT
            reason = f"Object defective: {', '.join([d.get('type','?') for d in defects])}"
        elif not valid_conf:
            action = RobotAction.WAIT
            reason = f"Low confidence — waiting: {conf_msg}"
        elif not valid_coords:
            action = RobotAction.WAIT
            reason = f"Object outside workspace: {coord_msg}"
        else:
            action = RobotAction.PICK
            reason = "Object in workspace, nominal condition, confidence sufficient"

        # Grasp point = center of bounding box
        grasp_x = center_x
        grasp_y = center_y

        task = RobotTask(
            action=action,
            object_id=instance_id,
            object_class=obj_class,
            position_x=center_x,
            position_y=center_y,
            angle_deg=angle_deg,
            confidence=confidence,
            grasp_x=grasp_x,
            grasp_y=grasp_y,
            source_camera=camera_id,
            reason=reason,
            pose_3d=pose_3d,
        )

        # Validation flags
        if not valid_coords:
            task.validation_passed = False
            task.validation_message = coord_msg
        elif not valid_conf:
            task.validation_passed = False
            task.validation_message = conf_msg

        self._total_tasks += 1
        self.task_queue.append(task)

        # Persist task to DB
        if _DB_AVAILABLE:
            _db.persist_robot_task(task.to_dict())

        # Auto-execute if enabled
        if self.auto_execute and task.validation_passed and action == RobotAction.PICK:
            self.execute_task(task.task_id)

        return task

    def execute_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Execute a pending task through the robot adapter."""
        task = next((t for t in self.task_queue if t.task_id == task_id), None)
        if not task:
            return None
        if not task.validation_passed:
            return {"error": f"Cannot execute invalid task: {task.validation_message}"}

        result = self.adapter.execute(task)
        self.task_queue.remove(task)
        self.task_history.insert(0, task)
        if len(self.task_history) > 500:
            self.task_history = self.task_history[:500]

        if task.status == TaskStatus.COMPLETED:
            self._completed += 1
        else:
            self._failed += 1

        # Persist execution outcome to DB
        if _DB_AVAILABLE:
            _db.persist_robot_task(task.to_dict())  # update status
            _db.persist_robot_execution_event(task.task_id, result)

        return result

    def get_stats(self) -> Dict[str, Any]:
        pending = sum(1 for t in self.task_queue if t.status == TaskStatus.PENDING)
        return {
            "enabled": self.enabled,
            "auto_execute": self.auto_execute,
            "adapter": self.adapter.get_status(),
            "total_tasks": self._total_tasks,
            "completed": self._completed,
            "failed": self._failed,
            "pending_in_queue": pending,
            "queue_length": len(self.task_queue),
        }

    def list_tasks(
        self, status: Optional[str] = None, limit: int = 50
    ) -> List[Dict[str, Any]]:
        all_tasks = self.task_queue + self.task_history
        if status:
            all_tasks = [t for t in all_tasks if t.status.value == status]
        return [t.to_dict() for t in all_tasks[:limit]]

    def clear_queue(self) -> int:
        count = len(self.task_queue)
        self.task_queue.clear()
        return count


# Global singleton
robotics_engine = RoboticsEngine()
