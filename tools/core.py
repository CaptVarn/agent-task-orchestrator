from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Dict, Optional


class ToolError(Exception):
    pass


@dataclass
class ToolResult:
    ok: bool
    output: Optional[str] = None
    error: Optional[str] = None
    meta: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

