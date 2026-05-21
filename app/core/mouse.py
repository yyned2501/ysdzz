from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from app.core.device import DeviceManager

Point = tuple[int, int]


@dataclass(slots=True)
class DragAction:
    """描述一次拖拽动作。"""

    start: Point
    end: Point
    steps: int = 1


class MouseController:
    """统一封装鼠标点击、移动与拖拽动作。"""

    def __init__(self, device_manager: DeviceManager) -> None:
        self._device_manager = device_manager
        self._current_point: Point | None = None

    @property
    def current_point(self) -> Point | None:
        """返回当前缓存鼠标坐标。"""
        return self._current_point

    def click(self, x: int, y: int, hold_ms: int = 0, button: int = 1) -> bool:
        """执行一次点击。"""
        success = self._device_manager.device.mouse.click(
            int(x),
            int(y),
            time=int(hold_ms),
            button=int(button),
        )
        if success:
            self._current_point = (int(x), int(y))
        return success

    def move_to(self, x: int, y: int) -> bool:
        """直接移动鼠标到指定坐标。"""
        success = self._device_manager.device.mouse.move(int(x), int(y))
        if success:
            self._current_point = (int(x), int(y))
        return success

    def press(self, button: int = 1) -> bool:
        """按下鼠标按键。"""
        return self._device_manager.device.mouse.down(button=int(button))

    def release(self, button: int = 1) -> bool:
        """释放鼠标按键。"""
        return self._device_manager.device.mouse.up(button=int(button))

    def drag_to(self, x: int, y: int, steps: int = 1) -> bool:
        """从当前点少步数拖拽到目标坐标。"""
        if self._current_point is None:
            return self.move_to(x, y)

        start_x, start_y = self._current_point
        points = self._interpolate_points((start_x, start_y), (int(x), int(y)), steps)
        for point_x, point_y in points:
            success = self._device_manager.device.mouse.move(point_x, point_y)
            if not success:
                return False
        self._current_point = (int(x), int(y))
        return True

    def drag_action(self, action: DragAction, button: int = 1) -> bool:
        """执行完整拖拽动作。"""
        if not self.move_to(*action.start):
            return False
        if not self.press(button=button):
            return False
        if not self.drag_to(*action.end, steps=action.steps):
            self.release(button=button)
            return False
        return self.release(button=button)

    def reset(self) -> bool:
        """调用设备复位，并清空本地坐标缓存。"""
        success = self._device_manager.device.mouse.reset()
        if success:
            self._current_point = None
        return success

    @staticmethod
    def _interpolate_points(start: Point, end: Point, steps: int) -> list[Point]:
        """按少步数生成插值路径。"""
        normalized_steps = max(1, int(steps))
        if normalized_steps == 1:
            return [end]

        start_x, start_y = start
        end_x, end_y = end
        result: list[Point] = []
        for index in range(1, normalized_steps + 1):
            ratio = index / normalized_steps
            point_x = round(start_x + (end_x - start_x) * ratio)
            point_y = round(start_y + (end_y - start_y) * ratio)
            result.append((point_x, point_y))
        return result
