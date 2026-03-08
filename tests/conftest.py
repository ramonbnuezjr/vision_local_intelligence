"""Pytest fixtures."""

import tempfile
from pathlib import Path

import pytest

from src.config import Settings
from src.events.repository import EventRepository


@pytest.fixture
def temp_db_path() -> Path:
    """Temporary SQLite path for tests."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        return Path(f.name)


@pytest.fixture
def event_repository(temp_db_path: Path) -> EventRepository:
    """Event repository backed by temporary DB."""
    return EventRepository(temp_db_path)


@pytest.fixture
def settings_with_slm_disabled() -> Settings:
    """Settings with SLM disabled for tests that don't need Phi-3."""
    return Settings(enable_slm=False)
