"""Tests for dashboard API."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.config import Settings
from src.dashboard.app import create_app
from src.events.domain import DetectionEvent
from src.events.repository import EventRepository


@pytest.fixture
def repo_with_events(temp_db_path: Path) -> EventRepository:
    """Repository with one event for API tests."""
    from datetime import datetime
    repo = EventRepository(temp_db_path)
    repo.add(
        DetectionEvent(
            timestamp=datetime.utcnow(),
            camera_id="default",
            detections=[{"class": "person", "confidence": 0.95}],
            nl_description="Person detected.",
        )
    )
    return repo


def test_list_events_empty(temp_db_path: Path) -> None:
    """GET /events returns empty list when no events."""
    settings = Settings(db_path=temp_db_path)
    app = create_app(settings)
    client = TestClient(app)
    r = client.get("/events")
    assert r.status_code == 200
    data = r.json()
    assert data["events"] == []
    assert data["limit"] == 100


def test_list_events_with_data(
    temp_db_path: Path, repo_with_events: EventRepository
) -> None:
    """GET /events returns persisted events."""
    settings = Settings(db_path=temp_db_path)
    app = create_app(settings)
    client = TestClient(app)
    r = client.get("/events?limit=10")
    assert r.status_code == 200
    data = r.json()
    assert len(data["events"]) >= 1
    ev = data["events"][0]
    assert ev["camera_id"] == "default"
    assert ev["nl_description"] == "Person detected."


def test_get_event_404(temp_db_path: Path) -> None:
    """GET /events/999 returns 404 when not found."""
    settings = Settings(db_path=temp_db_path)
    app = create_app(settings)
    client = TestClient(app)
    r = client.get("/events/999")
    assert r.status_code == 404
