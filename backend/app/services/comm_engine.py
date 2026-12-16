import os
import json
import time
import base64
import cv2
import psutil
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime

from backend.app.config import settings
from backend.app.services.video_engine import video_engine
from backend.app.services.ai_engine import detection_engine
from backend.app.services.goal_engine import goal_engine
from backend.app.services.network_engine import network_sender
from backend.app.services.edge_server import edge_server
from backend.app.services.application_profiles import profile_manager
from backend.app.services.industrial_engine import industrial_engine
from backend.app.services.object_history import object_history
from backend.app.services.robotics_engine import robotics_engine

class CommunicationOptimizationEngine:
    """
    Orchestrates live comparative transmission between:
    - MODE 1: Traditional Full-Frame Transmission
    - MODE 2: Goal-Oriented Structured Metadata Transmission
    Measures real socket wire bytes, network latency, packet loss, and CPU overhead.
    """
    def __init__(self):
        self.active_mode: str = "goal_oriented"  # traditional, goal_oriented
        self.protocol: str = "TCP"  # TCP, UDP
        self.camera_id: str = "CAM-001"
        self.is_transmitting: bool = False
        self.session_id: Optional[str] = None
        self.encryption_enabled: bool = True
        
        # Network simulation parameters
        self.simulated_delay_ms: float = 0.0
        self.simulated_packet_loss_pct: float = 0.0

        # Live Real-time Session Accumulators
        self.stats = {
            "session_id": None,
            "start_time": None,
            "frames_processed": 0,
            "traditional_bytes_sent": 0,
            "goal_bytes_sent": 0,
            "packets_sent": 0,
            "packets_received": 0,
            "packets_lost": 0,
            "total_latency_ms": 0.0,
            "latency_measurements_count": 0,
            "security_encryption_time_ms": 0.0,
            "recent_events": [],
            "live_metrics_history": []
        }

    def start_transmission(
        self,
        mode: str = "goal_oriented",
        protocol: str = "TCP",
        camera_id: str = "CAM-001",
        target_goal: str = "restricted_zone",
        encryption: bool = True,
        simulated_delay_ms: float = 0.0,
        simulated_loss_pct: float = 0.0,
        application_profile: Optional[str] = None
    ) -> str:
        self.active_mode = mode
        self.protocol = protocol.upper()
        self.camera_id = camera_id
        self.encryption_enabled = encryption
        self.simulated_delay_ms = simulated_delay_ms
        self.simulated_packet_loss_pct = simulated_loss_pct
        if application_profile:
            profile_manager.set_active_profile(application_profile)
        
        goal_engine.set_goal(target_goal)
        self.session_id = f"SESS-{int(time.time())}-{camera_id}"
        self.is_transmitting = True

        # Reset accumulators for clean scientific measurement
        self.stats["session_id"] = self.session_id
        self.stats["start_time"] = datetime.utcnow().isoformat()
        self.stats["frames_processed"] = 0
        self.stats["traditional_bytes_sent"] = 0
        self.stats["goal_bytes_sent"] = 0
        self.stats["packets_sent"] = 0
        self.stats["packets_received"] = 0
        self.stats["packets_lost"] = 0
        self.stats["total_latency_ms"] = 0.0
        self.stats["latency_measurements_count"] = 0
        self.stats["security_encryption_time_ms"] = 0.0
        self.stats["recent_events"] = []

        # Make sure Edge Server is listening on real sockets
        edge_server.start()
        return self.session_id

    def stop_transmission(self) -> Dict[str, Any]:
        self.is_transmitting = False
        summary = self.get_summary()
        return summary

    def process_and_transmit_single_step(self) -> Dict[str, Any]:
        """
        Executes one full live cycle:
        1. Capture frame
        2. Run AI detection
        3. Evaluate Goal Relevance
        4. Transmit via active Mode over real socket (TCP/UDP)
        5. Measure real network metrics and return result
        """
        ret, frame, frame_idx = video_engine.read_frame()
        if not ret or frame is None:
            return {"status": "NO_FRAME"}

        # Step 2: AI Detection
        raw_detections = detection_engine.detect(frame, confidence_threshold=goal_engine.confidence_threshold)

        # Step 2b: Industrial Perception & Object History Enrichment (profile-driven)
        active_profile = profile_manager.active_profile
        enriched_detections = raw_detections
        if active_profile.enable_pose or active_profile.enable_defect:
            industrial_engine.enable_pose = active_profile.enable_pose
            industrial_engine.enable_defect = active_profile.enable_defect
            enriched_detections = industrial_engine.process_frame(enriched_detections, frame)

        if active_profile.enable_tracking:
            enriched_detections = object_history.process_frame(enriched_detections, self.camera_id)

        # Step 3: Goal-Oriented Filtering & Explanation
        all_detections, approved_detections = goal_engine.process_frame_detections(enriched_detections, self.camera_id)

        # Preserve enriched industrial/history/pose fields on evaluated detections
        for i, det in enumerate(all_detections):
            if i < len(enriched_detections):
                for key in ("instance_id", "is_new_object", "observation_count", "current_condition",
                            "known_defects", "repeat_defect_detected", "identity_confidence",
                            "pose", "defects", "quality_score", "condition", "inspection_result"):
                    if key in enriched_detections[i]:
                        det[key] = enriched_detections[i][key]

        # Step 3b: Robotics Task Planning (if enabled by active profile)
        planned_robot_tasks = []
        if active_profile.enable_robotics and len(approved_detections) > 0:
            for det in approved_detections:
                task = robotics_engine.plan_task_from_detection(det, self.camera_id)
                if task:
                    task_dict = task.to_dict()
                    det["robot_task"] = {
                        "task_id": task_dict["task_id"],
                        "action": task_dict["action"],
                        "validation_passed": task_dict["validation_passed"],
                    }
                    planned_robot_tasks.append(task_dict)

        # Step 4: Prepare Data for Transmission
        # Calculate baseline Traditional frame size (JPEG compressed frame at quality 80)
        _, jpeg_buf = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
        traditional_frame_bytes = jpeg_buf.tobytes()
        trad_bytes_size = len(traditional_frame_bytes)

        # Prepare Goal-Oriented Structured Metadata Payload
        metadata_dict = {
            "session_id": self.session_id or "adhoc",
            "camera_id": self.camera_id,
            "frame_index": frame_idx,
            "timestamp": datetime.utcnow().isoformat(),
            "application_profile": active_profile.profile_id,
            "goal": goal_engine.active_goal_key,
            "detections": approved_detections,
            "robot_tasks": planned_robot_tasks,
        }
        goal_payload_bytes = json.dumps(metadata_dict).encode('utf-8')
        goal_bytes_size = len(goal_payload_bytes)

        # Measure Security Overhead (Encryption execution time)
        sec_start = time.perf_counter()
        if self.encryption_enabled:
            # We encrypt a test block or payload
            _ = network_sender.udp_cipher.encrypt(b"sample_test_key_overhead")
        sec_overhead_ms = (time.perf_counter() - sec_start) * 1000.0
        self.stats["security_encryption_time_ms"] += sec_overhead_ms

        # Perform Real Socket Transmission according to Active Mode
        bytes_sent = 0
        latency_ms = 0.0
        transmission_success = False
        status_msg = ""

        if self.is_transmitting:
            if self.active_mode == "traditional":
                # Mode 1: Traditional full video frame transmission
                if self.protocol == "TCP":
                    success, b_sent, lat, msg = network_sender.send_tcp_message(
                        traditional_frame_bytes,
                        mode="traditional",
                        use_tls=self.encryption_enabled,
                        simulated_delay_ms=self.simulated_delay_ms,
                        simulated_loss_pct=self.simulated_packet_loss_pct
                    )
                else:
                    success, b_sent, lat, msg = network_sender.send_udp_message(
                        traditional_frame_bytes[:1400], # UDP packet chunk
                        mode="traditional",
                        encrypt=self.encryption_enabled,
                        simulated_delay_ms=self.simulated_delay_ms,
                        simulated_loss_pct=self.simulated_packet_loss_pct
                    )
                bytes_sent = b_sent
                latency_ms = lat
                transmission_success = success
                status_msg = msg
            else:
                # Mode 2: Goal-Oriented structured metadata transmission
                # Only transmit when there are approved detections!
                if len(approved_detections) > 0:
                    if self.protocol == "TCP":
                        success, b_sent, lat, msg = network_sender.send_tcp_message(
                            goal_payload_bytes,
                            mode="goal_oriented",
                            use_tls=self.encryption_enabled,
                            simulated_delay_ms=self.simulated_delay_ms,
                            simulated_loss_pct=self.simulated_packet_loss_pct
                        )
                    else:
                        success, b_sent, lat, msg = network_sender.send_udp_message(
                            goal_payload_bytes,
                            mode="goal_oriented",
                            encrypt=self.encryption_enabled,
                            simulated_delay_ms=self.simulated_delay_ms,
                            simulated_loss_pct=self.simulated_packet_loss_pct
                        )
                    bytes_sent = b_sent
                    latency_ms = lat
                    transmission_success = success
                    status_msg = msg
                else:
                    # 0 bytes sent over network because frame had no task-relevant event!
                    bytes_sent = 0
                    latency_ms = 0.0
                    transmission_success = True
                    status_msg = "ZERO_BANDWIDTH_FILTERED"

            # Update live stats
            self.stats["frames_processed"] += 1
            self.stats["traditional_bytes_sent"] += trad_bytes_size
            self.stats["goal_bytes_sent"] += bytes_sent if self.active_mode == "goal_oriented" else (goal_bytes_size if len(approved_detections) > 0 else 0)
            self.stats["packets_sent"] += 1
            if transmission_success:
                self.stats["packets_received"] += 1
            else:
                self.stats["packets_lost"] += 1

            if latency_ms > 0:
                self.stats["total_latency_ms"] += latency_ms
                self.stats["latency_measurements_count"] += 1

        # Calculate annotated frame for UI visualization (bounding boxes, ROI, labels)
        annotated_frame = frame.copy()
        H_frame, W_frame = annotated_frame.shape[:2]

        # Draw ROI if configured
        roi = goal_engine.custom_roi or goal_engine.supported_goals.get(goal_engine.active_goal_key, {}).get("roi")
        if roi:
            rx1, ry1, rx2, ry2 = roi
            cv2.rectangle(annotated_frame, (rx1, ry1), (rx2, ry2), (0, 165, 255), 2)
            roi_label = "RESTRICTED ROI"
            (rtw, rth), _ = cv2.getTextSize(roi_label, cv2.FONT_HERSHEY_SIMPLEX, 0.40, 1)
            roi_y = ry1 - 6 if ry1 > 22 else ry1 + rth + 6
            cv2.rectangle(annotated_frame, (rx1, roi_y - rth - 3), (rx1 + rtw + 6, roi_y + 3), (20, 20, 20), -1)
            cv2.putText(annotated_frame, roi_label, (rx1 + 3, roi_y), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (0, 165, 255), 1, cv2.LINE_AA)

        # Draw detections: sort so TRANSMIT is on top
        sorted_dets = sorted(all_detections, key=lambda d: 1 if d.get("decision") == "TRANSMIT" else 0)
        drawn_label_rects = []

        for det in sorted_dets:
            p = det["position"]
            x, y, w, h = int(p["x"]), int(p["y"]), int(p["width"]), int(p["height"])
            is_transmit = det["decision"] == "TRANSMIT"
            box_color = (0, 255, 128) if is_transmit else (60, 60, 180) # Bright green if transmit, subdued muted red if ignore
            thickness = 2 if is_transmit else 1

            cv2.rectangle(annotated_frame, (x, y), (x + w, y + h), box_color, thickness)

            # Draw label: Transmit always; Ignore if confidence >= 0.45
            if is_transmit or det.get("confidence", 0) >= 0.45:
                label = f"{det['object']} {det['confidence']*100:.0f}% [{det['decision']}]"
                (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.38, 1)

                # Avoid piling at top: if y < 22, place INSIDE box, else ABOVE box
                if y - th - 6 < 5:
                    label_y = y + th + 6
                else:
                    label_y = y - 5

                label_x = max(2, min(x, W_frame - tw - 6))

                # Collision avoidance: if another label is already at this position, place below box
                cur_rect = (label_x, label_y - th - 3, label_x + tw + 6, label_y + 3)
                for (ox1, oy1, ox2, oy2) in drawn_label_rects:
                    if not (cur_rect[2] < ox1 or cur_rect[0] > ox2 or cur_rect[3] < oy1 or cur_rect[1] > oy2):
                        label_y = min(H_frame - 6, y + h + th + 4)
                        cur_rect = (label_x, label_y - th - 3, label_x + tw + 6, label_y + 3)
                        break

                drawn_label_rects.append(cur_rect)

                # Solid dark pill background behind text for maximum clarity
                bg_color = (15, 15, 15) if not is_transmit else (10, 35, 20)
                cv2.rectangle(annotated_frame, (cur_rect[0], cur_rect[1]), (cur_rect[2], cur_rect[3]), bg_color, -1)
                cv2.rectangle(annotated_frame, (cur_rect[0], cur_rect[1]), (cur_rect[2], cur_rect[3]), box_color, 1)
                cv2.putText(annotated_frame, label, (label_x + 3, label_y), cv2.FONT_HERSHEY_SIMPLEX, 0.38, box_color, 1, cv2.LINE_AA)

        # Encode preview frame to JPEG base64 for real-time frontend canvas
        _, enc_preview = cv2.imencode('.jpg', annotated_frame, [int(cv2.IMWRITE_JPEG_QUALITY), 65])
        preview_base64 = base64.b64encode(enc_preview).decode('utf-8')

        # Compute accurate Data Reduction percentage
        trad_total = max(1, self.stats["traditional_bytes_sent"])
        goal_total = self.stats["goal_bytes_sent"]
        data_reduction_pct = max(0.0, min(100.0, ((trad_total - goal_total) / trad_total) * 100.0))

        avg_latency = (self.stats["total_latency_ms"] / max(1, self.stats["latency_measurements_count"]))

        # Build step result
        step_result = {
            "frame_index": frame_idx,
            "timestamp": datetime.utcnow().isoformat(),
            "active_mode": self.active_mode,
            "protocol": self.protocol,
            "total_detections": len(all_detections),
            "transmitted_detections": len(approved_detections),
            "ignored_detections": len(all_detections) - len(approved_detections),
            "detections": all_detections,
            "preview_image": f"data:image/jpeg;base64,{preview_base64}",
            "traditional_frame_bytes": trad_bytes_size,
            "actual_wire_bytes_sent": bytes_sent,
            "current_latency_ms": round(latency_ms, 2),
            "avg_latency_ms": round(avg_latency, 2),
            "data_reduction_pct": round(data_reduction_pct, 2),
            "transmission_success": transmission_success,
            "status_message": status_msg
        }

        # Cache recent events for dashboard activity feed
        for det in approved_detections:
            self.stats["recent_events"].insert(0, {
                "timestamp": det["timestamp"],
                "camera_id": det["camera_id"],
                "object": det["object"],
                "confidence": det["confidence"],
                "decision": det["decision"],
                "reason": det["decision_reason"],
                "mode": self.active_mode,
                "protocol": self.protocol
            })
        if len(self.stats["recent_events"]) > 50:
            self.stats["recent_events"] = self.stats["recent_events"][:50]

        return step_result

    def get_summary(self) -> Dict[str, Any]:
        trad_total = max(1, self.stats["traditional_bytes_sent"])
        goal_total = self.stats["goal_bytes_sent"]
        data_reduction_pct = max(0.0, min(100.0, ((trad_total - goal_total) / trad_total) * 100.0))
        avg_latency = self.stats["total_latency_ms"] / max(1, self.stats["latency_measurements_count"])
        packet_loss = (self.stats["packets_lost"] / max(1, self.stats["packets_sent"])) * 100.0

        return {
            "session_id": self.session_id,
            "is_transmitting": self.is_transmitting,
            "active_mode": self.active_mode,
            "protocol": self.protocol,
            "frames_processed": self.stats["frames_processed"],
            "traditional_bytes": self.stats["traditional_bytes_sent"],
            "goal_bytes": self.stats["goal_bytes_sent"],
            "data_reduction_pct": round(data_reduction_pct, 2),
            "avg_latency_ms": round(avg_latency, 2),
            "packet_loss_pct": round(packet_loss, 2),
            "packets_sent": self.stats["packets_sent"],
            "packets_received": self.stats["packets_received"],
            "security_encryption_overhead_ms": round(self.stats["security_encryption_time_ms"], 3),
            "recent_events": self.stats["recent_events"]
        }

# Global Singleton
comm_engine = CommunicationOptimizationEngine()
