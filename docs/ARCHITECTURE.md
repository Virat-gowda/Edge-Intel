# EDGEINTEL — Architecture & API Reference

> **Version:** 2.0 (Universal Edge AI)  
> **Platform:** Python 3.13 · FastAPI · React 18 · Vite · SQLite  
> **Last Updated:** 2026-11-25

---

## 1. System Overview

EDGEINTEL is an AI-driven goal-oriented communication platform for intelligent edge systems. It demonstrates that **transmitting only task-relevant information** (goal-oriented communication) reduces network bandwidth, latency, and compute overhead compared to full-frame video streaming.

**Version 2.0** extends the original traffic-monitoring platform into a **universal industrial AI perception hub** supporting 7 configurable application profiles.

---

## 2. Architecture

```
backend/app/
├── main.py                    # FastAPI app + 13 routers
├── database.py                # SQLAlchemy engine + session factory
├── config.py                  # Settings (env vars, never hardcoded secrets)
├── api/                       # 13 REST route handler files
│   ├── auth.py                │   ├── communication.py
│   ├── dashboard.py           │   ├── network.py
│   ├── video.py               │   ├── experiments.py
│   ├── detection.py           │   ├── devices.py
│   ├── security.py            │   ├── reports.py
│   ├── profiles.py  [NEW]     │   ├── industrial.py  [NEW]
│   ├── object_history.py [NEW]└── robotics.py    [NEW]
├── models/schema.py           # 16 SQLAlchemy ORM tables
├── schemas/                   # Pydantic request/response models
└── services/                  # 12 business-logic singletons
    ├── ai_engine.py           # YOLO / CV-fallback detection adapter
    ├── goal_engine.py         # 13 configurable goals
    ├── comm_engine.py         # TCP/UDP pipeline + industrial steps
    ├── security_engine.py     # JWT, PBKDF2, AES-256-GCM, TLS
    ├── network_engine.py      # Latency / throughput measurement
    ├── edge_server.py         # TCP:9001 / UDP:9002 receiver
    ├── video_engine.py        # OpenCV webcam / file / sample source
    ├── analytics_engine.py    # Experiment runner + data-reduction stats
    ├── application_profiles.py [NEW]  # 7 built-in profiles
    ├── industrial_engine.py   [NEW]   # Pose, defect, inspection rules
    ├── object_history.py      [NEW]   # Object identity + cross-frame tracking
    ├── robotics_engine.py     [NEW]   # Robot task planner + simulator
    └── db_persistence.py      [NEW]   # Non-fatal SQLAlchemy write-through
```

**Frontend — 17 pages, 3 navigation groups:**
```
Core Platform:  Overview · Live Monitoring · Network Analytics · Experiments
                Detection · Edge Server · Devices · Security · Settings · Reports
Industrial Intelligence:  Domain Datasets [NEW] · Application Profiles
                           Industrial Intelligence · Quality Inspection
                           Pose & Orientation · Object History · Robotics
```

---

## 3. Database Schema (16 Tables)

### Original v1.0 (8 tables)
| Table | Purpose |
|-------|---------|
| `users` | Authentication · roles (admin / operator / viewer) |
| `devices` | Edge cameras and IoT gateways |
| `detections` | Per-frame detection events with goal decision |
| `transmitted_messages` | Packet-level transmission records |
| `communication_sessions` | Session-level metrics |
| `experiment_runs` | Comparative experiment results |
| `audit_logs` | Security audit trail |
| `system_config` | Key-value runtime configuration |

### Extension v2.0 (8 tables)
| Table | Purpose |
|-------|---------|
| `object_instances` | Unique physical object identities tracked over time |
| `object_observations` | Per-detection observation records linked to instances |
| `inspection_results` | PASS / FAIL / REVIEW_REQUIRED verdicts with quality score |
| `defect_records` | Individual defect classifications (crack, scratch, etc.) |
| `pose_estimates` | 2D angle/orientation estimates (3D only with calibrated depth) |
| `robot_tasks` | Validated robot instructions |
| `robot_execution_events` | Execution outcomes per robot task |
| `application_profiles` | Stored custom profile configurations |

