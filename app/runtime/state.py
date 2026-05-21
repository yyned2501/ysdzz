from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class WeaponState:
    """武器缓存状态。"""

    point: tuple[int, int] | None = None
    last_seen_at: float = 0.0


@dataclass(slots=True)
class ScanState:
    """盲扫缓存状态。"""

    direction: int = 1
    step: int = 120
    min_x: int = 200
    max_x: int = 950


@dataclass(slots=True)
class RuntimeState:
    """运行时跨轮次状态。"""

    current_page: str | None = None
    expected_pages: list[str] = field(default_factory=list)
    expected_start_time: float = 0.0
    aim: str | None = None
    error_count: int = 0
    weapon: WeaponState = field(default_factory=WeaponState)
    scan: ScanState = field(default_factory=ScanState)
    extras: dict[str, Any] = field(default_factory=dict)

    def clear_expected_page(self) -> None:
        """清空预期页面等待状态。"""
        self.expected_pages.clear()
        self.expected_start_time = 0.0

    def set_expected_pages(self, routes: list[str]) -> None:
        """设置预期页面列表。"""
        self.expected_pages = list(routes)

    def reset_error(self) -> None:
        """重置连续错误计数。"""
        self.error_count = 0

    def add_error(self) -> int:
        """累加连续错误计数并返回当前值。"""
        self.error_count += 1
        return self.error_count
