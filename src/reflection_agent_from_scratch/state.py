from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ReflectionState:
    objective: str
    draft: str = ""
    critiques: list[str] = field(default_factory=list)
    response: str = ""
