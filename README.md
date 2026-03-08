# Vision Local Intelligence

Local-only vision pipeline: camera → YOLO (object detection) → events → optional Phi-3 descriptions → SQLite. View events and **live video** on a LAN dashboard. No cloud; all data stays on your machine.

## Features

- **Real-time object detection** — YOLO (YOLOv8) runs on camera frames; bounding boxes and labels on the live stream.
- **Event logging** — Detections saved to SQLite with optional per-event snapshot images.
- **Live MJPEG stream** — See the camera feed with overlaid detections in the dashboard (when the vision pipeline is running).
- **Optional Phi-3** — Natural-language event descriptions via llama.cpp (GGUF); disable with `ENABLE_SLM=false`.
- **Optional audio (TTS)** — macOS `say` speaks detections to speakers (e.g. “Person and cell phone detected”), throttled.
- **LAN dashboard** — Read-only web UI: event list, snapshots, and live view.

## Run Locally

### Install dependencies

```bash
pip install -r requirements.txt
```

Or editable with dev tools: `pip install -e ".[dev]"`.

For Phi-3 on Mac M2 (optional): `CMAKE_ARGS="-DGGML_METAL=on" pip install llama-cpp-python`

### Run with Logitech Brio (or any USB camera)

1. **Check that the camera is detected** (Brio is often index 0 on Mac):

   ```bash
   python scripts/check_camera.py
   ```

2. **Run the vision pipeline** (camera, YOLO, events, live stream, optional audio):

   From the project root:

   ```bash
   PYTHONPATH=. CAMERA_ID=brio ENABLE_SLM=false python3 -m src.capture.run
   ```

   If the Brio is on a different index:

   ```bash
   PYTHONPATH=. CAMERA_INDEX=1 CAMERA_ID=brio ENABLE_SLM=false python3 -m src.capture.run
   ```

   Events go to `./data/events.db`; snapshots to `./data/snapshots/`. Stop with Ctrl+C.

3. **Start the dashboard** in another terminal (from project root):

   ```bash
   PYTHONPATH=. python3 -m src.dashboard.run
   ```

   Or on a specific port:

   ```bash
   DASHBOARD_PORT=8888 PYTHONPATH=. python3 -m src.dashboard.run
   ```

4. **Open the dashboard in a browser** — Use the URL printed at startup, e.g.:

   - **http://localhost:8080** (default port)
   - **http://localhost:8888** (if you set `DASHBOARD_PORT=8888`)
   - From another device on LAN: **http://&lt;your-Mac-IP&gt;:8080**

   Use **http** (not https). The “Live view” section shows the camera feed with bounding boxes when the vision pipeline is running.

### Vision pipeline (with optional Phi-3)

```bash
PYTHONPATH=. python3 -m src.capture.run
```

Processes every 10th frame for event logging; YOLO runs every frame for the live stream. If `ENABLE_SLM=true` and `LLAMA_MODEL_PATH` is set, Phi-3 adds short descriptions to events.

## Run Tests

From project root (with `PYTHONPATH=.` or after `pip install -e .`):

```bash
pytest
```

With coverage:

```bash
pytest --cov=src --cov-report=term-missing
```

## Environment Variables

Configure via environment or a `.env` file (never commit `.env`). All config uses Pydantic Settings.

| Variable | Default | Description |
|----------|---------|-------------|
| `DB_PATH` | `./data/events.db` | SQLite database path |
| `CAMERA_INDEX` | `0` | OpenCV camera device index |
| `CAMERA_ID` | `default` | Label for this camera in events (e.g. `brio`) |
| `YOLO_MODEL` | `yolov8n.pt` | YOLO model name or path |
| `ENABLE_SLM` | `true` | Use Phi-3 for event descriptions |
| `LLAMA_MODEL_PATH` | — | Path to Phi-3 GGUF file (required if `ENABLE_SLM=true`) |
| `DASHBOARD_HOST` | `0.0.0.0` | Bind host for dashboard (0.0.0.0 for LAN) |
| `DASHBOARD_PORT` | `8080` | Dashboard port |
| `STREAM_PORT` | `8889` | Port for live MJPEG stream (served by vision pipeline) |
| `ENABLE_AUDIO` | `true` | Speak detections via macOS `say` (TTS) |
| `AUDIO_THROTTLE_SECONDS` | `5.0` | Min seconds between spoken announcements |

Mac Mini M2 8GB: use a quantized Phi-3 GGUF (e.g. Q4_K_M). See `.cursorignore` for patterns that exclude `.env` and secrets.

