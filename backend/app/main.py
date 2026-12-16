import asyncio
import json
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from backend.app.config import settings
from backend.app.database import engine, Base, SessionLocal
from backend.app.models.schema import User, Device
from backend.app.services.security_engine import get_password_hash
from backend.app.services.edge_server import edge_server
from backend.app.services.comm_engine import comm_engine
from backend.app.services.video_engine import video_engine

# Import API Routers — Original
from backend.app.api.auth import router as auth_router
from backend.app.api.dashboard import router as dashboard_router
from backend.app.api.video import router as video_router
from backend.app.api.detection import router as detection_router
from backend.app.api.communication import router as comm_router
from backend.app.api.network import router as network_router
from backend.app.api.experiments import router as exp_router
from backend.app.api.devices import router as devices_router
from backend.app.api.security import router as security_router
from backend.app.api.reports import router as reports_router

# Import API Routers — Extension (Industrial Intelligence, Robotics, History, Profiles)
from backend.app.api.profiles import router as profiles_router
from backend.app.api.industrial import router as industrial_router
from backend.app.api.object_history import router as history_router
from backend.app.api.robotics import router as robotics_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("edgeintel")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create tables and seed default admin
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin = User(
                username="admin",
                email="admin@edgeintel.io",
                hashed_password=get_password_hash("Admin123!"),
                role="admin",
                is_active=True
            )
            db.add(admin)
        
        cam = db.query(Device).filter(Device.device_id == "CAM-001").first()
        if not cam:
            cam = Device(
                device_id="CAM-001",
                name="Perimeter Gate Alpha",
                device_type="edge_camera",
                ip_address="127.0.0.1",
                status="online",
                secret_token="cam001-secret-key-production"
            )
            db.add(cam)
        db.commit()
    finally:
        db.close()

    # Start Edge Server real TCP & UDP socket listeners
    edge_server.start()
    logger.info("EDGEINTEL Edge Server started on TCP: %s, UDP: %s", settings.EDGE_TCP_PORT, settings.EDGE_UDP_PORT)

    yield

    # Shutdown
    edge_server.stop()
    video_engine.close()
    logger.info("EDGEINTEL shutdown complete.")

app = FastAPI(
    title="EDGEINTEL — AI-Driven Goal-Oriented Communication Platform",
    description="Intelligent Edge Video Communication & Adaptive Bandwidth Optimization System",
    version=settings.VERSION,
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth_router, prefix=settings.API_V1_PREFIX)
app.include_router(dashboard_router, prefix=settings.API_V1_PREFIX)
app.include_router(video_router, prefix=settings.API_V1_PREFIX)
app.include_router(detection_router, prefix=settings.API_V1_PREFIX)
app.include_router(comm_router, prefix=settings.API_V1_PREFIX)
app.include_router(network_router, prefix=settings.API_V1_PREFIX)
app.include_router(exp_router, prefix=settings.API_V1_PREFIX)
app.include_router(devices_router, prefix=settings.API_V1_PREFIX)
app.include_router(security_router, prefix=settings.API_V1_PREFIX)
app.include_router(reports_router, prefix=settings.API_V1_PREFIX)

# Extension routers
app.include_router(profiles_router, prefix=settings.API_V1_PREFIX)
app.include_router(industrial_router, prefix=settings.API_V1_PREFIX)
app.include_router(history_router, prefix=settings.API_V1_PREFIX)
app.include_router(robotics_router, prefix=settings.API_V1_PREFIX)

# WebSocket Connection Manager for Live Streaming
class WebSocketManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in list(self.active_connections):
            try:
                await connection.send_text(json.dumps(message))
            except Exception:
                self.disconnect(connection)

ws_manager = WebSocketManager()

@app.websocket("/ws/live")
async def websocket_live_stream(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            # When video engine is playing or client requests frames, process a step
            if video_engine.is_playing:
                step_data = comm_engine.process_and_transmit_single_step()
                if step_data.get("status") != "NO_FRAME":
                    await websocket.send_text(json.dumps({
                        "type": "FRAME_UPDATE",
                        "data": step_data
                    }))
            # Delay proportional to target FPS
            delay = 1.0 / max(5, video_engine.fps)
            await asyncio.sleep(delay)
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception:
        ws_manager.disconnect(websocket)

# Mount Frontend Static Build for single-port unified deployment
import os
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

dist_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist"))
assets_dir = os.path.join(dist_dir, "assets")
if os.path.exists(assets_dir):
    app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        if full_path.startswith("api") or full_path.startswith("ws"):
            return None
        file_path = os.path.join(dist_dir, full_path)
        if os.path.exists(file_path) and os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(dist_dir, "index.html"))

