from __future__ import annotations

from .core import ToolResult


def search(query: str) -> ToolResult:
    """
    Offline stub for search.
    Returns a deterministic canned response for demos.
    """
    return ToolResult(
        ok=True,
        output=f"(stub) Search results for: {query}\n- Result 1: Example snippet\n- Result 2: Example snippet",
        meta={"query": query, "provider": "stub"},
    )

