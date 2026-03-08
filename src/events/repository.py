"""Event repository: persist and query detection events."""

import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import Session, sessionmaker

from src.events.domain import DetectionEvent
from src.events.models import Base, EventModel


class EventRepository:
    """Persist and query detection events in SQLite.

    Core logic depends on this interface; tests can use in-memory DB or fakes.
    """

    def __init__(self, db_path: Path) -> None:
        """Create repository and ensure DB/table exist.

        Args:
            db_path: Path to SQLite file.
        """
        db_path = Path(db_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self._engine = create_engine(
            f"sqlite:///{db_path}",
            connect_args={"check_same_thread": False},
        )
        Base.metadata.create_all(self._engine)
        try:
            with self._engine.connect() as conn:
                conn.execute(text(
                    "ALTER TABLE events ADD COLUMN image_path TEXT"
                ))
                conn.commit()
        except Exception:
            pass
        self._session_factory = sessionmaker(
            self._engine, autocommit=False, autoflush=False
        )

    def add(self, event: DetectionEvent) -> DetectionEvent:
        """Persist one event; set id and created_at on the instance.

        Args:
            event: Event to save.

        Returns:
            The same event with id and created_at set.
        """
        now = datetime.utcnow()
        detections_json = json.dumps(event.detections)
        model = EventModel(
            timestamp=event.timestamp,
            camera_id=event.camera_id,
            detections=detections_json,
            nl_description=event.nl_description,
            image_path=event.image_path,
            created_at=now,
        )
        with self._session_factory() as session:
            session.add(model)
            session.commit()
            session.refresh(model)
        event.id = model.id
        event.created_at = model.created_at
        return event

    def set_image_path(self, event_id: int, image_path: str) -> None:
        """Set the snapshot image path for an event.

        Args:
            event_id: Event primary key.
            image_path: Relative path to the image file.
        """
        with self._session_factory() as session:
            stmt = select(EventModel).where(EventModel.id == event_id)
            model = session.scalar(stmt)
            if model is not None:
                model.image_path = image_path
                session.commit()

    def get_by_id(self, event_id: int) -> Optional[DetectionEvent]:
        """Fetch one event by id.

        Args:
            event_id: Primary key.

        Returns:
            DetectionEvent or None if not found.
        """
        with self._session_factory() as session:
            stmt = select(EventModel).where(EventModel.id == event_id)
            model = session.scalar(stmt)
        if model is None:
            return None
        return self._model_to_event(model)

    def list_events(
        self,
        limit: int = 100,
        offset: int = 0,
        camera_id: Optional[str] = None,
        since: Optional[datetime] = None,
    ) -> List[DetectionEvent]:
        """List events with optional filters; newest first.

        Args:
            limit: Max number of events.
            offset: Skip this many.
            camera_id: Filter by camera (optional).
            since: Filter events on or after this time (optional).

        Returns:
            List of DetectionEvent.
        """
        with self._session_factory() as session:
            stmt = select(EventModel).order_by(EventModel.timestamp.desc())
            if camera_id is not None:
                stmt = stmt.where(EventModel.camera_id == camera_id)
            if since is not None:
                stmt = stmt.where(EventModel.timestamp >= since)
            stmt = stmt.limit(limit).offset(offset)
            rows = session.scalars(stmt).all()
        return [self._model_to_event(m) for m in rows]

    def _model_to_event(self, model: EventModel) -> DetectionEvent:
        """Map ORM model to domain event."""
        return DetectionEvent(
            id=model.id,
            timestamp=model.timestamp,
            camera_id=model.camera_id,
            detections=model.detections_list(),
            nl_description=model.nl_description,
            image_path=getattr(model, "image_path", None),
            created_at=model.created_at,
        )
