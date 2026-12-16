import os
import csv
import io
import time
import psutil
from datetime import datetime
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from backend.app.config import settings
from backend.app.models.schema import ExperimentRun, TransmittedMessage, DetectionEvent
from backend.app.services.comm_engine import comm_engine
from backend.app.services.video_engine import video_engine

class AnalyticsEngine:
    """
    Analytics & Experiment Engine.
    Executes fair, repeatable, empirical benchmark experiments comparing Traditional Full-Frame
    versus Goal-Oriented Communication under identical video, frame count, and network constraints.
    Computes exact real metrics and exports reports.
    """
    def __init__(self):
        self.metrics_history: List[Dict[str, Any]] = []

    def get_system_hardware_metrics(self) -> Dict[str, float]:
        cpu_pct = psutil.cpu_percent(interval=None)
        mem = psutil.virtual_memory()
        return {
            "cpu_util_pct": round(cpu_pct, 1),
            "mem_util_pct": round(mem.percent, 1),
            "mem_used_mb": round(mem.used / (1024 * 1024), 1),
            "mem_total_mb": round(mem.total / (1024 * 1024), 1)
        }

    def run_comparative_experiment(
        self,
        db: Session,
        name: str,
        video_source: str = "sample",
        goal_type: str = "restricted_zone",
        protocol: str = "TCP",
        frames_to_test: int = 60,
        simulated_delay_ms: float = 0.0,
        simulated_loss_pct: float = 0.0,
        notes: str = ""
    ) -> ExperimentRun:
        """
        Executes a controlled benchmark:
        Run 1: Runs Traditional Mode on `frames_to_test`
        Run 2: Runs Goal-Oriented Mode on the exact same `frames_to_test`
        Calculates empirical difference, data reduction %, and latency difference.
        """
        # Ensure video is opened
        video_engine.open_source(video_source)
        
        # --- PASS 1: Traditional Mode ---
        comm_engine.start_transmission(
            mode="traditional",
            protocol=protocol,
            target_goal=goal_type,
            simulated_delay_ms=simulated_delay_ms,
            simulated_loss_pct=simulated_loss_pct
        )
        
        t0 = time.perf_counter()
        trad_bytes = 0
        trad_latency_sum = 0.0
        trad_lat_count = 0
        trad_packets_lost = 0

        for _ in range(frames_to_test):
            step = comm_engine.process_and_transmit_single_step()
            if step.get("status") == "NO_FRAME":
                break
            trad_bytes += step.get("actual_wire_bytes_sent", 0)
            lat = step.get("current_latency_ms", 0.0)
            if lat > 0:
                trad_latency_sum += lat
                trad_lat_count += 1
            if not step.get("transmission_success", True):
                trad_packets_lost += 1

        trad_duration = time.perf_counter() - t0
        comm_engine.stop_transmission()

        # Reset video to frame 0 for exact identical playback
        video_engine.open_source(video_source)

        # --- PASS 2: Goal-Oriented Mode ---
        comm_engine.start_transmission(
            mode="goal_oriented",
            protocol=protocol,
            target_goal=goal_type,
            simulated_delay_ms=simulated_delay_ms,
            simulated_loss_pct=simulated_loss_pct
        )

        t1 = time.perf_counter()
        goal_bytes = 0
        goal_latency_sum = 0.0
        goal_lat_count = 0
        goal_packets_lost = 0

        for _ in range(frames_to_test):
            step = comm_engine.process_and_transmit_single_step()
            if step.get("status") == "NO_FRAME":
                break
            goal_bytes += step.get("actual_wire_bytes_sent", 0)
            lat = step.get("current_latency_ms", 0.0)
            if lat > 0:
                goal_latency_sum += lat
                goal_lat_count += 1
            if not step.get("transmission_success", True):
                goal_packets_lost += 1

        goal_duration = time.perf_counter() - t1
        comm_engine.stop_transmission()

        # Compute accurate comparative metrics
        trad_total = max(1, trad_bytes)
        reduction_pct = max(0.0, min(100.0, ((trad_total - goal_bytes) / trad_total) * 100.0))
        
        avg_trad_latency = trad_latency_sum / max(1, trad_lat_count)
        avg_goal_latency = goal_latency_sum / max(1, goal_lat_count)
        
        # Throughput = bits / sec
        total_time = max(0.001, trad_duration + goal_duration)
        throughput_kbps = ((trad_bytes + goal_bytes) * 8.0 / 1024.0) / total_time
        
        loss_pct = (goal_packets_lost / max(1, frames_to_test)) * 100.0
        hw = self.get_system_hardware_metrics()

        exp_id = f"EXP-{int(time.time())}-{protocol}"
        exp = ExperimentRun(
            experiment_id=exp_id,
            name=name,
            video_source=video_source,
            goal_type=goal_type,
            protocol=protocol,
            duration_sec=round(total_time, 2),
            traditional_bytes=trad_bytes,
            goal_oriented_bytes=goal_bytes,
            data_reduction_pct=round(reduction_pct, 2),
            traditional_latency_ms=round(avg_trad_latency, 2),
            goal_latency_ms=round(avg_goal_latency, 2),
            throughput_kbps=round(throughput_kbps, 2),
            packet_loss_pct=round(loss_pct, 2),
            cpu_util_pct=hw["cpu_util_pct"],
            mem_util_pct=hw["mem_util_pct"],
            security_overhead_pct=round(comm_engine.stats["security_encryption_time_ms"] / max(0.001, total_time * 10), 2),
            simulated_delay_ms=simulated_delay_ms,
            simulated_loss_pct=simulated_loss_pct,
            created_at=datetime.utcnow(),
            notes=notes or f"Comparative evaluation across {frames_to_test} frames"
        )
        db.add(exp)
        db.commit()
        db.refresh(exp)
        return exp

    def export_csv_report(self, experiments: List[ExperimentRun]) -> str:
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            "Experiment ID", "Name", "Video Source", "Goal Type", "Protocol",
            "Duration (s)", "Traditional Bytes", "Goal Bytes", "Data Reduction (%)",
            "Traditional Latency (ms)", "Goal Latency (ms)", "Throughput (kbps)",
            "Packet Loss (%)", "CPU (%)", "Memory (%)", "Timestamp"
        ])
        for exp in experiments:
            writer.writerow([
                exp.experiment_id,
                exp.name,
                exp.video_source,
                exp.goal_type,
                exp.protocol,
                exp.duration_sec,
                exp.traditional_bytes,
                exp.goal_oriented_bytes,
                exp.data_reduction_pct,
                exp.traditional_latency_ms,
                exp.goal_latency_ms,
                exp.throughput_kbps,
                exp.packet_loss_pct,
                exp.cpu_util_pct,
                exp.mem_util_pct,
                exp.created_at.isoformat()
            ])
        return output.getvalue()

# Global Singleton
analytics_engine = AnalyticsEngine()
