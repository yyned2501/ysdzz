from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import imouse


@dataclass(slots=True)
class DeviceConnection:
    """聚合 imouse 连接结果。"""

    api: Any
    helper: Any
    device: Any
    device_id: str


class DeviceManager:
    """统一管理 imouse API、Helper 与设备实例。"""

    def __init__(self, host: str = "localhost", device_id: str | None = None) -> None:
        self.host = host
        self._preferred_device_id = device_id
        self._connection: DeviceConnection | None = None

    @property
    def connection(self) -> DeviceConnection:
        """返回已建立的连接。"""
        if self._connection is None:
            raise RuntimeError("设备尚未连接，请先调用 connect()")
        return self._connection

    @property
    def api(self) -> Any:
        """返回 imouse API 实例。"""
        return self.connection.api

    @property
    def helper(self) -> Any:
        """返回 imouse Helper 实例。"""
        return self.connection.helper

    @property
    def device(self) -> Any:
        """返回当前设备实例。"""
        return self.connection.device

    @property
    def device_id(self) -> str:
        """返回当前已选设备 ID。"""
        return self.connection.device_id

    def connect(self) -> DeviceConnection:
        """建立设备连接并缓存。"""
        api = imouse.api(host=self.host)
        helper = imouse.helper(api)
        device_info = self._select_device(helper)
        device = helper.device(device_info.device_id)
        self._connection = DeviceConnection(
            api=api,
            helper=helper,
            device=device,
            device_id=device_info.device_id,
        )
        return self._connection

    def reconnect(self) -> DeviceConnection:
        """强制重建连接。"""
        self._connection = None
        return self.connect()

    def _select_device(self, helper: Any) -> Any:
        """按优先设备 ID 或首个可用设备选择目标设备。"""
        devices = helper.console.device.list_by_id()
        if not devices:
            raise RuntimeError("没有找到可用设备")

        if not self._preferred_device_id:
            return devices[0]

        for device_info in devices:
            if device_info.device_id == self._preferred_device_id:
                return device_info

        raise RuntimeError(f"未找到指定设备: {self._preferred_device_id}")
