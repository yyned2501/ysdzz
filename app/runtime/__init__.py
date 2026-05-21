from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from app.core import DeviceManager, MouseController, ScreenshotService, VisionService
from app.pages import battle, home
from app.runtime.loop import StateMachine
from app.runtime.registry import PageRegistry
from app.runtime.state import RuntimeState


@dataclass(slots=True)
class RuntimeServices:
    """运行时聚合服务。"""

    device_manager: DeviceManager
    screenshot_service: ScreenshotService
    vision_service: VisionService
    mouse_controller: MouseController


class GameRuntime:
    """运行时装配对象。

    负责聚合核心服务、页面注册表与状态机，
    对入口层暴露统一启动接口。
    """

    def __init__(
        self,
        services: RuntimeServices,
        registry: PageRegistry,
        state: RuntimeState | None = None,
        settings: Any = None,
    ) -> None:
        self.services = services
        self.registry = registry
        self.state = state or RuntimeState()
        self.settings = settings
        self.state_machine = StateMachine(
            app=self,
            registry=self.registry,
            state=self.state,
            vision=self.services.vision_service,
            mouse=self.services.mouse_controller,
            settings=self.settings,
        )

    def _get_processed_screenshot(self) -> Any:
        """为状态机提供统一截图入口。"""
        return self.services.screenshot_service.capture_frame()

    def save_screenshot(self, frame: Any, path: str | Path) -> Path:
        """保存当前截图，用于异常存证。"""
        return self.services.screenshot_service.save_frame(frame, path)

    def restart(self) -> None:
        """重建设备连接，用于异常恢复。"""
        self.services.device_manager.reconnect()

    def start(self) -> None:
        """启动高频状态机循环。"""
        self.state_machine.run_forever()


def build_runtime(host: str = "localhost", device_id: str | None = None) -> GameRuntime:
    """按架构约定装配运行时。"""
    device_manager = DeviceManager(host=host, device_id=device_id)
    device_manager.connect()

    screenshot_service = ScreenshotService(device_manager)
    vision_service = VisionService(screenshot_service)
    mouse_controller = MouseController(device_manager)

    registry = PageRegistry()
    registry.register_module(home.lobby)
    registry.register_module(battle.game)

    services = RuntimeServices(
        device_manager=device_manager,
        screenshot_service=screenshot_service,
        vision_service=vision_service,
        mouse_controller=mouse_controller,
    )
    return GameRuntime(services=services, registry=registry)


__all__ = ["GameRuntime", "RuntimeServices", "build_runtime"]
