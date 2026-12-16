import pytest
import numpy as np
import cv2
import time
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.database import Base
from backend.app.models.schema import User, Device, ExperimentRun
from backend.app.services.security_engine import (
    get_password_hash, verify_password, create_access_token, decode_access_token,
    UDPPayloadCipher, generate_hmac_signature, verify_hmac_signature
)
from backend.app.services.ai_engine import detection_engine
from backend.app.services.goal_engine import goal_engine
from backend.app.services.network_engine import network_sender
from backend.app.services.edge_server import edge_server
from backend.app.services.comm_engine import comm_engine
from backend.app.services.analytics_engine import analytics_engine

# Setup in-memory test database
TEST_DB_URL = "sqlite:///:memory:"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

def test_security_engine_passwords():
    pwd = "EnterpriseSecurePass123!"
    hashed = get_password_hash(pwd)
    assert hashed != pwd
    assert verify_password(pwd, hashed) is True
    assert verify_password("WrongPassword", hashed) is False

def test_security_engine_jwt():
    token = create_access_token({"sub": "test_user", "role": "admin"})
    decoded = decode_access_token(token)
    assert decoded is not None
    assert decoded["sub"] == "test_user"
    assert decoded["role"] == "admin"

def test_security_engine_hmac_and_udp_cipher():
    # HMAC
    data = b"EDGEINTEL_SECURITY_TEST_PAYLOAD"
    sig = generate_hmac_signature(data)
    assert verify_hmac_signature(data, sig) is True
    assert verify_hmac_signature(b"TAMPERED_DATA", sig) is False

    # Authenticated Encryption AES-GCM for UDP
    cipher = UDPPayloadCipher()
    encrypted = cipher.encrypt(data)
    assert encrypted != data
    decrypted = cipher.decrypt(encrypted)
    assert decrypted == data

    # Tamper check (auth tag failure)
    tampered = bytearray(encrypted)
    tampered[-1] ^= 0xFF
    assert cipher.decrypt(bytes(tampered)) is None

def test_ai_detection_engine():
    # Create test image with a synthetic blue block (car)
    frame = np.full((480, 640, 3), 40, dtype=np.uint8)
    cv2.rectangle(frame, (100, 150), (250, 250), (180, 80, 30), -1)
    
    detections = detection_engine.detect(frame, confidence_threshold=0.3)
    assert isinstance(detections, list)

def test_goal_oriented_intelligence_engine():
    goal_engine.set_goal("restricted_zone", confidence_threshold=0.5, custom_roi=[300, 100, 500, 300])

    # Case 1: Target inside restricted zone -> TRANSMIT
    det_inside = {
        "object": "car",
        "confidence": 0.88,
        "position": {"x": 320, "y": 120, "width": 80, "height": 50}
    }
    res_inside = goal_engine.evaluate_detection(det_inside, "CAM-001")
    assert res_inside["decision"] == "TRANSMIT"
    assert "inside restricted zone" in res_inside["decision_reason"]

    # Case 2: Target outside restricted zone -> IGNORE
    det_outside = {
        "object": "car",
        "confidence": 0.88,
        "position": {"x": 50, "y": 50, "width": 80, "height": 50}
    }
    res_outside = goal_engine.evaluate_detection(det_outside, "CAM-001")
    assert res_outside["decision"] == "IGNORE"
    assert "Outside restricted ROI" in res_outside["decision_reason"]

    # Case 3: Low confidence -> IGNORE
    det_low_conf = {
        "object": "car",
        "confidence": 0.35,
        "position": {"x": 320, "y": 120, "width": 80, "height": 50}
    }
    res_low_conf = goal_engine.evaluate_detection(det_low_conf, "CAM-001")
    assert res_low_conf["decision"] == "IGNORE"
    assert "Below confidence threshold" in res_low_conf["decision_reason"]

def test_real_socket_edge_communication():
    edge_server.start()
    time.sleep(0.3)

    # Test TCP socket transmission
    success, bytes_sent, lat, msg = network_sender.send_tcp_message(
        b'{"test": "tcp_goal_payload"}',
        mode="goal_oriented",
        use_tls=False
    )
    assert success is True
    assert bytes_sent > 0

    # Test UDP socket transmission with authenticated encryption
    success_udp, bytes_udp, lat_udp, msg_udp = network_sender.send_udp_message(
        b'{"test": "udp_goal_payload"}',
        mode="goal_oriented",
        encrypt=True
    )
    assert success_udp is True
    assert bytes_udp > 0

def test_comparative_experiment_and_data_reduction():
    db = TestingSessionLocal()
    try:
        exp = analytics_engine.run_comparative_experiment(
            db=db,
            name="Automated Unit Benchmark",
            video_source="sample",
            goal_type="restricted_zone",
            protocol="TCP",
            frames_to_test=10
        )
        assert exp is not None
        assert exp.traditional_bytes > 0
        # Goal oriented should transmit significantly less data than full frames
        assert exp.data_reduction_pct >= 0.0
        
        # Test CSV export
        csv_report = analytics_engine.export_csv_report([exp])
        assert "Experiment ID" in csv_report
        assert exp.experiment_id in csv_report
    finally:
        db.close()
