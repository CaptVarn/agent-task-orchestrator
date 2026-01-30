from __future__ import annotations

import os
from typing import Optional

from .core import ToolResult


def write_text(path: str, content: str, overwrite: bool = True) -> ToolResult:
    try:
        if (not overwrite) and os.path.exists(path):
            return ToolResult(ok=False, error="File already exists", meta={"path": path})

        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)

        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

        return ToolResult(ok=True, output=f"Wrote {len(content)} chars", meta={"path": path})
    except Exception as e:
        return ToolResult(ok=False, error=f"{type(e).__name__}: {e}", meta={"path": path})


def read_text(path: str) -> ToolResult:
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = f.read()
        return ToolResult(ok=True, output=data, meta={"path": path, "chars": len(data)})
    except Exception as e:
        return ToolResult(ok=False, error=f"{type(e).__name__}: {e}", meta={"path": path})


def list_dir(path: str) -> ToolResult:
    try:
        items = os.listdir(path)
        return ToolResult(ok=True, output="\n".join(items), meta={"path": path, "count": len(items)})
    except Exception as e:
        return ToolResult(ok=False, error=f"{type(e).__name__}: {e}", meta={"path": path})

