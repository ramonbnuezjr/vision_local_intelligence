"""Domain events and event log."""

from src.events.domain import DetectionEvent
from src.events.repository import EventRepository

__all__ = ["DetectionEvent", "EventRepository"]
