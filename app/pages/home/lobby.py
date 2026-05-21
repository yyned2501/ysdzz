from __future__ import annotations

from app.pages.base import BasePage
from app.runtime.context import GameActionContext


class LobbyPage(BasePage):
    """大厅页面示例。"""

    blueprint = "home"
    page_name = "lobby"
    priority = 10

    @classmethod
    def match(cls, context: GameActionContext) -> bool:
        """示例匹配逻辑。

        后续应替换为基于截图的真实页面识别。
        """
        return False

    @classmethod
    def action(cls, context: GameActionContext) -> str | None:
        """示例动作。

        点击开始战斗后，返回预期页面完整路由键，
        触发状态机进入预期页面优先匹配轨道。
        """
        if context.mouse is not None:
            context.mouse.click(900, 2100)
        return "battle.game"