---

## 4. API Reference

### Authentication
```
POST /api/auth/login         { username, password } → { access_token }
```

### Dashboard
```
GET  /api/dashboard/overview → OverviewData (KPIs, system health, is_transmitting)
```

### Video
```
GET  /api/video/status
POST /api/video/control      { action: start|stop|pause|resume, source, fps }
POST /api/video/upload       multipart/form-data
GET  /api/video/datasets     → list all 7 synthetic domain datasets (file, size, ready)
POST /api/video/datasets/generate → regenerate all 7 synthetic datasets on demand
```

### Detection
```
GET  /api/detection/config
POST /api/detection/goal     { goal_type, confidence_threshold, custom_roi }
POST /api/detection/model    { adapter: yolo|cv_fallback }
```

### Communication
```
POST /api/communication/start  {
  mode,                         # traditional | goal_oriented
  protocol,                     # TCP | UDP
  camera_id,
  target_goal,
  encryption,
  simulated_delay_ms,
  simulated_packet_loss_pct,
  application_profile           # ← NEW: activates industrial pipeline
}
POST /api/communication/stop
POST /api/communication/step
GET  /api/comm/status
```

### Application Profiles [NEW]
```
GET  /api/profiles           → all 7 built-in + custom profiles
GET  /api/profiles/active    → currently active profile
POST /api/profiles/activate  { profile_id }
POST /api/profiles/create    { profile_id, name, description, ... }
```

**Built-in profiles:**
| Profile ID | Name | Capabilities |
|-----------|------|-------------|
| `smart_traffic` | Smart Traffic Intelligence | TRACK |
| `industrial_inspection` | Industrial Product Inspection | POSE, DEFECT, TRACK |
| `robotic_pick_place` | Robotic Pick and Place | POSE, TRACK, ROBOT |
| `object_pose_orientation` | Object Position & Orientation | POSE, TRACK |
| `smart_warehouse` | Smart Warehouse Intelligence | POSE, TRACK |
| `human_robot_collaboration` | Human-Robot Collaboration | POSE, TRACK, ROBOT |
| `custom_ai` | Custom AI Application | base |

### Industrial Intelligence [NEW]
```
GET  /api/industrial/status
GET  /api/industrial/config
POST /api/industrial/config   { pose_enabled, defect_enabled, ... }
GET  /api/industrial/defects  ?instance_id=&limit=
GET  /api/industrial/inspections  ?verdict=&limit=
POST /api/industrial/inspection-rule { rule_name, min_quality_score, ... }
POST /api/industrial/analyze  {
  frame_b64,          # base64 JPEG frame
  detections[],       # raw detection list from AI engine
  camera_id
} → { results: [{ pose, defects[], inspection_result, instance_id }] }
```

### Object History [NEW]
```
GET    /api/history/stats        → { total_tracked, nominal, defective, by_class }
GET    /api/history/instances    ?camera_id=&object_class=&condition=&limit=
GET    /api/history/instances/{id}
POST   /api/history/verify       { instance_id, verified_by, verdict, notes }
DELETE /api/history/cleanup      → { removed }
```

### Robotics [NEW]
```
GET    /api/robotics/status
GET    /api/robotics/config
POST   /api/robotics/config      { enabled, auto_execute }
GET    /api/robotics/workspace
POST   /api/robotics/workspace   { image_x_max, image_y_max, min_action_confidence }
GET    /api/robotics/tasks       ?status=&limit=
POST   /api/robotics/execute     { task_id }
DELETE /api/robotics/queue       → { cleared }
```

---

## 5. Goal Engine (13 Goals)

**Original (v1.0):** `vehicle_detection` · `people_counting` · `restricted_zone`
`object_intrusion` · `traffic_monitoring` · `custom_object`

