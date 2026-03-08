"""Text-to-speech for detection announcements (macOS 'say')."""

import logging
import subprocess
import threading
import time
from typing import Any, List

logger = logging.getLogger(__name__)

_last_spoke_at: float = 0.0
_lock = threading.Lock()


def speak_detections(
    detections: List[Any],
    throttle_seconds: float = 5.0,
) -> None:
    """Speak a short phrase for the detections (non-blocking, throttled).

    Uses macOS 'say' command. Runs in a background thread so the vision
    loop does not stall.

    Args:
        detections: List of detection dicts with 'class' key.
        throttle_seconds: Do not speak again within this many seconds.
    """
    global _last_spoke_at
    if not detections:
        return
    classes = []
    seen = set()
    for d in detections:
        c = d.get("class", "object")
        if c not in seen:
            seen.add(c)
            classes.append(c)
    if not classes:
        return

    now = time.monotonic()
    with _lock:
        if now - _last_spoke_at < throttle_seconds:
            return
        _last_spoke_at = now

    if len(classes) == 1:
        text = f"{classes[0]} detected."
    else:
        text = " and ".join(classes) + " detected."

    def _run_say() -> None:
        try:
            subprocess.run(
                ["say", text],
                capture_output=True,
                timeout=30,
                check=False,
            )
        except (FileNotFoundError, subprocess.TimeoutExpired) as e:
            logger.debug("TTS skipped: %s", e)

    threading.Thread(target=_run_say, daemon=True).start()
