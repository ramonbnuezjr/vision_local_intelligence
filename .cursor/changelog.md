# Changelog

## v0.0.2 — 2026-03-07

### Added

- Live MJPEG stream from vision pipeline (port 8889 by default); dashboard “Live view” section.
- Per-event snapshot images stored under `data/snapshots/` and shown in dashboard event cards.
- YOLO bounding boxes and labels drawn on the live stream; configurable font scale and thickness.
- Optional audio (TTS): macOS `say` speaks detections to speakers; configurable throttle (default 5 s).
- Config: `stream_port`, `enable_audio`, `audio_throttle_seconds`, `camera_id`.
- Camera check script: `scripts/check_camera.py`.
- Dashboard startup message prints exact URL (host and port).

### Fixed

- **UnboundLocalError in TTS** — `_last_spoke_at` in `src/audio/tts.py` was treated as local; added `global _last_spoke_at` so throttle state is shared correctly.
- **Python 3.9 compatibility** — Replaced `str | None` with `Optional[str]` in `src/events/models.py` for `nl_description` and `image_path` so the project runs on Python 3.9.

### Changed

- Vision pipeline runs YOLO every frame for the live stream; event logging still every Nth frame.
- README: full env table, run instructions with `PYTHONPATH=.`, and Troubleshooting section documenting failures and fixes.

---

## v0.0.1

- Control skeleton initialized (Cursor Project Bootstrap).
