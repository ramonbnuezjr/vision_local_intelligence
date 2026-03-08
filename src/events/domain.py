"""Domain types for detection events."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any, List, Optional


@dataclass
class DetectionEvent:
    """A single detection event: timestamp, camera, detections, optional NL.

    Args:
        timestamp: When the event occurred.
        camera_id: Identifier for the camera/source.
        detections: List of detection dicts (class, bbox, confidence).
        nl_description: Optional natural-language description from Phi-3.
        id: Optional DB-assigned id after persist.
        created_at: Optional record creation time.
    """

    timestamp: datetime
    camera_id: str
    detections: List[Any]
    nl_description: Optional[str] = None
    image_path: Optional[str] = None
    id: Optional[int] = None
    created_at: Optional[datetime] = None
