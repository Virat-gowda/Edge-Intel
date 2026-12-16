"""
Application Profiles Service — EDGEINTEL Extension
Manages 7 application profiles that configure AI, goals, and communication
for different industrial and edge deployments.
No existing functionality is modified.
"""
from typing import Dict, Any, Optional, List
from datetime import datetime


class ApplicationProfile:
    def __init__(
        self,
        profile_id: str,
        name: str,
        description: str,
        icon: str,
        ai_goals: List[str],
        default_goal: str,
        transmission_mode: str,
        protocol: str,
        confidence_threshold: float,
        enable_pose: bool,
        enable_defect: bool,
        enable_tracking: bool,
        enable_robotics: bool,
        target_classes: List[str],
        roi: Optional[List[int]],
        comm_strategy: str,
        dashboard_widgets: List[str],
    ):
        self.profile_id = profile_id
        self.name = name
        self.description = description
        self.icon = icon
        self.ai_goals = ai_goals
        self.default_goal = default_goal
        self.transmission_mode = transmission_mode
        self.protocol = protocol
        self.confidence_threshold = confidence_threshold
        self.enable_pose = enable_pose
        self.enable_defect = enable_defect
        self.enable_tracking = enable_tracking
        self.enable_robotics = enable_robotics
        self.target_classes = target_classes
        self.roi = roi
        self.comm_strategy = comm_strategy
        self.dashboard_widgets = dashboard_widgets

    def to_dict(self) -> Dict[str, Any]:
        return {
            "profile_id": self.profile_id,
            "name": self.name,
            "description": self.description,
            "icon": self.icon,
            "ai_goals": self.ai_goals,
            "default_goal": self.default_goal,
            "transmission_mode": self.transmission_mode,
            "protocol": self.protocol,
            "confidence_threshold": self.confidence_threshold,
            "enable_pose": self.enable_pose,
            "enable_defect": self.enable_defect,
            "enable_tracking": self.enable_tracking,
            "enable_robotics": self.enable_robotics,
            "target_classes": self.target_classes,
            "roi": self.roi,
            "comm_strategy": self.comm_strategy,
            "dashboard_widgets": self.dashboard_widgets,
        }


