# Activity Log

## 2026-03-07 — Documentation and failure/fix capture

- Updated **README.md**: features list (live stream, snapshots, bounding boxes, audio), full environment variable table, and a **Troubleshooting** section that documents:
  - Dashboard “site can’t be reached” / connection failed (wrong port, https vs http, LAN IP).
  - UnboundLocalError in TTS (`_last_spoke_at`); fix: `global _last_spoke_at` in `src/audio/tts.py`.
  - TypeError on `str | None` (Python 3.9); fix: `Optional[str]` in `src/events/models.py`.
  - Editable install failure; fix: `pip install -r requirements.txt` and `PYTHONPATH=.` for run commands.
  - Live view unavailable when only dashboard runs; fix: start vision pipeline for stream.
  - No audio from speakers; checks for `say`, throttle, and `ENABLE_AUDIO`.
- Updated **.cursor/changelog.md**: v0.0.2 entry with added features (live stream, snapshots, boxes, audio, config, scripts), fixes (TTS global, Python 3.9), and README changes.
- This activity log entry added to capture documentation session.

---

## 2026-03-07 — Audio (TTS) and TTS fix

- Added optional text-to-speech: macOS `say` speaks detections (e.g. “Person and cell phone detected”) to speakers; throttled (default 5 s). Config: `enable_audio`, `audio_throttle_seconds`.
- **Failure:** UnboundLocalError in `speak_detections` when first detection was announced. **Fix:** Declared `global _last_spoke_at` in `src/audio/tts.py` so the throttle variable is read/written at module scope.

---

## 2026-03-07 — Live stream and bounding boxes

- Added live MJPEG stream from vision pipeline (default port 8889); dashboard “Live view” section embeds stream. Stream shows camera feed with YOLO bounding boxes and labels; increased label font scale for readability.
- YOLO runs every frame for stream; event logging remains every Nth frame. Draw helper `draw_detections()` in `src/inference/detector.py`.

---

## 2026-03-07 — Event snapshots and dashboard images

- Per-event snapshot images: pipeline saves frame as JPEG under `data/snapshots/{id}.jpg` and stores path in DB. Dashboard serves `GET /events/{id}/image` and shows image in each event card.
- Schema: added `image_path` to events (domain, model, repository); one-time ALTER for existing DBs.

---

## 2026-03-07 — Dashboard and camera

- Confirmed camera (Logitech Brio) at index 0; added `CAMERA_ID` config and `scripts/check_camera.py`. Documented run with Brio and `ENABLE_SLM=false`. Fixed Python 3.9 compatibility (`Optional[str]` in events/models). Added `requirements.txt` and README run instructions with `PYTHONPATH=.`.

---

## 2026-01-24

- Project initialized via Master Cursor Bootstrap Prompt.
