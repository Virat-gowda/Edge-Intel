"""
Industrial AI Perception Engine — EDGEINTEL Extension
Provides:
- 2D pose estimation (angle, orientation, center point)
- Defect detection and classification
- Object condition assessment
- Inspection result generation
Works as a post-processing layer on top of the existing AI detection engine.
No existing modules are modified.
"""
import math
import time
import uuid
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import numpy as np
import cv2


# ─── Defect Classifier ───────────────────────────────────────────────────────

class DefectClassifier:
    """
    Classifies defects from contour analysis on detected object ROI.
    For production use, replace with a trained model (CNN/ViT).
    Currently uses image-processing heuristics.
    """

    DEFECT_TYPES = [
        "scratch", "crack", "broken_component", "missing_component",
        "incorrect_assembly", "deformation", "upside_down", "incorrect_orientation",
        "damaged_packaging", "contamination", "discoloration", "foreign_object",
    ]

    def __init__(self):
        self.sensitivity: float = 0.6  # Detection sensitivity threshold
        self.min_defect_area: int = 50  # Minimum pixel area to consider a defect

    def analyze_roi(
        self, frame: np.ndarray, bbox: Dict[str, float]
    ) -> Tuple[List[Dict[str, Any]], float, str]:
        """
        Analyze an object's bounding box region for defects.
        Returns: (defects, quality_score, condition)
        quality_score: 0.0 = severe defect, 1.0 = perfect
        """
        h, w = frame.shape[:2]
        x = max(0, int(bbox.get("x", 0)))
        y = max(0, int(bbox.get("y", 0)))
        bw = min(int(bbox.get("width", 50)), w - x)
        bh = min(int(bbox.get("height", 50)), h - y)

        if bw < 10 or bh < 10:
            return [], 1.0, "nominal"

        roi = frame[y:y+bh, x:x+bw]
        if roi.size == 0:
            return [], 1.0, "nominal"

        defects = []
        quality_penalties = 0.0

        # 1. Edge irregularity — detects cracks and scratches
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        edge_density = np.sum(edges > 0) / max(bw * bh, 1)
        if edge_density > 0.25:
            defects.append({
                "type": "crack",
                "severity": "moderate" if edge_density < 0.4 else "severe",
                "confidence": min(0.95, edge_density * 2.5),
                "evidence": f"Edge density: {edge_density:.3f}",
                "location": {"x": x + bw // 4, "y": y + bh // 4},
            })
            quality_penalties += 0.3

        # 2. Texture variance — detects scratches (high local variance)
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        lap_var = laplacian.var()
        if lap_var > 2000:
            defects.append({
                "type": "scratch",
                "severity": "minor" if lap_var < 5000 else "moderate",
                "confidence": min(0.90, 0.5 + lap_var / 20000.0),
                "evidence": f"Surface texture variance: {lap_var:.1f}",
                "location": {"x": x, "y": y},
            })
            quality_penalties += 0.2

        # 3. Color anomaly — detects discoloration and contamination
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        hue_std = float(np.std(hsv[:, :, 0]))
        sat_mean = float(np.mean(hsv[:, :, 1]))
        if hue_std > 60 and sat_mean > 80:
            defects.append({
                "type": "discoloration",
                "severity": "minor",
                "confidence": min(0.85, 0.4 + hue_std / 150.0),
                "evidence": f"Hue variance: {hue_std:.1f}, Saturation: {sat_mean:.1f}",
                "location": {"x": x + bw // 2, "y": y + bh // 2},
            })
            quality_penalties += 0.15

        # 4. Missing component — detect large dark holes (voids)
        _, thresh = cv2.threshold(gray, 40, 255, cv2.THRESH_BINARY)
        dark_ratio = np.sum(thresh == 0) / max(bw * bh, 1)
        if dark_ratio > 0.30:
            defects.append({
                "type": "missing_component",
                "severity": "severe",
                "confidence": min(0.88, 0.5 + dark_ratio),
                "evidence": f"Dark void ratio: {dark_ratio:.3f}",
                "location": {"x": x, "y": y + bh // 2},
            })
            quality_penalties += 0.4

        quality_score = max(0.0, 1.0 - quality_penalties)
        condition = "nominal" if not defects else ("defective" if quality_score < 0.5 else "marginal")

        return defects, round(quality_score, 3), condition

    def set_sensitivity(self, sensitivity: float) -> None:
        self.sensitivity = max(0.1, min(1.0, sensitivity))


# ─── Pose Estimator ──────────────────────────────────────────────────────────

class PoseEstimator:
    """
    2D pose estimation from bounding boxes and contour analysis.
    Provides: center, angle, orientation label, tilt, rotation confidence.

    NOTE: 3D coordinates are only provided when calibrated camera
    intrinsics + depth data are available. Without calibration, only
    2D image-plane coordinates are reported.
    """

    ORIENTATION_LABELS = ["facing_camera", "left", "right", "upside_down", "tilted"]

    def estimate_2d_pose(
        self, frame: np.ndarray, bbox: Dict[str, float]
    ) -> Dict[str, Any]:
        """
        Estimates 2D center, angle, and orientation from bounding box and
        contour moments within the ROI.
        """
        h, w = frame.shape[:2]
        x = max(0, int(bbox.get("x", 0)))
        y = max(0, int(bbox.get("y", 0)))
        bw = min(int(bbox.get("width", 50)), w - x)
        bh = min(int(bbox.get("height", 50)), h - y)

        center_x = x + bw / 2.0
        center_y = y + bh / 2.0

        # Default pose
        angle_deg = 0.0
        orientation = "unknown"
        tilt = "none"
        angle_confidence = 0.5

        if bw >= 10 and bh >= 10:
            roi = frame[y:y+bh, x:x+bw]
            if roi.size > 0:
                gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
                _, thresh = cv2.threshold(gray, 60, 255, cv2.THRESH_BINARY)
                contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

                if contours:
                    largest = max(contours, key=cv2.contourArea)
                    if cv2.contourArea(largest) > 20:
                        # MinAreaRect gives angle of minimum enclosing rectangle
                        rect = cv2.minAreaRect(largest)
                        angle_deg = float(rect[2])
                        # Normalize to [-90, 90] range
                        if angle_deg < -45:
                            angle_deg += 90
                        angle_confidence = min(0.95, cv2.contourArea(largest) / (bw * bh))

                # Determine orientation from aspect ratio and angle
                aspect = bw / max(bh, 1)
                if abs(angle_deg) < 15:
                    orientation = "upright"
                    tilt = "none"
                elif abs(angle_deg) > 75:
                    orientation = "upside_down"
                    tilt = "severe"
                elif 15 <= abs(angle_deg) <= 45:
                    orientation = "tilted_left" if angle_deg > 0 else "tilted_right"
                    tilt = "moderate"
                else:
                    orientation = "heavily_tilted"
                    tilt = "severe"

                if aspect > 2.0:
                    orientation = "horizontal"
                elif aspect < 0.5:
                    orientation = "vertical"

        pose_2d = {
            "center_x": round(center_x, 1),
            "center_y": round(center_y, 1),
            "angle_deg": round(angle_deg, 1),
            "orientation": orientation,
            "tilt": tilt,
            "angle_confidence": round(angle_confidence, 3),
            "bbox_aspect_ratio": round(bw / max(bh, 1), 3),
        }

        return pose_2d

    def estimate_3d_pose(
        self,
        pose_2d: Dict[str, Any],
        depth_m: Optional[float],
        camera_intrinsics: Optional[Dict] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Projects 2D image coordinates to 3D camera coordinates.
        Only performed when depth and intrinsics are provided.
        Returns None if calibration unavailable.
        """
        if depth_m is None or camera_intrinsics is None:
            return None

        fx = camera_intrinsics.get("fx", 0)
        fy = camera_intrinsics.get("fy", 0)
        cx = camera_intrinsics.get("cx", 0)
        cy = camera_intrinsics.get("cy", 0)

        if fx == 0 or fy == 0:
            return None  # No valid intrinsics — refuse to invent 3D coordinates

        u = pose_2d["center_x"]
        v = pose_2d["center_y"]
        X = (u - cx) * depth_m / fx
        Y = (v - cy) * depth_m / fy
        Z = depth_m

        return {
            "X_m": round(X, 4),
            "Y_m": round(Y, 4),
            "Z_m": round(Z, 4),
            "source": "calibrated_depth",
        }


# ─── Inspection Rule Engine ──────────────────────────────────────────────────

class InspectionRuleEngine:
    """
    Applies configurable product-specific inspection rules.
    Rules can require: specific orientation, absence of defect types,
    acceptable angle range, etc.
    """

    def __init__(self):
        self.rules: Dict[str, Dict[str, Any]] = {
            "default": {
                "allowed_orientations": ["upright", "horizontal", "vertical"],
                "forbidden_defects": ["crack", "missing_component", "broken_component"],
                "max_angle_deviation_deg": 15.0,
                "require_human_review_on": ["uncertain", "marginal"],
                "auto_pass_quality_above": 0.85,
                "auto_reject_quality_below": 0.4,
            },
        }
        self.active_rule: str = "default"

    def set_rule(self, rule_name: str, rule_config: Dict[str, Any]) -> None:
        self.rules[rule_name] = rule_config

    def evaluate(
        self,
        pose: Dict[str, Any],
        defects: List[Dict[str, Any]],
        quality_score: float,
        condition: str,
    ) -> Dict[str, Any]:
        """
        Apply active rules to generate an inspection verdict.
        Returns: {verdict, reason, requires_human_review, action}
        Verdict: PASS | FAIL | REVIEW_REQUIRED | UNCERTAIN
        """
        rule = self.rules.get(self.active_rule, self.rules["default"])
        reasons = []
        verdict = "PASS"
        action = "ACCEPT"

        # Auto-pass
        if quality_score >= rule.get("auto_pass_quality_above", 0.85):
            if condition == "nominal":
                return {
                    "verdict": "PASS",
                    "quality_score": quality_score,
                    "reason": "Quality score above auto-pass threshold",
                    "requires_human_review": False,
                    "action": "ACCEPT",
                }

        # Auto-reject
        if quality_score < rule.get("auto_reject_quality_below", 0.4):
            return {
                "verdict": "FAIL",
                "quality_score": quality_score,
                "reason": "Quality score below auto-reject threshold",
                "requires_human_review": False,
                "action": "REJECT",
            }

        # Check forbidden defects
        for defect in defects:
            if defect.get("type") in rule.get("forbidden_defects", []):
                verdict = "FAIL"
                action = "REJECT"
                reasons.append(f"Forbidden defect detected: {defect['type']}")

        # Check orientation
        orientation = pose.get("orientation", "unknown")
        allowed = rule.get("allowed_orientations", [])
        if allowed and orientation not in allowed:
            verdict = "FAIL"
            action = "REJECT"
            reasons.append(f"Invalid orientation: {orientation}")

        # Check angle deviation
        angle = abs(pose.get("angle_deg", 0.0))
        max_angle = rule.get("max_angle_deviation_deg", 45.0)
        if angle > max_angle:
            if verdict == "PASS":
                verdict = "REVIEW_REQUIRED"
                action = "HOLD_FOR_REVIEW"
            reasons.append(f"Excessive angle deviation: {angle:.1f}° > {max_angle}°")

        # Require human review for marginal/uncertain
        require_review = condition in rule.get("require_human_review_on", [])
        if require_review and verdict == "PASS":
            verdict = "REVIEW_REQUIRED"
            action = "HOLD_FOR_REVIEW"
            reasons.append(f"Condition '{condition}' requires human review")

        return {
            "verdict": verdict,
            "quality_score": quality_score,
            "reason": "; ".join(reasons) if reasons else "Inspection passed all rules",
            "requires_human_review": require_review or verdict == "REVIEW_REQUIRED",
            "action": action,
        }


# ─── Industrial Intelligence Engine ──────────────────────────────────────────

class IndustrialIntelligenceEngine:
    """
    Main industrial perception engine. Combines:
    - 2D/3D pose estimation
    - Defect detection
    - Inspection rule evaluation
    - Structured inspection result generation
    """

    def __init__(self):
        self.pose_estimator = PoseEstimator()
        self.defect_classifier = DefectClassifier()
        self.inspection_rules = InspectionRuleEngine()
        self.enabled: bool = True
        self.enable_pose: bool = True
        self.enable_defect: bool = True
        self._inspection_counter: int = 0

    def process_detection(
        self,
        detection: Dict[str, Any],
        frame: np.ndarray,
        camera_intrinsics: Optional[Dict] = None,
        depth_m: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Enrich a single detection with pose, defect and inspection data.
        """
        enriched = dict(detection)
        bbox = detection.get("position", {})
        pose_2d = None
        defects = []
        quality_score = 1.0
        condition = "nominal"
        inspection_result = None

        # Pose estimation
        if self.enable_pose:
            try:
                pose_2d = self.pose_estimator.estimate_2d_pose(frame, bbox)
                pose_3d = self.pose_estimator.estimate_3d_pose(pose_2d, depth_m, camera_intrinsics)
                enriched["pose"] = {
                    "2d": pose_2d,
                    "3d": pose_3d,  # None if no calibration
                }
            except Exception:
                enriched["pose"] = None

        # Defect detection
        if self.enable_defect:
            try:
                defects, quality_score, condition = self.defect_classifier.analyze_roi(frame, bbox)
                enriched["defects"] = defects
                enriched["quality_score"] = quality_score
                enriched["condition"] = condition
            except Exception:
                enriched["defects"] = []
                enriched["quality_score"] = 1.0
                enriched["condition"] = "unknown"

        # Inspection verdict
        if pose_2d is not None or defects:
            self._inspection_counter += 1
            inspection_result = self.inspection_rules.evaluate(
                pose=pose_2d or {},
                defects=defects,
                quality_score=quality_score,
                condition=condition,
            )
            inspection_result["inspection_id"] = f"INS-{self._inspection_counter:06d}"
            inspection_result["timestamp"] = datetime.utcnow().isoformat()
            enriched["inspection_result"] = inspection_result

        return enriched

    def process_frame(
        self,
        detections: List[Dict[str, Any]],
        frame: np.ndarray,
        camera_intrinsics: Optional[Dict] = None,
        depth_m: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        """Process all detections in a frame."""
        if not self.enabled:
            return detections
        return [
            self.process_detection(det, frame, camera_intrinsics, depth_m)
            for det in detections
        ]

    def get_stats(self) -> Dict[str, Any]:
        return {
            "enabled": self.enabled,
            "pose_enabled": self.enable_pose,
            "defect_enabled": self.enable_defect,
            "total_inspections": self._inspection_counter,
            "active_rule": self.inspection_rules.active_rule,
        }


# Global singleton
industrial_engine = IndustrialIntelligenceEngine()
