"""FastAPI app: read-only events API for LAN dashboard."""

from datetime import datetime
from pathlib import Path
from typing import Any, List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from src.config import Settings
from src.events.repository import EventRepository


class EventResponse(BaseModel):
    """Event as returned by the API."""

    id: int
    timestamp: datetime
    camera_id: str
    detections: List[Any]
    nl_description: Optional[str] = None
    image_path: Optional[str] = None
    created_at: datetime


class EventListResponse(BaseModel):
    """Paginated list of events."""

    events: List[EventResponse]
    limit: int
    offset: int


def create_app(settings: Optional[Settings] = None) -> FastAPI:
    """Create FastAPI app; reads from SQLite. LAN-only, no auth in MVP."""
    settings = settings or Settings()
    repo = EventRepository(settings.db_path)
    app = FastAPI(title="Vision Local Intelligence Dashboard")

    @app.get("/events", response_model=EventListResponse)
    def list_events(
        limit: int = Query(100, ge=1, le=500),
        offset: int = Query(0, ge=0),
        camera_id: Optional[str] = Query(None),
        since: Optional[datetime] = Query(None),
    ) -> EventListResponse:
        """List events with optional filters; newest first."""
        events = repo.list_events(
            limit=limit,
            offset=offset,
            camera_id=camera_id,
            since=since,
        )
        return EventListResponse(
            events=[
                EventResponse(
                    id=e.id,
                    timestamp=e.timestamp,
                    camera_id=e.camera_id,
                    detections=e.detections,
                    nl_description=e.nl_description,
                    image_path=e.image_path,
                    created_at=e.created_at,
                )
                for e in events
            ],
            limit=limit,
            offset=offset,
        )

    @app.get("/events/{event_id}", response_model=EventResponse)
    def get_event(event_id: int) -> EventResponse:
        """Get one event by id."""
        e = repo.get_by_id(event_id)
        if e is None:
            raise HTTPException(status_code=404, detail="Event not found")
        return EventResponse(
            id=e.id,
            timestamp=e.timestamp,
            camera_id=e.camera_id,
            detections=e.detections,
            nl_description=e.nl_description,
            image_path=e.image_path,
            created_at=e.created_at,
        )

    @app.get("/events/{event_id}/image")
    def get_event_image(event_id: int) -> FileResponse:
        """Return the snapshot image for an event, or 404."""
        e = repo.get_by_id(event_id)
        if e is None or not e.image_path:
            raise HTTPException(status_code=404, detail="Image not found")
        full_path = settings.db_path.parent / e.image_path
        if not full_path.is_file():
            raise HTTPException(status_code=404, detail="Image not found")
        return FileResponse(
            full_path,
            media_type="image/jpeg",
        )

    @app.get("/", response_class=HTMLResponse)
    def index() -> HTMLResponse:
        """Serve dashboard HTML with stream port injected."""
        html = (Path(__file__).parent / "static" / "index.html").read_text()
        html = html.replace("__STREAM_PORT__", str(settings.stream_port))
        return HTMLResponse(html)

    static_dir = Path(__file__).parent / "static"
    if static_dir.exists():
        app.mount("/static", StaticFiles(directory=str(static_dir)), "static")

    return app
