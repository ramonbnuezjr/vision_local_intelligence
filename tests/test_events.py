"""Tests for event domain and repository."""

from datetime import datetime

import pytest

from src.events.domain import DetectionEvent
from src.events.repository import EventRepository


def test_add_and_get(event_repository: EventRepository) -> None:
    """Adding an event persists it and get_by_id returns it."""
    event = DetectionEvent(
        timestamp=datetime.utcnow(),
        camera_id="test",
        detections=[{"class": "person", "confidence": 0.9}],
        nl_description="Person in frame.",
    )
    added = event_repository.add(event)
    assert added.id is not None
    assert added.created_at is not None
    fetched = event_repository.get_by_id(added.id)
    assert fetched is not None
    assert fetched.camera_id == "test"
    assert fetched.nl_description == "Person in frame."
    assert len(fetched.detections) == 1
    assert fetched.detections[0]["class"] == "person"


def test_list_events(event_repository: EventRepository) -> None:
    """list_events returns events newest first with optional filters."""
    for i in range(5):
        event_repository.add(
            DetectionEvent(
                timestamp=datetime.utcnow(),
                camera_id="cam1",
                detections=[],
            )
        )
    events = event_repository.list_events(limit=2, offset=0)
    assert len(events) == 2
    events_all = event_repository.list_events(limit=10)
    assert len(events_all) == 5
    filtered = event_repository.list_events(camera_id="nonexistent")
    assert len(filtered) == 0