**Industrial (v2.0):** `product_inspection` · `defect_detection` · `orientation_check`
`assembly_verification` · `object_positioning` · `inventory_tracking` · `proximity_alert`

---

## 6. Robot Task Actions

| Action | Trigger |
|--------|---------|
| `PICK` | Nominal, in workspace, confidence ≥ 70% |
| `REJECT` | Inspection FAIL or defective |
| `REQUEST_HUMAN_REVIEW` | Inspection uncertain / requires review |
| `WAIT` | Low confidence or outside workspace |
| `INSPECT` | Manual inspection command |
| `PLACE` | After successful PICK |
| `HOME` | Return to home position |
| `ABORT` | Safety abort |

---

## 7. Security Architecture

| Layer | Mechanism |
|-------|-----------|
| Authentication | JWT (HS256), 30-minute expiry |
| Passwords | PBKDF2-HMAC-SHA256 (100k iterations) |
| TCP transport | TLS 1.3 |
| UDP payload | AES-256-GCM authenticated encryption |
| Message integrity | HMAC-SHA256 per packet |
| Secrets | Environment variables only — never in frontend |
| RBAC | admin / operator / viewer |

---

## 8. Running the Platform

```powershell
# From project root: c:\Users\Administrator\OneDrive\Desktop\CN
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000

# Default credentials: admin / Admin123!
# Dashboard: http://127.0.0.1:8000
# Edge TCP:  127.0.0.1:9001
# Edge UDP:  127.0.0.1:9002

# Tests
python -m pytest backend/tests/test_all_modules.py -v          # 7 original
python backend/tests/test_upgrade_verification.py               # 17 endpoint checks
python backend/tests/test_new_features.py                       # 22 new feature checks
```

---

## 9. DB Write-Through Policy

| Data | Trigger | Table |
|------|---------|-------|
| Object identity created/updated | `process_detection()` | `object_instances` |
| Defect detected | `add_observation()` | `defect_records` |
| Pose estimate | Every 5th observation | `pose_estimates` |
| Inspection verdict | `analyze_frame_detections()` | `inspection_results` |
| Robot task created | `plan_task_from_detection()` | `robot_tasks` |
| Robot task executed | `execute_task()` | `robot_tasks` + `robot_execution_events` |

> [!NOTE]  
> All DB writes in `db_persistence.py` are **non-fatal** — any error is logged as a warning, and the main processing pipeline continues uninterrupted.

---

## 10. Constraints & Policies

> [!IMPORTANT]
> - **3D coordinates** are only provided with calibrated depth sensor data. Never invented from uncalibrated RGB.
> - **Robot commands** require workspace constraint validation + confidence threshold before dispatch.
> - **Object identity** marked "uncertain" unless human-verified or barcode/QR confirmed.
> - **Duplicate identity** never created by appearance alone — IoU spatial matching required.
> - **Encryption keys, passwords, tokens** never stored in frontend code or hardcoded.

---

## 11. Extending the Platform

### Add a new application profile
```python
# backend/app/services/application_profiles.py → _BUILTIN_PROFILES
"my_profile": ApplicationProfile(
    profile_id="my_profile", name="My Profile",
    ai_goals=["product_inspection"], enable_pose=True,
    enable_defect=True, enable_tracking=True, enable_robotics=False,
)
```

### Add a new robot adapter (ROS2 / MQTT / OPC-UA)
```python
# Implement the adapter protocol:
class MyRobotAdapter:
    def execute(self, task: RobotTask) -> Dict[str, Any]: ...
    def get_status(self) -> Dict[str, Any]: ...
# Then: robotics_engine.adapter = MyRobotAdapter()
```

### Add a new detection goal
```python
# backend/app/services/goal_engine.py → SUPPORTED_GOALS
"my_goal": { "name": "My Goal", "classes": ["bottle"], "description": "..." }
```
