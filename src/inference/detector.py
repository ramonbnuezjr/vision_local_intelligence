"""YOLO-based object detection."""

from dataclasses import dataclass
from typing import Any, List

import cv2

from ultralytics import YOLO


@dataclass
class Detection:
    """Single detection: class name, bbox, confidence."""

    class_name: str
    bbox: tuple[float, float, float, float]  # x1, y1, x2, y2 or xywh
    confidence: float

    def to_dict(self) -> dict[str, Any]:
        """Serialize for storage/API."""
        return {
            "class": self.class_name,
            "bbox": list(self.bbox),
            "confidence": round(self.confidence, 4),
        }


class YOLODetector:
    """Run YOLO inference on frames; output list of Detection."""

    def __init__(self, model_path: str = "yolov8n.pt") -> None:
        """Load YOLO model once.

        Args:
            model_path: Model name (e.g. yolov8n.pt) or path to weights.
        """
        self._model = YOLO(model_path)

    def detect(self, frame: Any) -> List[Detection]:
        """Run detection on one frame.

        Args:
            frame: BGR image (numpy array, HWC).

        Returns:
            List of Detection (class, bbox, confidence).
        """
        results = self._model(frame, verbose=False)
        out: List[Detection] = []
        for r in results:
            if r.boxes is None:
                continue
            names = r.names or {}
            for box in r.boxes:
                cls_id = int(box.cls.item()) if box.cls is not None else 0
                class_name = names.get(cls_id, "unknown")
                xyxy = box.xyxy
                bbox = (
                    float(xyxy[0][0]),
                    float(xyxy[0][1]),
                    float(xyxy[0][2]),
                    float(xyxy[0][3]),
                )
                conf = float(box.conf.item()) if box.conf is not None else 0.0
                out.append(
                    Detection(class_name=class_name, bbox=bbox, confidence=conf)
                )
        return out


def draw_detections(frame: Any, detections: List[Detection]) -> Any:
    """Draw bounding boxes and labels on a BGR frame; returns a new frame.

    Args:
        frame: BGR image (numpy array).
        detections: List of Detection from YOLO.

    Returns:
        New frame with boxes and labels drawn (caller can overwrite).
    """
    out = frame.copy()
    font_scale = 1.2
    thickness = 2
    padding = 8
    for d in detections:
        x1, y1, x2, y2 = (int(d.bbox[i]) for i in range(4))
        label = f"{d.class_name} {d.confidence:.2f}"
        cv2.rectangle(out, (x1, y1), (x2, y2), (0, 255, 0), 2)
        (tw, th), _ = cv2.getTextSize(
            label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness
        )
        cv2.rectangle(
            out, (x1, y1 - th - padding), (x1 + tw, y1), (0, 255, 0), -1
        )
        cv2.putText(
            out, label, (x1, y1 - padding // 2),
            cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), thickness,
        )
    return out
