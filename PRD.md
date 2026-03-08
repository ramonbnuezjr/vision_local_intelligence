# Product Requirements Document — Vision Local Intelligence

Short and focused. Engineering rules live in `.cursor/rules/` and related docs.

## Problem Statement

Provide local-only, real-time object detection and activity logging using an on-device camera and YOLO, with optional natural-language event descriptions from Phi-3, stored and viewable entirely on your hardware—no cloud.

## Core User Flow

1. Camera captures frames; YOLO runs inference locally and detects objects/people; bounding boxes and labels are shown on a live video stream.
2. Events (timestamp, camera_id, detections, optional snapshot image) are created; optionally Phi-3 adds a short NL description; optionally TTS speaks detections to speakers.
3. Events are stored in a local SQLite database.
4. A simple web dashboard, reachable from the LAN, displays events (with images), a live camera view, and read-only access.

## Non-Goals

- Out of scope for this project; do not prioritize or design for these unless the PRD is updated:
  - Cloud deployment, sync, or third-party SaaS.
  - Authentication or multi-tenant support (dashboard is trusted LAN only in MVP).
  - Support for non-local or non-GGUF model runtimes (e.g. Ollama).

## Success Criteria

- Vision pipeline runs locally: camera → YOLO → events → optional Phi-3 → SQLite.
- Dashboard serves events from the DB over LAN; no data leaves the machine.
- All processing and storage are local; sovereign trust boundary preserved.
- Aligned with `.cursor/roadmap.md` (v0.1 MVP, then v0.2 hardening, v1.0 production-ready).
