# Cursor Instructions — Vision Local Intelligence

## Project Overview

This repository is governed by the Cursor Project Bootstrap (v1.0). It is a Python-based project with a test-first, secure, and maintainable structure. The exact domain and features are defined in the PRD and roadmap; Cursor should align all work with those documents.

## Supported Features

- Standards-compliant Python (PEP 8, type hints, docstrings, Black, mypy)
- Security-hardened patterns (no eval/exec/pickle, env-based secrets, validated input)
- TDD workflow with ≥90% coverage target for core logic
- Local-first execution; no assumptions about cloud infrastructure unless stated in architecture or PRD

## Non-Goals

- Do not add features or integrations that contradict the PRD non-goals or roadmap
- Do not bypass security or standards rules
- Do not expose stack traces or secrets to users

## Key Dependencies

Dependencies are documented in the project’s dependency files (e.g. `requirements.txt`, `pyproject.toml`). Use only pinned versions where specified; flag unpinned or vulnerable dependencies.

## How Cursor Should Behave in This Repo

1. **Always read** before changing behavior or design:
   - `.cursor/instructions.md` (this file)
   - `.cursor/architecture.md`
   - `.cursor/roadmap.md`
   - `.cursor/rules/standards.mdc`, `security.mdc`, `workflow.mdc`

2. **Follow TDD** for core logic: write tests first, then implementation.

3. **Audit** every suggested change for:
   - PEP 8 and type hints (standards.mdc)
   - No forbidden constructs, safe secrets and input (security.mdc)
   - Changelog/activity log updates and roadmap alignment (workflow.mdc)

4. **Refuse or correct** work that violates these instructions or the rules.

5. **Keep** implementation local-first unless the architecture or PRD explicitly introduce cloud or external services.
