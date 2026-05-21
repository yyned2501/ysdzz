from __future__ import annotations

from typing import TYPE_CHECKING, Iterable

if TYPE_CHECKING:
    from app.runtime.context import GameActionContext


class BasePage:
    """页面基类。"""

    blueprint: str = "system"
    page_name: str = "base"
    priority: int = 100
    is_other_page: bool = False

    @classmethod
    def route_key(cls) -> str:
        """返回完整路由键。"""
        return f"{cls.blueprint}.{cls.page_name}"

    @classmethod
    def match(cls, context: "GameActionContext") -> bool:
        """页面匹配接口。"""
        raise NotImplementedError(f"{cls.__name__}.match() 未实现")

    @classmethod
    def action(cls, context: "GameActionContext") -> str | list[str] | None:
        """页面动作接口。

        返回值规范：
        - 默认返回 `None`
        - 发生单一跳页时返回目标页面完整路由键字符串，如 `battle.game`
        - 存在多分支跳转时返回路由键列表
        """
        aim = context.state.aim
        if not aim:
            return None

        handler = getattr(cls, aim, None)
        if handler is None:
            return None
        if not callable(handler):
            return None
        return handler(context)

    @classmethod
    def normalize_next_routes(
        cls,
        routes: str | Iterable[str] | None,
    ) -> list[str]:
        """将动作返回值标准化为路由列表。"""
        if routes is None:
            return []
        if isinstance(routes, str):
            normalized = routes.strip()
            return [normalized] if normalized else []

        result: list[str] = []
        for route in routes:
            normalized = str(route).strip()
            if normalized:
                result.append(normalized)
        return result
