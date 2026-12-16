"""
DB Persistence Helper — EDGEINTEL
Write-through helpers that persist in-memory engine state to SQLAlchemy tables.
Called from object_history.py, robotics_engine.py, and industrial_engine.py.

Design:
- All writes are non-fatal: on any DB error, log and continue (never crash the main pipeline)
- All imports are deferred to avoid circular imports at module load time
- Uses a fresh session per write (stateless)
"""
import logging
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


def _get_session():
    """Return a new raw SQLAlchemy session. Caller must close it."""
    from backend.app.database import SessionLocal
    return SessionLocal()


# ---------------------------------------------------------------------------
# Object Instance / Observation persistence
# ---------------------------------------------------------------------------

def persist_object_instance(instance_dict: Dict[str, Any]) -> None:
    """
    Upsert an ObjectInstance record into the DB.
    Safe to call repeatedly — uses merge (upsert by instance_id).
    """
    try:
        from backend.app.models.schema import ObjectInstance as DBObjectInstance
        db = _get_session()
        try:
            existing = db.query(DBObjectInstance).filter_by(
                instance_id=instance_dict["instance_id"]
            ).first()

            if existing:
                existing.last_seen = instance_dict.get("last_seen", existing.last_seen)
                existing.observation_count = instance_dict.get("observation_count", existing.observation_count)
                existing.current_condition = instance_dict.get("current_condition", existing.current_condition)
                existing.identity_confidence = instance_dict.get("identity_confidence", existing.identity_confidence)
                existing.known_defects = instance_dict.get("known_defects", [])
                existing.last_known_angle = instance_dict.get("last_known_angle")
            else:
                record = DBObjectInstance(
                    instance_id=instance_dict["instance_id"],
                    object_class=instance_dict["object_class"],
                    product_id=instance_dict.get("product_id"),
                    serial_number=instance_dict.get("serial_number"),
                    camera_id=instance_dict["camera_id"],
                    first_seen=instance_dict.get("first_seen", datetime.utcnow().isoformat()),
                    last_seen=instance_dict.get("last_seen", datetime.utcnow().isoformat()),
                    observation_count=instance_dict.get("observation_count", 1),
                    identity_confidence=instance_dict.get("identity_confidence", "uncertain"),
                    current_condition=instance_dict.get("current_condition", "unknown"),
                    known_defects=instance_dict.get("known_defects", []),  # JSON column name matches schema
                    last_known_angle=instance_dict.get("last_known_angle"),
                )
                db.add(record)
            db.commit()
        finally:
            db.close()
    except Exception as e:
        logger.warning(f"[DB] persist_object_instance failed: {e}")


def persist_inspection_result(
    inspection_id: str,
    instance_id: str,
    camera_id: str,
    result: Dict[str, Any],
) -> None:
    """Persist an inspection verdict to the DB."""
    try:
        from backend.app.models.schema import InspectionResult as DBInspectionResult
        db = _get_session()
        try:
            existing = db.query(DBInspectionResult).filter_by(inspection_id=inspection_id).first()
            if existing:
                db.close()
                return
            record = DBInspectionResult(
                inspection_id=inspection_id,
                instance_id=instance_id,
                camera_id=camera_id,
                verdict=result.get("verdict", "UNCERTAIN"),
                quality_score=result.get("quality_score", 0.0),
                reason=result.get("reason", ""),
                requires_human_review=result.get("requires_human_review", False),
                action=result.get("action", "HOLD_FOR_REVIEW"),
                rule_applied=result.get("rule_applied"),
            )
            db.add(record)
            db.commit()
        finally:
            db.close()
    except Exception as e:
        logger.warning(f"[DB] persist_inspection_result failed: {e}")


def persist_defect_record(
    instance_id: str,
    inspection_id: Optional[str],
    defect: Dict[str, Any],
    is_repeat: bool = False,
) -> None:
    """Persist an individual defect classification to the DB."""
    try:
        from backend.app.models.schema import DefectRecord as DBDefectRecord
        db = _get_session()
        try:
            record = DBDefectRecord(
                instance_id=instance_id,
                inspection_id=inspection_id,
                defect_type=defect.get("type", "unknown"),
                severity=defect.get("severity", "minor"),
                confidence=defect.get("confidence", 0.0),
                evidence=defect.get("evidence", ""),
                location_x=defect.get("location", {}).get("x"),
                location_y=defect.get("location", {}).get("y"),
                is_repeat=is_repeat,
            )
            db.add(record)
            db.commit()
        finally:
            db.close()
    except Exception as e:
        logger.warning(f"[DB] persist_defect_record failed: {e}")


