"""Frame provider abstraction and OpenCV implementation."""

from abc import ABC, abstractmethod
from typing import Any, Optional

import cv2
import numpy as np


class FrameProvider(ABC):
    """Abstract interface for providing video frames."""

    @abstractmethod
    def read(self) -> tuple[bool, Optional[Any]]:
        """Read next frame.

        Returns:
            (success, frame). Frame is numpy array or None on failure.
        """
        pass

    @abstractmethod
    def release(self) -> None:
        """Release camera/resources."""
        pass


class OpenCVFrameProvider(FrameProvider):
    """Provide frames from default or configured camera via OpenCV."""

    def __init__(self, camera_index: int = 0) -> None:
        """Open camera by index.

        Args:
            camera_index: OpenCV device index (e.g. 0 for default).
        """
        self._camera_index = camera_index
        self._cap: Optional[cv2.VideoCapture] = None

    def read(self) -> tuple[bool, Optional[np.ndarray]]:
        """Read next frame from camera.

        Returns:
            (True, frame) on success, (False, None) on failure.
        """
        if self._cap is None:
            self._cap = cv2.VideoCapture(self._camera_index)
        if not self._cap.isOpened():
            return False, None
        ret, frame = self._cap.read()
        if not ret or frame is None:
            return False, None
        return True, frame

    def release(self) -> None:
        """Release OpenCV capture."""
        if self._cap is not None:
            self._cap.release()
            self._cap = None
