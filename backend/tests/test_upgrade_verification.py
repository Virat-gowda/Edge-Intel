"""
EDGEINTEL Upgrade Verification — Tests all original + extension endpoints.
Runs as a pytest test suite or standalone CLI script.
"""
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

def test_all_endpoints_and_profiles():
    with TestClient(app) as client:
        # 1. Original Endpoints
        orig_paths = [
            '/', '/api/dashboard/overview', '/api/video/status', '/api/detection/config',
            '/api/network/metrics', '/api/experiments/history', '/api/devices', '/api/security/status'
        ]
        for path in orig_paths:
            r = client.get(path)
            assert r.status_code == 200, f"Original endpoint {path} returned {r.status_code}: {r.text}"

        # 2. Extension Endpoints
        ext_paths = [
            '/api/profiles', '/api/profiles/active', '/api/industrial/status',
            '/api/industrial/defects', '/api/industrial/inspections',
            '/api/history/stats', '/api/history/instances',
            '/api/robotics/status', '/api/robotics/tasks',
            '/api/video/datasets'
        ]
        for path in ext_paths:
            r = client.get(path)
            assert r.status_code == 200, f"Extension endpoint {path} returned {r.status_code}: {r.text}"

        # 3. Profile Activation
        for pid in ['industrial_inspection', 'robotic_pick_place', 'smart_warehouse', 'smart_traffic']:
            r = client.post('/api/profiles/activate', json={'profile_id': pid})
            assert r.status_code == 200
            data = r.json()
            assert data.get('success') is True, f"Activation for {pid} failed: {data}"

        # 4. Verify profile details have correct capabilities
        r = client.get('/api/profiles')
        assert r.status_code == 200
        profiles = r.json().get('profiles', [])
        assert len(profiles) == 7

        # 5. Verify datasets endpoint returns all 7 ready datasets
        r = client.get('/api/video/datasets')
        assert r.status_code == 200
        datasets = r.json().get('datasets', [])
        assert len(datasets) == 7
        for d in datasets:
            assert d.get('ready') is True, f"Dataset {d.get('filename')} not ready"

        # 6. Verify robotics status
        r = client.get('/api/robotics/status')
        assert r.status_code == 200
        rob_data = r.json()
        assert rob_data.get('adapter', {}).get('connected') is True

        # 7. Verify goal engine has new goals
        r = client.get('/api/detection/config')
        assert r.status_code == 200
        goals = list(r.json().get('supported_goals', {}).keys())
        new_goals = [g for g in goals if g in ('product_inspection', 'defect_detection', 'orientation_check',
                                                'assembly_verification', 'object_positioning',
                                                'inventory_tracking', 'proximity_alert')]
        assert len(new_goals) == 7

if __name__ == '__main__':
    test_all_endpoints_and_profiles()
    print("ALL VERIFICATION TESTS PASSED")
