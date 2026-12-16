from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from backend.app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), default="operator")  # admin, operator, viewer
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    audit_logs = relationship("AuditLog", back_populates="user")


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String(50), unique=True, index=True, nullable=False)  # e.g., CAM-001
    name = Column(String(100), nullable=False)
    device_type = Column(String(50), default="edge_camera")  # edge_camera, drone, iot_gateway
    ip_address = Column(String(45), default="127.0.0.1")
    status = Column(String(20), default="online")  # online, offline, degraded
    secret_token = Column(String(100), nullable=False)
    last_seen = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

    detections = relationship("DetectionEvent", back_populates="device")


class DetectionEvent(Base):
    __tablename__ = "detections"

    id = Column(Integer, primary_key=True, index=True)
    camera_id = Column(String(50), ForeignKey("devices.device_id"), index=True, nullable=False)
    session_id = Column(String(100), index=True, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    object_class = Column(String(50), nullable=False)
    confidence = Column(Float, nullable=False)
    bbox_x = Column(Float, nullable=False)
    bbox_y = Column(Float, nullable=False)
    bbox_w = Column(Float, nullable=False)
    bbox_h = Column(Float, nullable=False)
    goal_type = Column(String(50), nullable=False)
    decision = Column(String(20), nullable=False)  # TRANSMIT, IGNORE
    decision_reason = Column(String(255), nullable=False)
    transmitted = Column(Boolean, default=False)
    metadata_json = Column(JSON, nullable=True)

    device = relationship("Device", back_populates="detections")


class TransmittedMessage(Base):
    __tablename__ = "transmitted_messages"

    id = Column(Integer, primary_key=True, index=True)
    message_id = Column(String(64), unique=True, index=True, nullable=False)
    session_id = Column(String(100), index=True, nullable=False)
    camera_id = Column(String(50), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    mode = Column(String(20), nullable=False)  # traditional, goal_oriented
    protocol = Column(String(10), nullable=False)  # TCP, UDP
    payload_size_bytes = Column(Integer, nullable=False)
    packet_count = Column(Integer, default=1)
    latency_ms = Column(Float, default=0.0)
    status = Column(String(20), default="delivered")  # delivered, dropped, corrupted
    integrity_verified = Column(Boolean, default=True)
    encryption_type = Column(String(20), default="TLS")  # TLS, AES-GCM, NONE


class CommunicationSession(Base):
    __tablename__ = "communication_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(100), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    mode = Column(String(20), nullable=False)  # traditional, goal_oriented
    protocol = Column(String(10), nullable=False)  # TCP, UDP
    target_goal = Column(String(50), nullable=False)
    total_frames = Column(Integer, default=0)
    total_bytes_sent = Column(Integer, default=0)
    total_packets = Column(Integer, default=0)
    avg_latency_ms = Column(Float, default=0.0)
    packet_loss_rate = Column(Float, default=0.0)


class ExperimentRun(Base):
    __tablename__ = "experiment_runs"

    id = Column(Integer, primary_key=True, index=True)
    experiment_id = Column(String(64), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    video_source = Column(String(255), nullable=False)
    goal_type = Column(String(50), nullable=False)
    protocol = Column(String(10), nullable=False)
    duration_sec = Column(Float, default=0.0)
    traditional_bytes = Column(Integer, default=0)
    goal_oriented_bytes = Column(Integer, default=0)
    data_reduction_pct = Column(Float, default=0.0)
    traditional_latency_ms = Column(Float, default=0.0)
    goal_latency_ms = Column(Float, default=0.0)
    throughput_kbps = Column(Float, default=0.0)
    packet_loss_pct = Column(Float, default=0.0)
    cpu_util_pct = Column(Float, default=0.0)
    mem_util_pct = Column(Float, default=0.0)
    security_overhead_pct = Column(Float, default=0.0)
    simulated_delay_ms = Column(Float, default=0.0)
    simulated_loss_pct = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text, nullable=True)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(50), nullable=False)
    resource = Column(String(50), nullable=False)
    details = Column(Text, nullable=True)
    ip_address = Column(String(45), default="127.0.0.1")
    status = Column(String(20), default="SUCCESS")  # SUCCESS, FAILURE, WARNING

    user = relationship("User", back_populates="audit_logs")


class SystemConfig(Base):
    __tablename__ = "system_config"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(50), unique=True, nullable=False)
    value = Column(Text, nullable=False)
    description = Column(String(255), nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ─── EDGEINTEL Extension: Industrial, History & Robotics Tables ───────────────

class ObjectInstance(Base):
    """Tracks a unique physical object identity across time."""
    __tablename__ = "object_instances"

    id = Column(Integer, primary_key=True, index=True)
    instance_id = Column(String(20), unique=True, index=True, nullable=False)
    object_class = Column(String(50), nullable=False, index=True)
    product_id = Column(String(100), nullable=True)
    serial_number = Column(String(100), nullable=True)
    camera_id = Column(String(50), nullable=False, index=True)
    first_seen = Column(DateTime, default=datetime.utcnow, index=True)
    last_seen = Column(DateTime, default=datetime.utcnow, index=True)
    observation_count = Column(Integer, default=0)
    identity_confidence = Column(String(20), default="uncertain")  # certain, probable, uncertain
    current_condition = Column(String(20), default="nominal")  # nominal, defective, marginal, unknown
    known_defects = Column(JSON, nullable=True)  # list of defect type strings
    last_known_angle = Column(Float, nullable=True)
    application_profile = Column(String(50), nullable=True)
    metadata_json = Column(JSON, nullable=True)


class ObjectObservation(Base):
    """Single detection snapshot for a tracked object instance."""
    __tablename__ = "object_observations"

    id = Column(Integer, primary_key=True, index=True)
    instance_id = Column(String(20), ForeignKey("object_instances.instance_id"), index=True, nullable=False)
    observation_num = Column(Integer, nullable=False)
    camera_id = Column(String(50), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    confidence = Column(Float, nullable=False)
    bbox_x = Column(Float, nullable=False)
    bbox_y = Column(Float, nullable=False)
    bbox_w = Column(Float, nullable=False)
    bbox_h = Column(Float, nullable=False)
    pose_json = Column(JSON, nullable=True)   # 2D + 3D pose
    defects_json = Column(JSON, nullable=True)
    decision = Column(String(20), nullable=True)
    application_profile = Column(String(50), nullable=True)


class InspectionResult(Base):
    """Quality inspection verdict for an object observation."""
    __tablename__ = "inspection_results"

    id = Column(Integer, primary_key=True, index=True)
    inspection_id = Column(String(20), unique=True, index=True, nullable=False)
    instance_id = Column(String(20), index=True, nullable=False)
    camera_id = Column(String(50), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    verdict = Column(String(30), nullable=False)  # PASS, FAIL, REVIEW_REQUIRED, UNCERTAIN
    quality_score = Column(Float, nullable=False)
    reason = Column(Text, nullable=True)
    requires_human_review = Column(Boolean, default=False)
    action = Column(String(30), nullable=False)  # ACCEPT, REJECT, HOLD_FOR_REVIEW
    rule_applied = Column(String(50), nullable=True)
    human_verified = Column(Boolean, default=False)
    human_verdict = Column(String(30), nullable=True)
    human_notes = Column(Text, nullable=True)


class DefectRecord(Base):
    """Individual defect classification result."""
    __tablename__ = "defect_records"

    id = Column(Integer, primary_key=True, index=True)
    instance_id = Column(String(20), index=True, nullable=False)
    inspection_id = Column(String(20), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    defect_type = Column(String(50), nullable=False, index=True)  # crack, scratch, etc.
    severity = Column(String(20), nullable=False)  # minor, moderate, severe
    confidence = Column(Float, nullable=False)
    evidence = Column(Text, nullable=True)
    location_x = Column(Float, nullable=True)
    location_y = Column(Float, nullable=True)
    is_repeat = Column(Boolean, default=False)


class PoseEstimate(Base):
    """2D or 3D pose estimate for a tracked object."""
    __tablename__ = "pose_estimates"

    id = Column(Integer, primary_key=True, index=True)
    instance_id = Column(String(20), index=True, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    center_x = Column(Float, nullable=False)
    center_y = Column(Float, nullable=False)
    angle_deg = Column(Float, nullable=True)
    orientation = Column(String(30), nullable=True)
    tilt = Column(String(20), nullable=True)
    angle_confidence = Column(Float, nullable=True)
    # 3D (only if calibrated depth available)
    x_3d_m = Column(Float, nullable=True)
    y_3d_m = Column(Float, nullable=True)
    z_3d_m = Column(Float, nullable=True)
    has_3d = Column(Boolean, default=False)


class RobotTask(Base):
    """Structured robot task instruction record."""
    __tablename__ = "robot_tasks"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(String(20), unique=True, index=True, nullable=False)
    action = Column(String(30), nullable=False)  # PICK, PLACE, REJECT, etc.
    object_id = Column(String(20), nullable=False)
    object_class = Column(String(50), nullable=False)
    position_x = Column(Float, nullable=False)
    position_y = Column(Float, nullable=False)
    angle_deg = Column(Float, nullable=True)
    confidence = Column(Float, nullable=False)
    grasp_x = Column(Float, nullable=True)
    grasp_y = Column(Float, nullable=True)
    source_camera = Column(String(50), nullable=False)
    reason = Column(Text, nullable=True)
    pose_3d_json = Column(JSON, nullable=True)
    status = Column(String(30), default="PENDING", index=True)
    validation_passed = Column(Boolean, default=True)
    validation_message = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow)


class RobotExecutionEvent(Base):
    """Execution outcome for a robot task."""
    __tablename__ = "robot_execution_events"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(String(20), ForeignKey("robot_tasks.task_id"), index=True, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    outcome = Column(String(30), nullable=False)  # SUCCESS, GRIPPER_MISS, TIMEOUT, etc.
    execution_time_ms = Column(Float, nullable=True)
    simulated = Column(Boolean, default=True)
    error_message = Column(Text, nullable=True)


class ApplicationProfileRecord(Base):
    """Stored application profile configuration."""
    __tablename__ = "application_profiles"

    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    icon = Column(String(10), default="⚙️")
    is_builtin = Column(Boolean, default=False)
    config_json = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(String(50), nullable=True)
