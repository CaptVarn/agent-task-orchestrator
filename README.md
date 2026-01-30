# Agent Task Orchestrator (Offline)

A deterministic, offline “agent loop” that plans a task into steps, executes steps via tools, retries failures, and writes a structured JSON run log. Designed to demonstrate the mechanics behind agent systems (similar to tool-using coding agents) without requiring paid APIs.

## What This Demonstrates
- Agent-style orchestration (plan → execute → retry → log)
- Tool interface design (files, shell, search)
- Deterministic behavior (stable runs, CI-friendly exit codes)
- Structured run logging for debugging and audits

## Tech Stack
- Python 3 (stdlib only)

## Project Structure
- `orchestrator.py` — planner + execution loop + JSON run logs
- `tools/` — tool interfaces (files + safe stubs for shell/search)
- `examples/demo.py` — example entrypoint
- `runs/` — generated artifacts and run logs (ignored by git)

## Run
```bash
python3 orchestrator.py --task "Create documentation notes for this project README and collect best practices"

