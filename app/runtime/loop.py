from __future__ import annotations

import logging
import time
from pathlib import Path
from typing import Any

from app.pages.base import BasePage
from app.runtime.context import GameActionContext
from app.runtime.registry import PageRegistry
from app.runtime.state import RuntimeState


logger = logging.getLogger(__name__)


class StateMachine:
    """页面驱动状态机。

    支持主页面匹配、其他页面兜底、预期页面优先匹配和超时降级。
    """

    TIMEOUT = 5.0
    OTHER_PAGE_TIMEOUT = 180.0
    MAX_ERROR = 5
    IDLE_SLEEP = 0.05

    def __init__(
        self,
        app: Any,
        registry: PageRegistry,
        state: RuntimeState | None = None,
        vision: Any = None,
        mouse: Any = None,
        settings: Any = None,
    ) -> None:
        self.app = app
        self.registry = registry
        self.state = state or RuntimeState()
        self.vision = vision
        self.mouse = mouse
        self.settings = settings
        self.last_match_started_at = time.time()

    def run_once(self) -> str | None:
        """执行一轮页面调度。"""
        context = self._build_context()

        matched_route = self._run_expected_pages(context)
        if matched_route is not None:
            return matched_route

        matched_route = self._run_main_pages(context)
        if matched_route is not None:
            return matched_route

        matched_route = self._run_other_pages(context)
        if matched_route is not None:
            return matched_route

        self.state.current_page = None
        error_count = self.state.add_error()
        self._log(f"未匹配任何页面，连续失败 {error_count} 次")
        if error_count >= self.MAX_ERROR:
            self._recover_from_error(context)
        return None

    def run_forever(self) -> None:
        """持续运行状态机。"""
        while True:
            self.run_once()
            time.sleep(self.IDLE_SLEEP)

    def _build_context(self) -> GameActionContext:
        """构建单轮上下文，确保只截图一次。"""
        img = self.app._get_processed_screenshot()
        return GameActionContext(
            frame=img,
            state=self.state,
            registry=self.registry,
            vision=self.vision,
            mouse=self.mouse,
            settings=self.settings,
        )

    def _run_expected_pages(self, context: GameActionContext) -> str | None:
        """优先匹配预期页面列表。"""
        if not self.state.expected_pages:
            return None

        elapsed = time.time() - self.state.expected_start_time
        if elapsed > self.TIMEOUT:
            self._log(
                f"等待预期页面超时，触发降级机制，恢复全局扫描: {self.state.expected_pages}"
            )
            self.state.clear_expected_page()
            return None

        for route in self.state.expected_pages:
            page_cls = self.registry.resolve(route)
            if page_cls is None:
                self._log(f"预期页面未注册，跳过等待: {route}")
                continue
            if not page_cls.match(context):
                continue

            self._log(f"成功捕捉到预期页面: {page_cls.route_key()}")
            self.state.clear_expected_page()
            return self._execute_page(page_cls, context)

        self._log(f"预期页面未就绪，继续等待... {self.state.expected_pages}")
        return ""

    def _run_main_pages(self, context: GameActionContext) -> str | None:
        """匹配主页面。"""
        for page_cls in self.registry.iter_pages():
            if not page_cls.match(context):
                continue
            return self._execute_page(page_cls, context)
        return None

    def _run_other_pages(self, context: GameActionContext) -> str | None:
        """匹配其他页面，例如弹窗。"""
        for page_cls in self.registry.iter_other_pages():
            if not page_cls.match(context):
                continue

            if time.time() - self.last_match_started_at > self.OTHER_PAGE_TIMEOUT:
                self._log(f"其他页面处理超时: {page_cls.route_key()}")
                self._recover_from_error(context)
                return page_cls.route_key()
            return self._execute_page(page_cls, context)
        return None

    def _execute_page(
        self,
        page_cls: type[BasePage],
        context: GameActionContext,
    ) -> str:
        """执行页面动作并回写运行时状态。"""
        route_key = page_cls.route_key()
        self.state.current_page = route_key
        self.state.reset_error()
        self.last_match_started_at = time.time()
        self._log(f"执行页面: {route_key}")

        next_routes = BasePage.normalize_next_routes(page_cls.action(context))
        self._set_expected_pages(next_routes)
        return route_key

    def _set_expected_pages(self, routes: list[str]) -> None:
        """设置下一跳预期页面列表。"""
        resolved_routes: list[str] = []
        for route in routes:
            resolved = self.registry.resolve(route)
            if resolved is None:
                self._log(f"未找到预期页面注册，忽略设置: {route}")
                continue
            resolved_routes.append(resolved.route_key())

        if not resolved_routes:
            self.state.clear_expected_page()
            return

        self.state.set_expected_pages(resolved_routes)
        self.state.expected_start_time = time.time()
        self._log(f"设置预期页面列表: {resolved_routes}")

    def _recover_from_error(self, context: GameActionContext) -> None:
        """连续错误后的恢复机制。"""
        shot_name = f"error_{int(time.time())}.png"
        shot_path = Path("shots") / shot_name
        self.app.save_screenshot(context.frame, shot_path)
        self._log(f"已保存错误现场截图: {shot_path}")

        self.app.restart()
        self.state.clear_expected_page()
        self.state.reset_error()
        self.state.current_page = None
        self.last_match_started_at = time.time()
        self._log("应用已重启，状态已重置")

    def _log(self, message: str) -> None:
        """运行时日志入口。"""
        logger.info(message)
