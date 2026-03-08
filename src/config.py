"""Configuration from environment; no secrets in repo."""

from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    All secrets must come from env (e.g. os.getenv); never hardcode.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    db_path: Path = Field(
        default=Path("./data/events.db"),
        description="Path to SQLite database file.",
    )
    camera_index: int = Field(default=0, description="OpenCV camera device index.")
    camera_id: str = Field(
        default="default",
        description="Label for this camera in events (e.g. brio).",
    )
    yolo_model: str = Field(
        default="yolov8n.pt",
        description="YOLO model name or path (e.g. yolov8n.pt).",
    )
    enable_slm: bool = Field(
        default=True,
        description="Whether to use Phi-3 for natural-language descriptions.",
    )
    llama_model_path: Optional[Path] = Field(
        default=None,
        description="Path to Phi-3 GGUF file; required if enable_slm is True.",
    )
    dashboard_host: str = Field(
        default="0.0.0.0",
        description="Dashboard bind host (0.0.0.0 for LAN).",
    )
    dashboard_port: int = Field(default=8080, description="Dashboard port.")
    stream_port: int = Field(
        default=8889,
        description="Port for live MJPEG stream (served by vision pipeline).",
    )
    enable_audio: bool = Field(
        default=True,
        description="Speak detections to speakers (macOS 'say' TTS).",
    )
    audio_throttle_seconds: float = Field(
        default=5.0,
        description="Min seconds between spoken announcements.",
    )
