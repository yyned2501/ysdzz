from __future__ import annotations

from app.pages.base import BasePage
from app.runtime.context import GameActionContext


class GamePage(BasePage):
    """战斗页面骨架。"""

    blueprint = "battle"
    page_name = "game"
    priority = 20

    @classmethod
    def match(cls, context: GameActionContext) -> bool:
        """示例匹配逻辑。

        后续应替换为基于单次截图的真实页面识别。
        """
        return False

    @classmethod
    def action(cls, context: GameActionContext) -> str | None:
        """战斗页面动作骨架。"""
        return None
