from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from app.runtime.registry import PageRegistry
    from app.runtime.state import RuntimeState


@dataclass(slots=True)
class GameActionContext:
    """单次循环上下文。"""

    frame: Any
    state: "RuntimeState"
    registry: "PageRegistry"
    vision: Any = None
    mouse: Any = None
    settings: Any = None
