import os
import cv2
import time
import base64
import threading
from typing import Optional, Generator, Tuple
import numpy as np

from backend.app.config import settings
from backend.app.utils.sample_generator import generate_sample_traffic_video

class VideoInputEngine:
    def __init__(self):
        self.lock = threading.RLock()
        self.cap: Optional[cv2.VideoCapture] = None
        self.source_type: str = "sample"  # webcam, file, sample
        self.source_path: str = ""
        self.fps: int = settings.DEFAULT_FRAME_RATE
        self.is_playing: bool = False
        self.frame_index: int = 0
        self.total_frames: int = 0
        self.last_frame: Optional[np.ndarray] = None
        self._ensure_default_sample()

    def _ensure_default_sample(self):
        sample_path = os.path.join(settings.UPLOAD_DIR, "traffic_sample.mp4")
        if not os.path.exists(sample_path):
            generate_sample_traffic_video(sample_path, duration_seconds=15, fps=20)
        self.source_path = sample_path

    def open_source(self, source: str) -> bool:
        """
        source can be "webcam", "webcam:0", "webcam:1", "sample", or path to file
        """
        with self.lock:
            if self.cap is not None:
                self.cap.release()
                self.cap = None

            self.frame_index = 0
            if source.startswith("webcam"):
                self.source_type = "webcam"
                cam_idx = 0
                if ":" in source:
                    try:
                        cam_idx = int(source.split(":")[1])
                    except ValueError:
                        cam_idx = 0
                self.cap = cv2.VideoCapture(cam_idx)
                self.source_path = f"webcam:{cam_idx}"
                self.total_frames = -1  # Stream
            elif source == "sample":
                self.source_type = "sample"
                self._ensure_default_sample()
                self.cap = cv2.VideoCapture(self.source_path)
                self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            else:
                self.source_type = "file"
                self.source_path = source
                if not os.path.exists(source):
                    return False
                self.cap = cv2.VideoCapture(source)
                self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))

            if self.cap and self.cap.isOpened():
                orig_fps = self.cap.get(cv2.CAP_PROP_FPS)
                if orig_fps and orig_fps > 0:
                    self.fps = min(int(orig_fps), 30)
                self.is_playing = True
                return True
            else:
                self.cap = None
                self.is_playing = False
                return False

    def read_frame(self) -> Tuple[bool, Optional[np.ndarray], int]:
        """
        Reads next frame according to playback state.
        Loops video if at the end of file/sample.
        """
        with self.lock:
            if self.cap is None or not self.cap.isOpened():
                # Auto-initialize with sample if not opened
                self.open_source("sample")
                if self.cap is None:
                    return False, None, 0

            ret, frame = self.cap.read()
            if not ret:
                if self.source_type in ["file", "sample"]:
                    # Loop video
                    self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    self.frame_index = 0
                    ret, frame = self.cap.read()
                
            if ret and frame is not None:
                self.frame_index += 1
                self.last_frame = frame
                return True, frame, self.frame_index
            else:
                return False, None, self.frame_index

    def pause(self):
        self.is_playing = False

    def resume(self):
        self.is_playing = True

    def set_fps(self, fps: int):
        self.fps = max(1, min(fps, 60))

    def get_status(self) -> dict:
        return {
            "source_type": self.source_type,
            "source_path": self.source_path,
            "fps": self.fps,
            "is_playing": self.is_playing,
            "frame_index": self.frame_index,
            "total_frames": self.total_frames,
            "is_opened": self.cap is not None and self.cap.isOpened()
        }

    def close(self):
        with self.lock:
            if self.cap is not None:
                self.cap.release()
                self.cap = None
            self.is_playing = False

# Global Singleton
video_engine = VideoInputEngine()
