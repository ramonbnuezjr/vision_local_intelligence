"""SQLAlchemy models for event storage."""

import json
from datetime import datetime
from typing import Any, List, Optional

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Declarative base for SQLAlchemy models."""


class EventModel(Base):
    """SQLite table for detection events.

    detections stored as JSON text; nl_description nullable.
    """

    __tablename__ = "events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    camera_id: Mapped[str] = mapped_column(String(64), nullable=False)
    detections: Mapped[str] = mapped_column(Text, nullable=False)  # JSON
    nl_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    image_path: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    def detections_list(self) -> List[Any]:
        """Parse detections JSON to list. Uses safe_load equivalent (json.loads)."""
        return json.loads(self.detections) if self.detections else []
