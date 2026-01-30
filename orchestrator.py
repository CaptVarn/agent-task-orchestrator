#!/usr/bin/env python3
"""
agent-task-orchestrator (v1)

A deterministic, offline "agent loop" that:
- Plans a task into steps
- Executes steps via tools
- Retries failures
- Logs a structured run record to JSON

No external dependencies. Tooling is stubbed where appropriate (shell/search).
"""

from __future__ import annotations

import argparse
import json
import os
import time
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from tools.core import ToolResult
from tools import files
from tools import shell_stub
from tools import search_stub


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class Step:
    id: str
    tool: str
    action: str
    args: Dict[str, Any]
    retries: int = 1


@dataclass
class StepLog:
    step_id: str
    tool: str
    action: str
    args: Dict[str, Any]
    attempt: int
    ok: bool
    output_preview: Optional[str]
    error: Optional[str]
    started_at_utc: str
    finished_at_utc: str


def plan(task: str) -> List[Step]:
    """
    Very simple rule-based planner.
    This is intentionally deterministic (no LLM required).
    """
    t = task.lower().strip()

    steps: List[Step] = []

    # Example: create a README + a notes file
    if "project" in t and ("readme" in t or "documentation" in t):
        steps.append(
            Step(
                id="s1",
                tool="files",
                action="write_text",
                args={"path": "runs/README_generated.md", "content": "# Notes\n\nGenerated notes placeholder.\n", "overwrite": True},
            )
        )
        steps.append(
            Step(
                id="s2",
                tool="search",
                action="search",
                args={"query": "best practices writing README for github repo"},
            )
        )
        steps.append(
            Step(
                id="s3",
                tool="files",
                action="write_text",
                args={"path": "runs/research_snippets.txt", "content": "(placeholder) store snippets here\n", "overwrite": True},
            )
        )
        return steps

    # Default plan: write the task into a run note + show stubbed shell command
    steps.append(
        Step(
            id="s1",
            tool="files",
            action="write_text",
            args={"path": "runs/task_note.txt", "content": f"Task received:\n{task}\n", "overwrite": True},
        )
    )
    steps.append(
        Step(
            id="s2",
            tool="shell",
            action="run",
            args={"command": "echo 'hello from orchestrator'"},
        )
    )
    return steps


def call_tool(step: Step) -> ToolResult:
    if step.tool == "files":
        if step.action == "write_text":
            return files.write_text(**step.args)
        if step.action == "read_text":
            return files.read_text(**step.args)
        if step.action == "list_dir":
            return files.list_dir(**step.args)
        return ToolResult(ok=False, error=f"Unknown files action: {step.action}")

    if step.tool == "shell":
        if step.action == "run":
            return shell_stub.run(**step.args)
        return ToolResult(ok=False, error=f"Unknown shell action: {step.action}")

    if step.tool == "search":
        if step.action == "search":
            return search_stub.search(**step.args)
        return ToolResult(ok=False, error=f"Unknown search action: {step.action}")

    return ToolResult(ok=False, error=f"Unknown tool: {step.tool}")


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def run_steps(task: str, steps: List[Step]) -> Dict[str, Any]:
    logs: List[StepLog] = []
    any_failed = False

    for step in steps:
        for attempt in range(1, step.retries + 2):  # retries=1 => attempts 1..2
            started = utc_now_iso()
            res = call_tool(step)
            finished = utc_now_iso()

            preview = None
            if res.output is not None:
                preview = res.output[:200]

            logs.append(
                StepLog(
                    step_id=step.id,
                    tool=step.tool,
                    action=step.action,
                    args=step.args,
                    attempt=attempt,
                    ok=res.ok,
                    output_preview=preview,
                    error=res.error,
                    started_at_utc=started,
                    finished_at_utc=finished,
                )
            )

            if res.ok:
                break
            if attempt >= (step.retries + 1):
                any_failed = True

    return {
        "meta": {"task": task, "generated_at_utc": utc_now_iso(), "step_count": len(steps)},
        "failed": any_failed,
        "steps": [asdict(s) for s in steps],
        "logs": [asdict(l) for l in logs],
    }


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Deterministic Agent Task Orchestrator (offline)")
    p.add_argument("--task", required=True, help="Task instruction for the orchestrator")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    ensure_dir("runs")

    steps = plan(args.task)
    report = run_steps(args.task, steps)

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    path = os.path.join("runs", f"run_{stamp}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"Task: {args.task}")
    print(f"Steps: {len(steps)} | Failed: {report['failed']}")
    print(f"Wrote: {path}")

    return 1 if report["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())