def persist_pose_estimate(instance_id: str, pose: Dict[str, Any]) -> None:
    """Persist a 2D/3D pose estimate to the DB."""
    try:
        from backend.app.models.schema import PoseEstimate as DBPoseEstimate
        db = _get_session()
        try:
            pose_2d = pose.get("2d", pose)  # Support both nested and flat
            pose_3d = pose.get("3d")
            record = DBPoseEstimate(
                instance_id=instance_id,
                center_x=pose_2d.get("center_x", 0.0),
                center_y=pose_2d.get("center_y", 0.0),
                angle_deg=pose_2d.get("angle_deg"),
                orientation=pose_2d.get("orientation"),
                tilt=pose_2d.get("tilt"),
                angle_confidence=pose_2d.get("angle_confidence"),
                x_3d_m=pose_3d.get("x_m") if pose_3d else None,
                y_3d_m=pose_3d.get("y_m") if pose_3d else None,
                z_3d_m=pose_3d.get("z_m") if pose_3d else None,
                has_3d=pose_3d is not None,
            )
            db.add(record)
            db.commit()
        finally:
            db.close()
    except Exception as e:
        logger.warning(f"[DB] persist_pose_estimate failed: {e}")


# ---------------------------------------------------------------------------
# Robotics persistence
# ---------------------------------------------------------------------------

def persist_robot_task(task_dict: Dict[str, Any]) -> None:
    """Upsert a robot task record into the DB."""
    try:
        from backend.app.models.schema import RobotTask as DBRobotTask
        db = _get_session()
        try:
            existing = db.query(DBRobotTask).filter_by(task_id=task_dict["task_id"]).first()
            if existing:
                existing.status = task_dict.get("status", existing.status)
                existing.updated_at = datetime.utcnow()
            else:
                pos = task_dict.get("position", {})
                grasp = task_dict.get("grasp_point", {})
                record = DBRobotTask(
                    task_id=task_dict["task_id"],
                    action=task_dict.get("action", "WAIT"),
                    object_id=task_dict.get("object_id", "UNKNOWN"),
                    object_class=task_dict.get("object_class", "unknown"),
                    position_x=pos.get("x", task_dict.get("position_x", 0.0)),
                    position_y=pos.get("y", task_dict.get("position_y", 0.0)),
                    angle_deg=task_dict.get("angle_deg"),
                    confidence=task_dict.get("confidence", 0.0),
                    grasp_x=grasp.get("x", task_dict.get("grasp_x", 0.0)),
                    grasp_y=grasp.get("y", task_dict.get("grasp_y", 0.0)),
                    source_camera=task_dict.get("source_camera", "CAM-001"),
                    reason=task_dict.get("reason", ""),
                    pose_3d_json=task_dict.get("pose_3d"),
                    status=task_dict.get("status", "PENDING"),
                    validation_passed=task_dict.get("validation_passed", True),
                    validation_message=task_dict.get("validation_message", "OK"),
                )
                db.add(record)
            db.commit()
        finally:
            db.close()
    except Exception as e:
        logger.warning(f"[DB] persist_robot_task failed: {e}")


def persist_robot_execution_event(task_id: str, event: Dict[str, Any]) -> None:
    """Persist a robot execution outcome event to the DB."""
    try:
        from backend.app.models.schema import RobotExecutionEvent as DBRobotExecutionEvent
        db = _get_session()
        try:
            record = DBRobotExecutionEvent(
                task_id=task_id,
                outcome=event.get("outcome", "UNKNOWN"),
                execution_time_ms=event.get("execution_time_ms"),
                simulated=event.get("simulated", True),
                error_message=event.get("error_message"),
            )
            db.add(record)
            db.commit()
        finally:
            db.close()
    except Exception as e:
        logger.warning(f"[DB] persist_robot_execution_event failed: {e}")
