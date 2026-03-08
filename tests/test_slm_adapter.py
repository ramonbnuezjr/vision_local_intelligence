"""Tests for SLM adapter (mock)."""

from src.slm.adapter import SLMAdapter


class MockSLMAdapter(SLMAdapter):
    """Mock adapter for tests."""

    def generate_description(
        self, detections: list, context: str = ""
    ) -> str:
        """Return a fixed description."""
        count = len(detections) if detections else 0
        return f"Mock: {count} object(s) detected."


def test_mock_adapter_generate_description() -> None:
    """Mock adapter returns a string from detections."""
    adapter = MockSLMAdapter()
    out = adapter.generate_description(
        [{"class": "person", "confidence": 0.9}],
        context="",
    )
    assert "Mock:" in out
    assert "1" in out