class ApplicationProfileManager:
    """
    Manages built-in and user-created application profiles.
    Profiles configure AI goals, communication, pose, defect detection,
    and robotics capabilities for a specific deployment scenario.
    """

    BUILT_IN_PROFILES: Dict[str, ApplicationProfile] = {
        "smart_traffic": ApplicationProfile(
            profile_id="smart_traffic",
            name="Smart Traffic Intelligence",
            description="Vehicle and pedestrian monitoring with goal-oriented bandwidth optimization for road-side edge cameras.",
            icon="🚦",
            ai_goals=["vehicle_detection", "people_counting", "restricted_zone", "traffic_monitoring"],
            default_goal="traffic_monitoring",
            transmission_mode="goal_oriented",
            protocol="TCP",
            confidence_threshold=0.50,
            enable_pose=False,
            enable_defect=False,
            enable_tracking=True,
            enable_robotics=False,
            target_classes=["car", "truck", "bus", "motorcycle", "person", "bicycle"],
            roi=None,
            comm_strategy="metadata_only",
            dashboard_widgets=["bandwidth_comparison", "detection_feed", "network_analytics"],
        ),
        "industrial_inspection": ApplicationProfile(
            profile_id="industrial_inspection",
            name="Industrial Product Inspection",
            description="AI-powered quality control, defect detection and orientation validation on production lines.",
            icon="🔬",
            ai_goals=["product_inspection", "defect_detection", "orientation_check", "assembly_verification"],
            default_goal="product_inspection",
            transmission_mode="goal_oriented",
            protocol="TCP",
            confidence_threshold=0.65,
            enable_pose=True,
            enable_defect=True,
            enable_tracking=True,
            enable_robotics=False,
            target_classes=["product", "component", "defect", "assembly"],
            roi=None,
            comm_strategy="metadata_with_evidence",
            dashboard_widgets=["inspection_queue", "defect_heatmap", "quality_metrics"],
        ),
        "robotic_pick_place": ApplicationProfile(
            profile_id="robotic_pick_place",
            name="Robotic Pick and Place",
            description="Provides structured position and orientation data to robotic systems for autonomous material handling.",
            icon="🤖",
            ai_goals=["object_positioning", "orientation_detection", "grasp_planning"],
            default_goal="object_positioning",
            transmission_mode="goal_oriented",
            protocol="TCP",
            confidence_threshold=0.70,
            enable_pose=True,
            enable_defect=False,
            enable_tracking=True,
            enable_robotics=True,
            target_classes=["product", "box", "component", "pallet"],
            roi=None,
            comm_strategy="structured_commands",
            dashboard_widgets=["robot_status", "task_queue", "pose_viewer"],
        ),
        "object_pose": ApplicationProfile(
            profile_id="object_pose",
            name="Object Position & Orientation Intelligence",
            description="Tracks precise 2D/3D position, rotation angle, tilt and orientation for multi-object scenes.",
            icon="📐",
            ai_goals=["object_positioning", "orientation_detection"],
            default_goal="object_positioning",
            transmission_mode="goal_oriented",
            protocol="UDP",
            confidence_threshold=0.55,
            enable_pose=True,
            enable_defect=False,
            enable_tracking=True,
            enable_robotics=False,
            target_classes=["any"],
            roi=None,
            comm_strategy="metadata_only",
            dashboard_widgets=["pose_viewer", "orientation_chart", "tracking_map"],
        ),
        "smart_warehouse": ApplicationProfile(
            profile_id="smart_warehouse",
            name="Smart Warehouse Intelligence",
            description="Inventory location tracking, movement events and smart zone monitoring for warehouse automation.",
            icon="🏭",
            ai_goals=["inventory_tracking", "restricted_zone", "movement_detection"],
            default_goal="inventory_tracking",
            transmission_mode="goal_oriented",
            protocol="TCP",
            confidence_threshold=0.55,
            enable_pose=True,
            enable_defect=False,
            enable_tracking=True,
            enable_robotics=False,
            target_classes=["pallet", "box", "person", "forklift"],
            roi=None,
            comm_strategy="event_driven",
            dashboard_widgets=["inventory_map", "zone_alerts", "movement_history"],
        ),
        "human_robot_collab": ApplicationProfile(
            profile_id="human_robot_collab",
            name="Human-Robot Collaboration",
            description="Safety and coordination monitoring for shared human-robot workspaces. Detects proximity and unsafe postures.",
            icon="🤝",
            ai_goals=["people_counting", "restricted_zone", "proximity_alert"],
            default_goal="restricted_zone",
            transmission_mode="goal_oriented",
            protocol="TCP",
            confidence_threshold=0.60,
            enable_pose=True,
            enable_defect=False,
            enable_tracking=True,
            enable_robotics=True,
            target_classes=["person", "robot_arm", "tool"],
            roi=None,
            comm_strategy="priority_alerts",
            dashboard_widgets=["safety_zones", "proximity_alerts", "collaboration_feed"],
        ),
        "custom_ai": ApplicationProfile(
            profile_id="custom_ai",
            name="Custom AI Application",
            description="Fully configurable profile. Set any goal, classes, ROI, pose, defect and robotics options.",
            icon="⚙️",
            ai_goals=["custom"],
            default_goal="custom",
            transmission_mode="goal_oriented",
            protocol="TCP",
            confidence_threshold=0.45,
            enable_pose=False,
            enable_defect=False,
            enable_tracking=False,
            enable_robotics=False,
            target_classes=["car", "person"],
            roi=None,
            comm_strategy="metadata_only",
            dashboard_widgets=["detection_feed", "bandwidth_comparison"],
        ),
    }

    def __init__(self):
        self.active_profile_id: str = "smart_traffic"
        # User-created custom profiles (in-memory; can be persisted to DB)
        self._user_profiles: Dict[str, Dict[str, Any]] = {}

    @property
    def active_profile(self) -> ApplicationProfile:
        if self.active_profile_id in self.BUILT_IN_PROFILES:
            return self.BUILT_IN_PROFILES[self.active_profile_id]
        # Fallback
        return self.BUILT_IN_PROFILES["smart_traffic"]

    def set_active_profile(self, profile_id: str) -> bool:
        if profile_id in self.BUILT_IN_PROFILES or profile_id in self._user_profiles:
            self.active_profile_id = profile_id
            return True
        return False

    def list_profiles(self) -> List[Dict[str, Any]]:
        result = [p.to_dict() for p in self.BUILT_IN_PROFILES.values()]
        for uid, up in self._user_profiles.items():
            result.append(up)
        return result

    def get_profile(self, profile_id: str) -> Optional[Dict[str, Any]]:
        if profile_id in self.BUILT_IN_PROFILES:
            return self.BUILT_IN_PROFILES[profile_id].to_dict()
        if profile_id in self._user_profiles:
            return self._user_profiles[profile_id]
        return None

    def create_user_profile(self, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        pid = profile_data.get("profile_id", f"custom_{int(datetime.utcnow().timestamp())}")
        profile_data["profile_id"] = pid
        profile_data["created_at"] = datetime.utcnow().isoformat()
        self._user_profiles[pid] = profile_data
        return profile_data

    def get_active_profile_dict(self) -> Dict[str, Any]:
        return self.active_profile.to_dict()


# Global singleton
profile_manager = ApplicationProfileManager()
