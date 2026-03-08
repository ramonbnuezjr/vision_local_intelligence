# Roadmap — Vision Local Intelligence

Scope is kept realistic and minimal. Milestones are ordered; do not skip or conflate without updating this document.

## v0.1 — MVP

- YOLO + SQLite + dashboard + Phi-3 for event descriptions (single SLM, Phi-3 only).
- Core user flow implemented and runnable locally (camera → detection → events → optional NL → DB → LAN dashboard).
- Basic tests in place for critical paths.
- No production hardening or polish required.
- Target: Mac Mini M2 8GB; use quantized Phi-3 GGUF; single-SLM only.

## v0.2 — Hardening / Cleanup

- Test coverage raised toward ≥90% for core logic.
- Security and standards audit (rules compliance).
- Dependency pinning and vulnerability review.
- Changelog and activity log kept up to date.
- Refactors and tech debt addressed as needed.

## v1.0 — Production-Ready

- All MVP and hardening goals met.
- Documentation sufficient for run, test, and configure (see README).
- No known violations of security or standards rules.
- Roadmap and PRD success criteria satisfied (or explicitly updated).

---

New features or integrations must be checked against this roadmap; scope that conflicts with or bypasses these milestones requires explicit agreement and document update.
