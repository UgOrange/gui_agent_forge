# AGENT.md — Universal GUI Gateway

## Purpose
This directory contains a **model-agnostic MCP gateway** for mobile GUI automation. It exposes a stable tool surface to planners (Claude/Codex/etc.) and supports multiple GUI model adapters (GELab-Zero, Open‑AutoGLM, HTTP).

## Primary Goals
- Keep the MCP tool surface **stable** and **small**.
- Keep adapters **plug‑and‑play** with minimal coupling.
- Favor **soft-flow** execution: the planner decides loop/branch/recovery.
- Support **multi-model** usage without changing planner logic.
- Support long-running loops (auto-reply, gaming, content discovery) while keeping safety and control.

## Architectural Notes
- `server.py` is the MCP entrypoint.
- `adapters/` contains model-specific implementations.
- `device/` contains ADB operations.
- `state/` contains state collection (screenshot/notifications/UI XML).
- `utils/config.py` expands `${ENV}` placeholders in YAML.

## Product Vision (from project requirements)
- **Planner-first**: A strong planner (Claude/Codex) observes state, decides next steps, and corrects failures.
- **Soft loop**: The planner can loop indefinitely (auto-reply, matching, game actions, trend browsing).
- **Multi-model**: The gateway should let you switch GUI models per task (GELab, Open-AutoGLM, HTTP).
- **Not notification-only**: Some apps show messages only in the UI. The planner must rely on screenshots/UI XML when notifications are missing.
- **ADB Keyboard**: Text input must use ADB Keyboard to avoid flaky input methods.

## Conventions
- Use ASCII-only text unless the file already contains non-ASCII.
- Keep tool definitions generic; avoid model-specific parameters at the MCP layer.
- Adapters should raise `AdapterError` with actionable messages.
- Do not depend on GELab MCP; use internal execution loops instead.

## Planner Guidance
- Prefer **short tasks per call** (single app, single goal) to reduce model errors.
- Treat each step as: `observe -> plan -> act -> verify`.
- Use `get_state(detail_level=lite)` for fast polling; use `full` when you need UI XML.
- If a task returns `INFO_ACTION_NEEDS_REPLY`, the planner should decide the reply and call `continue_task`.
- When notifications are missing, rely on screenshots/UI XML to detect message updates.

## Adding a New Adapter
1) Implement `BaseAdapter` in `adapters/`.
2) Register type in `adapters/__init__.py`.
3) Document config in `config/default.yaml` and `README.md`.

## Safety and Control
- The planner should avoid irreversible actions (payments, irreversible deletes) unless explicitly confirmed by the user.
- For loops, include periodic checkpoints or manual overrides where possible.

## Testing
- No test harness provided yet. If adding tests, keep them lightweight.

## Non‑Goals
- No product UI or planner logic in this directory.
- No vendor lock‑in to a specific GUI model.
