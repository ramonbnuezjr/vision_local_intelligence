"""Vision pipeline entrypoint: capture -> YOLO -> events -> optional Phi-3 -> DB."""

import logging
import threading
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

import cv2

from src.audio.tts import speak_detections
from src.capture.stream_server import run_stream_server, update_latest_frame
from src.config import Settings
from src.events.domain import DetectionEvent
from src.events.repository import EventRepository

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(__name__)


def run_vision_loop(
    settings: Settings,
    frame_provider: "Optional[object]" = None,
    detector: "Optional[object]" = None,
    repository: "Optional[EventRepository]" = None,
    slm_adapter: "Optional[object]" = None,
    every_n_frames: int = 10,
) -> None:
    """Run capture loop: read frames, detect, log events, optional NL.

    Args:
        settings: Application config.
        frame_provider: FrameProvider impl; created from settings if None.
        detector: YOLO detector; created from settings if None.
        repository: Event repository; created from settings if None.
        slm_adapter: Optional SLMAdapter for descriptions; used if enable_slm.
        every_n_frames: Process every N-th frame to reduce load.
    """
    from src.capture.provider import OpenCVFrameProvider
    from src.inference.detector import YOLODetector, draw_detections

    if frame_provider is None:
        frame_provider = OpenCVFrameProvider(settings.camera_index)
    if detector is None:
        detector = YOLODetector(settings.yolo_model)
    if repository is None:
        repository = EventRepository(settings.db_path)
    use_slm = settings.enable_slm and slm_adapter is not None
    use_audio = settings.enable_audio

    stream_thread = threading.Thread(
        target=run_stream_server,
        args=("0.0.0.0", settings.stream_port),
        daemon=True,
    )
    stream_thread.start()

    frame_count = 0
    try:
        while True:
            ok, frame = frame_provider.read()
            if not ok or frame is None:
                logger.warning("Frame read failed")
                continue
            detections = detector.detect(frame)
            stream_frame = draw_detections(frame, detections)
            update_latest_frame(stream_frame)
            frame_count += 1
            if frame_count % every_n_frames != 0:
                continue
            detections_dict = [d.to_dict() for d in detections]
            event = DetectionEvent(
                timestamp=datetime.utcnow(),
                camera_id=settings.camera_id,
                detections=detections_dict,
            )
            if use_slm and detections_dict:
                try:
                    desc = slm_adapter.generate_description(
                        detections_dict, context=""
                    )
                    event.nl_description = desc
                except Exception as e:
                    logger.exception("SLM description failed: %s", e)
                    event.nl_description = None
            repository.add(event)
            snapshots_dir = settings.db_path.parent / "snapshots"
            snapshots_dir.mkdir(parents=True, exist_ok=True)
            snapshot_name = f"{event.id}.jpg"
            snapshot_path = snapshots_dir / snapshot_name
            try:
                cv2.imwrite(str(snapshot_path), frame)
                repository.set_image_path(
                    event.id,
                    f"snapshots/{snapshot_name}",
                )
            except Exception as e:
                logger.warning("Could not save snapshot: %s", e)
            if use_audio and detections_dict:
                speak_detections(
                    detections_dict,
                    throttle_seconds=settings.audio_throttle_seconds,
                )
            logger.info(
                "Event logged: %d detections",
                len(detections_dict),
                extra={"detections": len(detections_dict)},
            )
    except KeyboardInterrupt:
        logger.info("Stopping vision loop")
    finally:
        frame_provider.release()


def main() -> None:
    """Entrypoint: load config, optional Phi-3, run vision loop."""
    settings = Settings()
    slm: Optional[object] = None
    if settings.enable_slm and settings.llama_model_path is not None:
        from src.slm.phi3 import Phi3Adapter
        slm = Phi3Adapter(settings.llama_model_path)
    run_vision_loop(settings, slm_adapter=slm)


if __name__ == "__main__":
    main()
