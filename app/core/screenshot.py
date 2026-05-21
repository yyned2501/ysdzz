from __future__ import annotations

from pathlib import Path
from typing import Sequence

import cv2
import numpy as np

from app.core.device import DeviceManager

Rect = Sequence[int]


class ScreenshotService:
    """统一封装截图、离线图像读写与图像解码能力。"""

    def __init__(self, device_manager: DeviceManager) -> None:
        self._device_manager = device_manager

    def capture_bytes(self, rect: Rect | None = None) -> bytes:
        """截取设备画面并返回原始 PNG/JPG 字节流。"""
        raw = self._device_manager.device.image.screenshot(self._normalize_rect(rect))
        if not raw:
            raise RuntimeError("截图失败，未返回图像字节")
        return raw

    def capture_frame(self, rect: Rect | None = None) -> np.ndarray:
        """截取设备画面并返回 OpenCV BGR 图像。"""
        return self.decode_frame(self.capture_bytes(rect))

    @staticmethod
    def decode_frame(raw: bytes) -> np.ndarray:
        """将截图字节解码为 OpenCV BGR 图像。"""
        array = np.frombuffer(raw, dtype=np.uint8)
        frame = cv2.imdecode(array, cv2.IMREAD_COLOR)
        if frame is None:
            raise RuntimeError("截图解码失败，无法转换为 OpenCV 图像")
        return frame

    @staticmethod
    def load_frame(path: str | Path) -> np.ndarray:
        """从本地文件加载 OpenCV BGR 图像。"""
        frame = cv2.imread(str(path), cv2.IMREAD_COLOR)
        if frame is None:
            raise RuntimeError(f"图像加载失败: {path}")
        return frame

    @staticmethod
    def save_frame(frame: np.ndarray, path: str | Path) -> Path:
        """将 OpenCV BGR 图像保存到本地文件。"""
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        if not cv2.imwrite(str(target), frame):
            raise RuntimeError(f"图像保存失败: {target}")
        return target

    @staticmethod
    def crop_frame(frame: np.ndarray, rect: Rect) -> np.ndarray:
        """基于既有截图裁剪区域，避免重复截图。"""
        x, y, w, h = ScreenshotService._normalize_rect(rect)
        return frame[y : y + h, x : x + w].copy()

    @staticmethod
    def _normalize_rect(rect: Rect | None) -> list[int] | None:
        """标准化截图区域参数。"""
        if rect is None:
            return None
        if len(rect) != 4:
            raise ValueError("rect 必须为 [x, y, w, h] 四元组")
        x, y, w, h = (int(value) for value in rect)
        if w <= 0 or h <= 0:
            raise ValueError("rect 的宽高必须大于 0")
        return [x, y, w, h]
