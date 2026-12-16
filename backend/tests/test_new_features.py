"""
Test script for new features added in Phase 11 & Datasets:
- application_profile field in communication schema
- DB persistence write-through
- Frontend API endpoint coverage
- Domain datasets API
"""
import pytest
import base64
import numpy as np
from fastapi.testclient import TestClient
from backend.app.main import app

def make_test_frame_b64() -> str:
    """Create a minimal 100x100 blank JPEG and return base64."""
    try:
        import cv2
        frame = np.zeros((100, 100, 3), dtype=np.uint8)
        frame[:] = (128, 100, 80)
        _, buf = cv2.imencode(".jpg", frame)
        return base64.b64encode(buf).decode("utf-8")
    except Exception:
        minimal_jpg = (
            b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00"
            b"\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t"
            b"\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a"
            b"\x1f\x1e\x1d\x1a\x1c\x1c $.' \",#\x1c\x1c(7),01444\x1f'9=82<.342\x1e"
            b"\xff\xc0\x00\x0b\x08\x00\x01\x00\x01\x01\x01\x11\x00\xff\xc4\x00"
            b"\x1f\x00\x00\x01\x05\x01\x01\x01\x01\x01\x01\x00\x00\x00\x00\x00"
            b"\x00\x00\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\xff\xda\x00"
            b"\x08\x01\x01\x00\x00?\x00\xfa\xff\xd9"
        )
        return base64.b64encode(minimal_jpg).decode("utf-8")

def test_phase11_and_datasets_features():
    with TestClient(app) as client:
        # 1. Communication schema with application_profile field
        r = client.post("/api/communication/start", json={
            "mode": "goal_oriented",
            "protocol": "TCP",
            "camera_id": "CAM-001",
            "target_goal": "product_inspection",
            "application_profile": "industrial_inspection"
        })
        assert r.status_code == 200, f"Comm start failed: {r.text}"
        r2 = client.post("/api/communication/stop")
        assert r2.status_code == 200

        # 2. Industrial analyze with valid frame (triggers object_history DB path)
        frame_b64 = make_test_frame_b64()
        r = client.post("/api/industrial/analyze", json={
            "frame_b64": frame_b64,
            "camera_id": "CAM-001",
            "detections": [
                {
                    "object": "bottle",
                    "confidence": 0.88,
                    "position": {"x": 10, "y": 10, "width": 60, "height": 80},
                    "timestamp": "2026-11-25T10:00:00",
                    "camera_id": "CAM-001"
                }
            ]
        })
        assert r.status_code == 200, f"Industrial analyze failed: {r.text}"
        d = r.json()
        results = d.get("results", [d])
        assert len(results) >= 1

        # 3. Object history tracking
        r = client.get("/api/history/stats")
        assert r.status_code == 200
        stats = r.json()
        assert stats.get("total_tracked", 0) >= 1

        r = client.get("/api/history/instances")
        assert r.status_code == 200
        data = r.json()
        instances = data.get("instances", data) if isinstance(data, dict) else data
        assert isinstance(instances, list)
        if instances:
            iid = instances[0].get("instance_id")
            r2 = client.get(f"/api/history/instances/{iid}")
            assert r2.status_code == 200

        # 4. Robotics task execution (invalid task handled gracefully)
        r = client.post("/api/robotics/execute", json={"task_id": "NONEXISTENT"})
        assert r.status_code in [200, 404, 400]

        # 5. Frontend API endpoint coverage
        new_endpoints = [
            "/api/profiles",
            "/api/profiles/active",
            "/api/industrial/status",
            "/api/industrial/config",
            "/api/industrial/defects",
            "/api/industrial/inspections",
            "/api/history/stats",
            "/api/history/instances",
            "/api/robotics/status",
            "/api/robotics/config",
            "/api/robotics/tasks",
            "/api/robotics/workspace",
            "/api/video/datasets",
        ]
        for ep in new_endpoints:
            r = client.get(ep)
            assert r.status_code == 200, f"Endpoint {ep} failed: {r.status_code}"

        # 6. Profile activation
        for pid in ["smart_traffic", "industrial_inspection"]:
            r = client.post("/api/profiles/activate", json={"profile_id": pid})
            assert r.status_code == 200
            assert r.json().get("success") is True

if __name__ == "__main__":
    test_phase11_and_datasets_features()
    print("ALL NEW FEATURE TESTS PASSED")
