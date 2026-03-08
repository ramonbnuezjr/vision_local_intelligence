# Architecture — Vision Local Intelligence

## High-Level System Description

The system is a local-first application: camera frames are processed by YOLO locally, events are created and optionally enriched with Phi-3 descriptions, stored in SQLite, and exposed via a read-only LAN dashboard. No cloud or external runtime; single Phi-3 (via llama.cpp) for NL; 8GB Mac Mini M2 is the target.

## Component Separation

- **Capture:** Camera access; abstract frame provider, concrete OpenCV implementation.
- **Inference:** YOLO (e.g. YOLOv8-nano/small) for object detection; local only. Draws bounding boxes and labels on frames for the live stream.
- **Event log:** Domain events (DetectionEvent) and storage interface; core logic does not depend on SQL. Optional per-event snapshot image path.
- **Phi-3 service:** Adapter interface + single llama.cpp instance for natural-language descriptions (and optionally other tasks via prompts).
- **Live stream:** MJPEG HTTP server (in vision pipeline process) serving the latest frame with drawn detections; dashboard embeds it.
- **Audio (TTS):** Optional macOS `say` for speaking detections to speakers; throttled.
- **Dashboard:** Read-only LAN server (FastAPI) and static frontend; reads from DB, serves event images and embeds the live stream URL.

Boundaries: core/event logic depends on abstractions (frame provider, detector, repository, SLM adapter), not concrete I/O.

## Data Flow

```mermaid
flowchart LR
  subgraph Input
    Cam[Camera]
  end
  subgraph Pipeline
    YOLO[YOLO]
    Events[Event Creation]
    Phi3[Phi-3]
  end
  subgraph Storage
    DB[(SQLite)]
  end
  subgraph Output
    Dash[Dashboard]
  end
  Cam --> YOLO
  YOLO --> Events
  Events --> Phi3
  Phi3 --> DB
  Events --> DB
  DB --> Dash
```

Frames → YOLO → detections → event creation → (optional) Phi-3 description → persist; dashboard reads from DB.

## Single Phi-3 and 8GB Constraint

One language model only: Phi-3 (GGUF, via llama.cpp). No multi-SLM or swap logic. For Mac Mini M2 8GB: use a quantized Phi-3 (e.g. Q4_K_M); YOLO nano/small; keep memory footprint predictable. Future changes (e.g. larger models) must respect this constraint or document the tradeoff.

## Notes

- Local-first execution is the default; no remote or cloud component.
- New components must be reflected here and aligned with the roadmap.
