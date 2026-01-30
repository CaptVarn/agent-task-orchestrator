from __future__ import annotations

from .core import ToolResult


def run(command: str) -> ToolResult:
    """
    Stubbed shell tool. Intentionally does NOT execute anything.
    This demonstrates how an agent would call a tool, while staying safe/offline.
    """
    return ToolResult(
        ok=True,
        output=f"(stub) Would run: {command}",
        meta={"command": command, "executed": False},
    )

