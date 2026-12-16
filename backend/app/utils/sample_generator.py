"""
EDGEINTEL — Multi-Domain Sample Dataset Generator
Generates deterministic synthetic video datasets for all 7 application profiles.
Each video contains domain-appropriate moving objects with labels, so YOLO can
detect them and the goal engine can filter them.

Datasets generated:
  A. traffic_sample.mp4         — Smart Traffic Intelligence
  B. industrial_sample.mp4      — Industrial Product Inspection
  C. robotics_sample.mp4        — Robotic Pick and Place
  D. pose_sample.mp4            — Object Position & Orientation Intelligence
  E. warehouse_sample.mp4       — Smart Warehouse Intelligence
  F. hrc_sample.mp4             — Human-Robot Collaboration
  G. custom_sample.mp4          — Custom AI Application (mixed objects)
"""
import os
import cv2
import numpy as np
import math

OUTPUT_DIR = "sample_data"
W, H = 640, 480
FPS = 20

# ─────────────────────────────────────────────────────────────────────────────
# Shared drawing helpers
# ─────────────────────────────────────────────────────────────────────────────

def _stamp(frame, text, pos=(10, 22)):
    cv2.putText(frame, text, pos, cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 220, 100), 1, cv2.LINE_AA)


def _box_label(frame, x, y, w, h, label, color=(0, 200, 255), thickness=2):
    cv2.rectangle(frame, (x, y), (x + w, y + h), color, thickness)
    cv2.putText(frame, label, (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.38, color, 1, cv2.LINE_AA)


def _make_writer(filename, fps=FPS, size=(W, H)):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, filename)
    if os.path.exists(path) and os.path.getsize(path) > 20_000:
        print(f"  [skip] {filename} already exists")
        return None, path
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    return cv2.VideoWriter(path, fourcc, fps, size), path


def _release(writer):
    if writer:
        writer.release()


# ─────────────────────────────────────────────────────────────────────────────
# A. Smart Traffic Intelligence  (already exists — only regenerate if missing)
# ─────────────────────────────────────────────────────────────────────────────

