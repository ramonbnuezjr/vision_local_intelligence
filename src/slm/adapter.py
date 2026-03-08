"""SLM adapter interface for natural-language event descriptions."""

from abc import ABC, abstractmethod
from typing import Any, List


class SLMAdapter(ABC):
    """Abstract interface: generate short description from detections."""

    @abstractmethod
    def generate_description(
        self, detections: List[Any], context: str = ""
    ) -> str:
        """Produce a one-line natural-language description of the detections.

        Args:
            detections: List of detection dicts (class, bbox, confidence).
            context: Optional context string (e.g. camera label).

        Returns:
            Short description string; never empty on success.
        """
        pass
