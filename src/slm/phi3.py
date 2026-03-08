"""Phi-3 via llama.cpp for natural-language event descriptions."""

import logging
from pathlib import Path
from typing import Any, List

from src.slm.adapter import SLMAdapter

logger = logging.getLogger(__name__)

FALLBACK_DESCRIPTION = "Objects detected (description unavailable)."


def _format_detections(detections: List[Any]) -> str:
    """Format detection dicts into a short text for the prompt."""
    parts = []
    for d in detections[:20]:
        cls_name = d.get("class", "object")
        conf = d.get("confidence", 0)
        parts.append(f"{cls_name} ({conf:.0%})")
    return "; ".join(parts) if parts else "no objects"


class Phi3Adapter(SLMAdapter):
    """Generate one-line event descriptions using Phi-3 GGUF via llama.cpp."""

    def __init__(
        self,
        model_path: Path,
        n_ctx: int = 512,
        n_gpu_layers: int = -1,
        max_tokens: int = 64,
    ) -> None:
        """Load Phi-3 GGUF once.

        Args:
            model_path: Path to GGUF file.
            n_ctx: Context window size.
            n_gpu_layers: -1 for full GPU offload (Metal on Mac).
            max_tokens: Max tokens for description.
        """
        try:
            from llama_cpp import Llama
        except ImportError:
            raise RuntimeError(
                "llama-cpp-python is not installed; cannot use Phi3Adapter"
            )
        self._model_path = Path(model_path)
        self._max_tokens = max_tokens
        self._llm = Llama(
            model_path=str(self._model_path),
            n_ctx=n_ctx,
            n_gpu_layers=n_gpu_layers,
            verbose=False,
        )

    def generate_description(
        self, detections: List[Any], context: str = ""
    ) -> str:
        """Produce a one-line natural-language description of the detections.

        Args:
            detections: List of detection dicts (class, bbox, confidence).
            context: Optional context string (e.g. camera label).

        Returns:
            Short description; fallback string on failure (no stack trace).
        """
        try:
            det_text = _format_detections(detections)
            prompt = (
                "In one short sentence, describe what is visible from these "
                "object detections. Only output the sentence, no preamble.\n"
                f"Detections: {det_text}\n"
            )
            if context:
                prompt = f"Context: {context}\n{prompt}"
            out = self._llm(
                prompt,
                max_tokens=self._max_tokens,
                stop=["\n", "Context:", "Detections:"],
                echo=False,
            )
            if not out or "choices" not in out or not out["choices"]:
                return FALLBACK_DESCRIPTION
            text = out["choices"][0].get("text", "").strip()
            return text if text else FALLBACK_DESCRIPTION
        except Exception as e:
            logger.warning("Phi-3 description failed: %s", e)
            return FALLBACK_DESCRIPTION