---

## Troubleshooting: Failures and Fixes

This section records known failures and what was done to correct them.

### 1. Dashboard: “Site can’t be reached” / “Connection failed”

**Symptom:** Chrome (or another browser) shows the site can’t be reached even though the dashboard process is running.

**Causes and fixes:**

- **Wrong port** — The dashboard prints the URL at startup, e.g. `Dashboard: http://localhost:8888`. Open **exactly** that URL. If you set `DASHBOARD_PORT=8888`, use **http://localhost:8888**, not 8080.
- **Using https** — The app does not serve TLS. Use **http://** (not https://).
- **Wrong host from another device** — From another machine on the LAN, use your Mac’s IP and the dashboard port, e.g. **http://192.168.1.x:8888**. Find the IP in System Settings → Network (or `ifconfig` in Terminal).

**Prevention:** The dashboard startup message was updated to print the exact URL; use it as-is.

---

### 2. `UnboundLocalError: local variable '_last_spoke_at' referenced before assignment` (TTS)

**Symptom:** Vision pipeline crashes in `src/audio/tts.py` when audio is enabled and the first detection is announced.

**Cause:** In `speak_detections`, the variable `_last_spoke_at` was assigned inside the function, so Python treated it as a local name. The earlier read (`now - _last_spoke_at`) then referred to a local that had not been assigned yet.

**Fix:** Declare the module-level variable as global at the top of the function: `global _last_spoke_at`. The read and write now correctly use the shared module-level state.

**File:** `src/audio/tts.py`.

---

### 3. `TypeError: unsupported operand type(s) for |: 'type' and 'NoneType'` (Python 3.9)

**Symptom:** Import or run fails in `src/events/models.py` with the above TypeError on the line defining `nl_description`.

**Cause:** The syntax `str | None` for type hints requires Python 3.10+. On Python 3.9, the `|` union operator is not supported for types.

**Fix:** Use `Optional[str]` from `typing` instead of `str | None` for the `nl_description` column (and any similar annotations). Add `Optional` to the imports in that file.

**File:** `src/events/models.py`.

---

### 4. Editable install fails (`pip install -e ".[dev]"`)

**Symptom:** `File "setup.py" or "setup.cfg" not found` or “editable mode currently requires a setuptools-based build” when running `pip install -e ".[dev]"`.

**Cause:** Older pip or a build backend that does not support editable installs from `pyproject.toml` alone.

**Fix:** Use a plain install from `requirements.txt` and run the app with `PYTHONPATH=.` so the `src` package is importable:

- `pip install -r requirements.txt`
- `PYTHONPATH=. python3 -m src.capture.run`
- `PYTHONPATH=. python3 -m src.dashboard.run`

Alternatively, upgrade pip and ensure setuptools is up to date, then retry editable install.

---

### 5. Live view shows “unavailable” or no video

**Symptom:** Dashboard “Live view” section is empty or says “Live view unavailable (start the vision pipeline).”

**Cause:** The live stream is served by the **vision pipeline** process (same process that holds the camera), not by the dashboard. If only the dashboard is running, there is no stream.

**Fix:** Start the vision pipeline in a separate terminal (`PYTHONPATH=. ... python3 -m src.capture.run`). Keep it running while viewing the dashboard. The stream is on `STREAM_PORT` (default 8889); the dashboard embeds it using the same host as the page and this port.

---

### 6. No audio from speakers

**Symptom:** TTS is enabled but nothing is heard on the 3.5mm (or default) speakers.

**Checks:**

- **macOS `say`** — TTS uses the system `say` command. In Terminal, run `say "hello"`; if you hear nothing, fix system audio or default output device first.
- **Throttling** — Announcements are throttled (default 5 seconds). Wait for the next event with detections after the throttle window.
- **Disable and re-enable** — Set `ENABLE_AUDIO=false` to turn off, or `ENABLE_AUDIO=true` and restart the pipeline to turn on.

---

If you hit a new failure not listed here, add it to this section and the fix so others can benefit.

---

## Other documentation

- **[.cursor/changelog.md](.cursor/changelog.md)** — Version history (features and fixes).
- **[.cursor/activity_log.md](.cursor/activity_log.md)** — Session log (what was built and what was corrected).
- **[.cursor/architecture.md](.cursor/architecture.md)** — High-level components and data flow.
- **[PRD.md](PRD.md)** — Problem statement, user flow, non-goals, success criteria.