def generate_sample_traffic_video(output_path="sample_data/traffic_sample.mp4",
                                   duration_seconds=15, fps=20):
    """Original traffic generator — kept for backward compatibility."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    if os.path.exists(output_path) and os.path.getsize(output_path) > 10_000:
        return output_path

    total_frames = duration_seconds * fps
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(output_path, fourcc, fps, (W, H))
    rx1, ry1, rx2, ry2 = 350, 150, 580, 380

    for fi in range(total_frames):
        frame = np.full((H, W, 3), 40, dtype=np.uint8)
        cv2.rectangle(frame, (0, 0), (W, 100), (90, 90, 90), -1)
        for x in range(0, W, 60):
            cv2.line(frame, (x, 260), (x + 30, 260), (220, 220, 220), 3)
        overlay = frame.copy()
        cv2.rectangle(overlay, (rx1, ry1), (rx2, ry2), (0, 0, 180), -1)
        cv2.addWeighted(overlay, 0.25, frame, 0.75, 0, frame)
        cv2.rectangle(frame, (rx1, ry1), (rx2, ry2), (0, 50, 220), 2)
        cv2.putText(frame, "RESTRICTED ZONE", (rx1 + 10, ry1 + 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 100, 255), 1)
        car_x = int((fi * 7) % (W + 120)) - 80
        if 0 <= car_x <= W - 60:
            cv2.rectangle(frame, (car_x, 180), (car_x + 90, 225), (180, 80, 30), -1)
            cv2.putText(frame, "car", (car_x, 175), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (200, 200, 200), 1)
        bus_x = W - int((fi * 5) % (W + 150))
        if 0 <= bus_x <= W - 110:
            cv2.rectangle(frame, (bus_x, 310), (bus_x + 110, 365), (30, 180, 220), -1)
            cv2.putText(frame, "bus", (bus_x, 305), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (200, 200, 200), 1)
        ped_x = int((fi * 3) % (W + 40)) - 20
        if 0 <= ped_x <= W - 20:
            cv2.circle(frame, (ped_x + 10, 50), 7, (200, 170, 140), -1)
            cv2.rectangle(frame, (ped_x + 5, 57), (ped_x + 15, 82), (0, 160, 80), -1)
            cv2.putText(frame, "person", (ped_x, 42), cv2.FONT_HERSHEY_SIMPLEX, 0.32, (200, 200, 200), 1)
        _stamp(frame, f"TRAFFIC | CAM-001 | F:{fi:04d}")
        out.write(frame)

    out.release()
    return output_path


# ─────────────────────────────────────────────────────────────────────────────
# B. Industrial Product Inspection
# ─────────────────────────────────────────────────────────────────────────────

def generate_industrial_sample(duration_seconds=15, fps=FPS):
    writer, path = _make_writer("industrial_sample.mp4", fps)
    if not writer:
        return path
    total = duration_seconds * fps

    # Product types: bottle, cup, bowl, vase
    products = [
        {"name": "bottle", "color": (60, 120, 220), "w": 40, "h": 90},
        {"name": "cup",    "color": (60, 200, 100), "w": 50, "h": 55},
        {"name": "bowl",   "color": (220, 160, 40), "w": 70, "h": 40},
        {"name": "vase",   "color": (200, 60, 180), "w": 35, "h": 95},
    ]
    # Conveyor belt params
    belt_y1, belt_y2 = 200, 320
    # Defect frame windows (10% of frames have defect markers)
    defect_frames = set(range(60, 80)) | set(range(180, 210)) | set(range(270, 290))

    for fi in range(total):
        frame = np.full((H, W, 3), 20, dtype=np.uint8)

        # Conveyor belt
        cv2.rectangle(frame, (0, belt_y1), (W, belt_y2), (60, 50, 45), -1)
        # Belt stripes moving right
        offset = (fi * 4) % 60
        for bx in range(-60 + offset, W + 60, 60):
            cv2.line(frame, (bx, belt_y1 + 5), (bx, belt_y2 - 5), (80, 70, 65), 2)
        # Inspection zone highlight
        cv2.rectangle(frame, (280, belt_y1 - 10), (380, belt_y2 + 10), (0, 180, 255), 2)
        cv2.putText(frame, "INSPECTION ZONE", (285, belt_y1 - 15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 180, 255), 1)

        # Three products on belt at different positions
        for i, prod in enumerate(products[:3]):
            px = int((fi * 3 + i * 160) % (W + 100)) - 60
            py = belt_y1 + 15
            if 0 <= px <= W - prod["w"]:
                col = prod["color"]
                # Draw product shape
                cv2.rectangle(frame, (px, py), (px + prod["w"], py + prod["h"]), col, -1)
                cv2.rectangle(frame, (px, py), (px + prod["w"], py + prod["h"]), (200, 200, 200), 1)
                # Defect marker (red crack line) in defect windows
                if fi in defect_frames and i == 1:
                    cv2.line(frame, (px + 10, py + 20), (px + 30, py + 40), (0, 0, 255), 2)
                    cv2.putText(frame, "DEFECT", (px, py - 5),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 255), 1)
                else:
                    cv2.putText(frame, prod["name"], (px, py - 5),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.38, (220, 220, 220), 1)

        # Camera/sensor overlay
        cv2.putText(frame, "INDUSTRIAL CAMERA | INSPECTION MODE", (10, H - 15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.38, (100, 100, 100), 1)
        _stamp(frame, f"INDUSTRIAL | CAM-002 | F:{fi:04d}")
        writer.write(frame)

    _release(writer)
    return path


# ─────────────────────────────────────────────────────────────────────────────
# C. Robotic Pick and Place
# ─────────────────────────────────────────────────────────────────────────────

def generate_robotics_sample(duration_seconds=15, fps=FPS):
    writer, path = _make_writer("robotics_sample.mp4", fps)
    if not writer:
        return path
    total = duration_seconds * fps

    # Workspace zones
    pickup_zone = (50, 160, 200, 320)    # x1,y1,x2,y2
    dropoff_zone = (420, 160, 580, 320)
    reject_zone  = (200, 380, 420, 460)

    # Objects to pick: bottle, cup, can
    items = [
        {"name": "bottle",  "color": (80, 150, 220), "x0": 80,  "y0": 220},
        {"name": "cup",     "color": (60, 200, 120), "x0": 130, "y0": 250},
        {"name": "can",     "color": (200, 150, 40), "x0": 100, "y0": 200},
    ]

    for fi in range(total):
        frame = np.full((H, W, 3), 15, dtype=np.uint8)

        # Draw workspace zones
        cv2.rectangle(frame, pickup_zone[:2], pickup_zone[2:], (0, 160, 80), 2)
        cv2.putText(frame, "PICKUP ZONE", (pickup_zone[0] + 5, pickup_zone[1] - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 160, 80), 1)
        cv2.rectangle(frame, dropoff_zone[:2], dropoff_zone[2:], (0, 120, 255), 2)
        cv2.putText(frame, "DROP-OFF", (dropoff_zone[0] + 5, dropoff_zone[1] - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 120, 255), 1)
        cv2.rectangle(frame, reject_zone[:2], reject_zone[2:], (0, 0, 200), 2)
        cv2.putText(frame, "REJECT BIN", (reject_zone[0] + 30, reject_zone[1] + 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 200), 1)

        # Animated robot arm (simple line + circle gripper)
        cycle = total // 3
        phase = fi % cycle
        t = phase / cycle
        # Arm swings from pickup to dropoff
        arm_x = int(pickup_zone[0] + (dropoff_zone[2] - pickup_zone[0]) * min(t * 2, 1))
        arm_y = int(H // 2 - 60 * math.sin(math.pi * t))
        cv2.line(frame, (W // 2, 50), (arm_x, arm_y), (150, 150, 150), 4)
        cv2.circle(frame, (arm_x, arm_y), 12, (200, 200, 200), 2)  # gripper
        cv2.putText(frame, "ROBOT ARM", (arm_x - 30, arm_y - 18),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.32, (200, 200, 200), 1)

        # Objects
        for i, item in enumerate(items):
            ix = item["x0"] + (i * 30)
            iy = item["y0"]
            if fi % cycle < cycle // 2:
                # Object in pickup zone
                cv2.rectangle(frame, (ix, iy), (ix + 35, iy + 55), item["color"], -1)
                cv2.putText(frame, item["name"], (ix, iy - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.35, (220, 220, 220), 1)
            else:
                # Object moved to dropoff zone
                dx = dropoff_zone[0] + 20 + i * 40
                dy = 220
                cv2.rectangle(frame, (dx, dy), (dx + 35, dy + 55), item["color"], -1)
                cv2.putText(frame, item["name"], (dx, dy - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.35, (220, 220, 220), 1)

        _stamp(frame, f"ROBOTICS | CAM-003 | F:{fi:04d}")
        writer.write(frame)

    _release(writer)
    return path


# ─────────────────────────────────────────────────────────────────────────────
# D. Object Position & Orientation Intelligence
# ─────────────────────────────────────────────────────────────────────────────

def generate_pose_sample(duration_seconds=15, fps=FPS):
    writer, path = _make_writer("pose_sample.mp4", fps)
    if not writer:
        return path
    total = duration_seconds * fps

    objects = [
        {"name": "bottle", "cx": 160, "cy": 240, "w": 35, "h": 85, "color": (80, 150, 220)},
        {"name": "cup",    "cx": 320, "cy": 240, "w": 50, "h": 55, "color": (60, 200, 100)},
        {"name": "bowl",   "cx": 480, "cy": 280, "w": 70, "h": 40, "color": (220, 160, 40)},
    ]

    for fi in range(total):
        frame = np.full((H, W, 3), 18, dtype=np.uint8)

        # Grid overlay for orientation reference
        for gx in range(0, W, 80):
            cv2.line(frame, (gx, 0), (gx, H), (30, 30, 30), 1)
        for gy in range(0, H, 80):
            cv2.line(frame, (0, gy), (W, gy), (30, 30, 30), 1)

        # Cross-hair at center
        cv2.line(frame, (W // 2, 0), (W // 2, H), (40, 40, 40), 1)
        cv2.line(frame, (0, H // 2), (W, H // 2), (40, 40, 40), 1)

        for i, obj in enumerate(objects):
            # Each object rotates at different speed
            angle_deg = (fi * (3 + i * 2)) % 360
            angle_rad = math.radians(angle_deg)

            # Slight orbital motion
            cx = obj["cx"] + int(20 * math.cos(fi * 0.04 + i))
            cy = obj["cy"] + int(10 * math.sin(fi * 0.04 + i))

            # Draw rotated rectangle using polylines
            hw, hh = obj["w"] // 2, obj["h"] // 2
            corners = [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]
            rotated = []
            for (px, py) in corners:
                rx = int(cx + px * math.cos(angle_rad) - py * math.sin(angle_rad))
                ry = int(cy + px * math.sin(angle_rad) + py * math.cos(angle_rad))
                rotated.append((rx, ry))
            pts = np.array(rotated, np.int32).reshape((-1, 1, 2))
            cv2.polylines(frame, [pts], True, obj["color"], 2)
            cv2.fillPoly(frame, [pts], tuple(c // 2 for c in obj["color"]))

            # Orientation arrow
            arrow_x = int(cx + hh * math.cos(angle_rad))
            arrow_y = int(cy + hh * math.sin(angle_rad))
            cv2.arrowedLine(frame, (cx, cy), (arrow_x, arrow_y), (0, 240, 240), 2, tipLength=0.3)

            # Label with angle
            cv2.putText(frame, f"{obj['name']} {angle_deg:.0f}deg",
                        (max(0, cx - 30), max(10, cy - hh - 8)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.35, (200, 200, 200), 1)

        _stamp(frame, f"POSE & ORIENTATION | CAM-004 | F:{fi:04d}")
        writer.write(frame)

    _release(writer)
    return path


# ─────────────────────────────────────────────────────────────────────────────
# E. Smart Warehouse Intelligence
# ─────────────────────────────────────────────────────────────────────────────

def generate_warehouse_sample(duration_seconds=15, fps=FPS):
    writer, path = _make_writer("warehouse_sample.mp4", fps)
    if not writer:
        return path
    total = duration_seconds * fps

    # Shelves layout
    shelves = [(20, 60, 220, 110), (20, 130, 220, 180), (20, 200, 220, 250),
               (380, 60, 580, 110), (380, 130, 580, 180), (380, 200, 580, 250)]
    # Items on shelves: boxes/bottles/etc
    shelf_items = [
        [("backpack", (100, 80, 200)), ("suitcase", (60, 160, 100)), ("handbag", (200, 100, 60))],
        [("bottle", (80, 150, 220)), ("cup", (60, 200, 120))],
        [("book", (180, 180, 60)), ("laptop", (120, 120, 120))],
        [("backpack", (100, 80, 200)), ("bottle", (80, 150, 220))],
        [("suitcase", (60, 160, 100)), ("cup", (60, 200, 120))],
        [("laptop", (120, 120, 120)), ("handbag", (200, 100, 60))],
    ]

    # Forklift / worker moving across aisle
    aisle_x1, aisle_x2 = 230, 370

    for fi in range(total):
        frame = np.full((H, W, 3), 15, dtype=np.uint8)

        # Floor aisle
        cv2.rectangle(frame, (aisle_x1, 0), (aisle_x2, H - 60), (30, 28, 25), -1)
        # Aisle arrows
        for ay in range(30, H - 80, 80):
            cv2.arrowedLine(frame, (W // 2, ay), (W // 2, ay + 50), (50, 50, 50), 2)

        # Draw shelves + items
        for si, (sx1, sy1, sx2, sy2) in enumerate(shelves):
            cv2.rectangle(frame, (sx1, sy1), (sx2, sy2), (60, 55, 50), 2)
            items = shelf_items[si]
            iw = (sx2 - sx1) // max(len(items), 1)
            for ii, (iname, icolor) in enumerate(items):
                ix = sx1 + ii * iw + 5
                iy = sy1 + 5
                cv2.rectangle(frame, (ix, iy), (ix + iw - 10, sy2 - 5), icolor, -1)
                cv2.putText(frame, iname[:6], (ix, iy - 3),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.28, (200, 200, 200), 1)

        # Moving forklift (rectangle + mast)
        fk_x = aisle_x1 + 15
        fk_y = int((fi * 2) % (H - 120))
        cv2.rectangle(frame, (fk_x, fk_y), (fk_x + 60, fk_y + 70), (200, 160, 40), -1)
        cv2.rectangle(frame, (fk_x + 50, fk_y - 20), (fk_x + 65, fk_y + 70), (160, 120, 30), 2)
        cv2.putText(frame, "forklift", (fk_x, fk_y - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.35, (220, 220, 220), 1)

        # Walking person
        per_x = aisle_x2 - 40
        per_y = int((fi * 1.5 + 100) % (H - 80))
        cv2.circle(frame, (per_x + 10, per_y), 8, (200, 170, 140), -1)
        cv2.rectangle(frame, (per_x + 5, per_y + 8), (per_x + 15, per_y + 35), (0, 100, 180), -1)
        cv2.putText(frame, "person", (per_x - 5, per_y - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.32, (220, 220, 220), 1)

        _stamp(frame, f"WAREHOUSE | CAM-005 | F:{fi:04d}")
        writer.write(frame)

    _release(writer)
    return path


# ─────────────────────────────────────────────────────────────────────────────
# F. Human-Robot Collaboration (HRC)
# ─────────────────────────────────────────────────────────────────────────────

def generate_hrc_sample(duration_seconds=15, fps=FPS):
    writer, path = _make_writer("hrc_sample.mp4", fps)
    if not writer:
        return path
    total = duration_seconds * fps

    # Safety zones
    safe_zone   = (0, 0, W // 2, H)
    collab_zone = (W // 2, 0, W, H)

    for fi in range(total):
        frame = np.full((H, W, 3), 12, dtype=np.uint8)

        # Zone backgrounds
        overlay = frame.copy()
        cv2.rectangle(overlay, safe_zone[:2], safe_zone[2:], (0, 60, 0), -1)
        cv2.rectangle(overlay, collab_zone[:2], collab_zone[2:], (40, 40, 0), -1)
        cv2.addWeighted(overlay, 0.15, frame, 0.85, 0, frame)

        cv2.rectangle(frame, safe_zone[:2], safe_zone[2:], (0, 160, 0), 1)
        cv2.putText(frame, "SAFE ZONE", (20, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 160, 0), 1)
        cv2.rectangle(frame, collab_zone[:2], collab_zone[2:], (0, 200, 200), 1)
        cv2.putText(frame, "COLLABORATION ZONE", (W // 2 + 10, 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 200, 200), 1)

        # Dashed boundary line
        for dy in range(0, H, 20):
            cv2.line(frame, (W // 2, dy), (W // 2, dy + 10), (0, 200, 200), 2)

        # Human worker (left safe zone, then moves right)
        t = (fi / total)
        hx = int(80 + 220 * min(t * 3, 1))   # moves into collab zone over time
        hy = 220
        cv2.circle(frame, (hx + 10, hy - 30), 12, (200, 170, 140), -1)
        cv2.rectangle(frame, (hx, hy), (hx + 22, hy + 60), (0, 100, 200), -1)
        cv2.line(frame, (hx + 5, hy + 60), (hx + 2, hy + 90), (60, 60, 60), 3)
        cv2.line(frame, (hx + 17, hy + 60), (hx + 20, hy + 90), (60, 60, 60), 3)
        cv2.putText(frame, "person", (hx - 5, hy - 45),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.38, (220, 220, 220), 1)

        # Safety distance indicator
        robot_x = W - 150
        dist_px = abs(robot_x - hx)
        dist_color = (0, 220, 0) if dist_px > 150 else (0, 100, 255) if dist_px > 80 else (0, 0, 255)
        cv2.line(frame, (hx + 11, hy + 30), (robot_x, 280), dist_color, 1)
        cv2.putText(frame, f"dist:{dist_px}px", ((hx + robot_x) // 2 - 20, hy + 30 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.32, dist_color, 1)

        # Robot arm (right collab zone)
        ang = math.radians((fi * 2) % 360)
        rx_base = W - 100
        rx_tip = int(rx_base + 80 * math.cos(ang))
        ry_tip = int(280 + 60 * math.sin(ang))
        cv2.line(frame, (rx_base, 280), (rx_tip, ry_tip), (150, 150, 150), 5)
        cv2.circle(frame, (rx_tip, ry_tip), 10, (180, 180, 180), 2)
        cv2.putText(frame, "robot arm", (rx_base - 30, 265),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.35, (180, 180, 180), 1)

        # Alert if human too close
        if dist_px < 80:
            cv2.putText(frame, "!! PROXIMITY ALERT !!", (W // 4, H // 2),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        _stamp(frame, f"HRC | CAM-006 | F:{fi:04d}")
        writer.write(frame)

    _release(writer)
    return path


# ─────────────────────────────────────────────────────────────────────────────
# G. Custom AI Application (mixed general objects)
# ─────────────────────────────────────────────────────────────────────────────

def generate_custom_sample(duration_seconds=15, fps=FPS):
    writer, path = _make_writer("custom_sample.mp4", fps)
    if not writer:
        return path
    total = duration_seconds * fps

    # Mixed objects appearing at random positions, varied sizes
    objects = [
        {"name": "laptop",   "color": (120, 120, 120), "w": 70, "h": 50, "vx": 2,  "vy": 1,  "x": 80,  "y": 100},
        {"name": "bottle",   "color": (80, 150, 220),  "w": 30, "h": 80, "vx": -3, "vy": 2,  "x": 400, "y": 200},
        {"name": "cup",      "color": (60, 200, 100),  "w": 45, "h": 50, "vx": 1,  "vy": -2, "x": 200, "y": 300},
        {"name": "backpack", "color": (160, 80, 200),  "w": 60, "h": 80, "vx": -1, "vy": 3,  "x": 500, "y": 100},
        {"name": "clock",    "color": (220, 180, 40),  "w": 55, "h": 55, "vx": 2,  "vy": -1, "x": 300, "y": 150},
        {"name": "chair",    "color": (200, 100, 60),  "w": 65, "h": 85, "vx": -2, "vy": 1,  "x": 100, "y": 300},
    ]

    # Simulate positions
    positions = [(o["x"], o["y"]) for o in objects]

    for fi in range(total):
        frame = np.full((H, W, 3), 18, dtype=np.uint8)
        cv2.putText(frame, "CUSTOM AI APPLICATION — GENERAL OBJECT DETECTION", (10, H - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.33, (60, 60, 60), 1)

        for i, obj in enumerate(objects):
            px, py = positions[i]
            # Bounce off walls
            px = int(px + obj["vx"])
            py = int(py + obj["vy"])
            if px < 0 or px > W - obj["w"]:
                obj["vx"] *= -1
                px = max(0, min(px, W - obj["w"]))
            if py < 0 or py > H - obj["h"]:
                obj["vy"] *= -1
                py = max(0, min(py, H - obj["h"]))
            positions[i] = (px, py)

            cv2.rectangle(frame, (px, py), (px + obj["w"], py + obj["h"]),
                          tuple(c // 2 for c in obj["color"]), -1)
            cv2.rectangle(frame, (px, py), (px + obj["w"], py + obj["h"]), obj["color"], 1)
            cv2.putText(frame, obj["name"], (px, py - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.38, (220, 220, 220), 1)

        _stamp(frame, f"CUSTOM | CAM-007 | F:{fi:04d}")
        writer.write(frame)

    _release(writer)
    return path


# ─────────────────────────────────────────────────────────────────────────────
# Master generator — builds all 7 datasets
# ─────────────────────────────────────────────────────────────────────────────

DATASET_REGISTRY = {
    "smart_traffic":           {"file": "traffic_sample.mp4",    "label": "Smart Traffic Intelligence",          "source": "sample"},
    "industrial_inspection":   {"file": "industrial_sample.mp4", "label": "Industrial Product Inspection",       "source": "sample"},
    "robotic_pick_place":      {"file": "robotics_sample.mp4",   "label": "Robotic Pick and Place",              "source": "sample"},
    "object_pose_orientation": {"file": "pose_sample.mp4",       "label": "Object Position & Orientation",       "source": "sample"},
    "smart_warehouse":         {"file": "warehouse_sample.mp4",  "label": "Smart Warehouse Intelligence",        "source": "sample"},
    "human_robot_collaboration":{"file": "hrc_sample.mp4",       "label": "Human-Robot Collaboration",           "source": "sample"},
    "custom_ai":               {"file": "custom_sample.mp4",     "label": "Custom AI Application",               "source": "sample"},
}


def generate_all_datasets(output_dir: str = "sample_data") -> dict:
    """Generate all 7 domain datasets. Returns {profile_id: path}."""
    global OUTPUT_DIR
    OUTPUT_DIR = output_dir
    os.makedirs(output_dir, exist_ok=True)

    results = {}
    generators = [
        ("smart_traffic",            lambda: generate_sample_traffic_video(
                                         os.path.join(output_dir, "traffic_sample.mp4"))),
        ("industrial_inspection",    lambda: generate_industrial_sample()),
        ("robotic_pick_place",       lambda: generate_robotics_sample()),
        ("object_pose_orientation",  lambda: generate_pose_sample()),
        ("smart_warehouse",          lambda: generate_warehouse_sample()),
        ("human_robot_collaboration",lambda: generate_hrc_sample()),
        ("custom_ai",                lambda: generate_custom_sample()),
    ]

    for profile_id, fn in generators:
        label = DATASET_REGISTRY[profile_id]["label"]
        print(f"  Generating: {label}...")
        try:
            path = fn()
            results[profile_id] = path
            size_kb = os.path.getsize(path) // 1024
            print(f"    -> {os.path.basename(path)} ({size_kb} KB)")
        except Exception as e:
            print(f"    ERROR: {e}")
            results[profile_id] = None

    return results


if __name__ == "__main__":
    print("=== EDGEINTEL Dataset Generator ===")
    r = generate_all_datasets()
    print(f"\nGenerated {sum(1 for v in r.values() if v)} / {len(r)} datasets")
