import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

def test_full_system_e2e_flow():
    with TestClient(app) as client:
        print("\n--> Step 1: Login")
        login_res = client.post("/api/auth/login", json={
            "username": "admin",
            "password": "Admin123!"
        })
        assert login_res.status_code == 200, f"Login failed: {login_res.text}"
        token = login_res.json()["access_token"]
        assert token is not None

        print("--> Step 2: Overview")
        overview_res = client.get("/api/dashboard/overview")
        assert overview_res.status_code == 200

        print("--> Step 3: Video Status")
        video_res = client.get("/api/video/status")
        assert video_res.status_code == 200

        print("--> Step 4: Configure Goal")
        goal_res = client.post("/api/detection/goal", json={
            "goal_type": "restricted_zone",
            "confidence_threshold": 0.45,
            "custom_roi": [350, 150, 580, 380]
        })
        assert goal_res.status_code == 200

        print("--> Step 5: Start Communication")
        start_res = client.post("/api/communication/start", json={
            "mode": "goal_oriented",
            "protocol": "TCP",
            "camera_id": "CAM-001",
            "target_goal": "restricted_zone",
            "encryption": False
        })
        assert start_res.status_code == 200

        print("--> Step 6: Step Transmission")
        step_res = client.post("/api/communication/step")
        assert step_res.status_code == 200

        print("--> Step 7: Stop Communication")
        stop_res = client.post("/api/communication/stop")
        assert stop_res.status_code == 200

        print("--> Step 8: Network Metrics")
        net_res = client.get("/api/network/metrics")
        assert net_res.status_code == 200

        print("--> Step 9: Run Experiment")
        exp_res = client.post("/api/experiments/run", json={
            "name": "E2E Automated Verification Benchmark",
            "video_source": "sample",
            "goal_type": "restricted_zone",
            "protocol": "TCP",
            "duration_sec": 0.2,
            "simulated_delay_ms": 0.0,
            "simulated_loss_pct": 0.0,
            "notes": "E2E verification run"
        })
        assert exp_res.status_code == 200

        print("--> Step 10: History")
        hist_res = client.get("/api/experiments/history")
        assert hist_res.status_code == 200

        print("--> Step 11: Devices")
        dev_res = client.get("/api/devices")
        assert dev_res.status_code == 200

        print("--> Step 12: Security Status")
        sec_res = client.get("/api/security/status")
        assert sec_res.status_code == 200

        print("--> Step 13: Reports CSV")
        rep_res = client.get("/api/reports/export/csv")
        assert rep_res.status_code == 200
        print("--> ALL E2E STEPS COMPLETED SUCCESSFULLY!")

if __name__ == "__main__":
    test_full_system_e2e_flow()



