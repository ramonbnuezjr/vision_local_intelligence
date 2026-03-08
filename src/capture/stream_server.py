"""MJPEG stream server for live camera view."""

import io
import logging
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Optional

import cv2

logger = logging.getLogger(__name__)

# Shared state: latest frame (BGR numpy array) and lock.
_stream_frame: Optional[object] = None
_stream_lock = threading.Lock()
_stream_boundary = b"--frame"


def update_latest_frame(frame: object) -> None:
    """Update the frame used for the live stream (call from pipeline)."""
    global _stream_frame
    with _stream_lock:
        _stream_frame = frame.copy() if frame is not None else None


def _get_latest_jpeg() -> Optional[bytes]:
    """Encode latest frame as JPEG; return None if no frame."""
    with _stream_lock:
        frame = _stream_frame
    if frame is None:
        return None
    _, buf = cv2.imencode(".jpg", frame)
    return buf.tobytes()


class _StreamHandler(BaseHTTPRequestHandler):
    """Serves GET /live as MJPEG."""

    def do_GET(self) -> None:
        if self.path != "/live":
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header(
            "Content-Type",
            "multipart/x-mixed-replace; boundary=frame",
        )
        self.end_headers()
        try:
            while True:
                jpeg = _get_latest_jpeg()
                if jpeg:
                    self.wfile.write(_stream_boundary)
                    self.wfile.write(b"\r\nContent-Type: image/jpeg\r\n")
                    self.wfile.write(f"Content-Length: {len(jpeg)}\r\n\r\n".encode())
                    self.wfile.write(jpeg)
                    self.wfile.write(b"\r\n")
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as e:
            logger.warning("Stream error: %s", e)

    def log_message(self, format: str, *args: object) -> None:
        pass


def run_stream_server(host: str, port: int) -> None:
    """Run MJPEG server in the current thread (blocking)."""
    server = HTTPServer((host, port), _StreamHandler)
    logger.info("Live stream: http://%s:%s/live", host or "0.0.0.0", port)
    try:
        server.serve_forever()
    finally:
        server.server_close()
