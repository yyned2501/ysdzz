from __future__ import annotations

import inspect
from collections import OrderedDict
from types import ModuleType
from typing import Iterable, Type

from app.pages.base import BasePage


class PageRegistry:
    """页面注册表。

    类似 Web 路由表，统一维护二级蓝图下的页面注册关系。
    完整路由键格式为 `blueprint.page_name`。
    同时支持“主页面”与“其他页面（如弹窗）”双通道注册。
    """

    def __init__(self) -> None:
        self._blueprints: OrderedDict[str, OrderedDict[str, type[BasePage]]] = OrderedDict()
        self._route_map: OrderedDict[str, type[BasePage]] = OrderedDict()
        self._short_name_map: dict[str, list[type[BasePage]]] = {}
        self._other_pages: OrderedDict[str, type[BasePage]] = OrderedDict()

    def register(self, page_cls: type[BasePage], *, is_other: bool = False) -> None:
        """注册页面类。"""
        blueprint = page_cls.blueprint.strip()
        page_name = page_cls.page_name.strip()
        if not blueprint:
            raise ValueError("页面 blueprint 不能为空")
        if not page_name:
            raise ValueError("页面 page_name 不能为空")

        route_key = f"{blueprint}.{page_name}"
        if route_key in self._route_map or route_key in self._other_pages:
            raise ValueError(f"页面路由重复注册: {route_key}")

        if is_other:
            self._other_pages[route_key] = page_cls
            return

        pages = self._blueprints.setdefault(blueprint, OrderedDict())
        pages[page_name] = page_cls
        self._route_map[route_key] = page_cls
        self._short_name_map.setdefault(page_name, []).append(page_cls)

    def register_module(self, page_module: ModuleType, *, is_other: bool = False) -> None:
        """从模块中自动注册全部页面类。"""
        for _, page_cls in inspect.getmembers(page_module, inspect.isclass):
            if page_cls is BasePage:
                continue
            if not issubclass(page_cls, BasePage):
                continue
            if page_cls.__module__ != page_module.__name__:
                continue
            self.register(page_cls, is_other=is_other)

    def resolve(self, route: str | None) -> type[BasePage] | None:
        """按完整路由键或短名解析页面类。"""
        if not route:
            return None

        normalized = route.strip()
        if not normalized:
            return None

        if normalized in self._route_map:
            return self._route_map[normalized]
        if normalized in self._other_pages:
            return self._other_pages[normalized]

        candidates = self._short_name_map.get(normalized, [])
        if len(candidates) == 1:
            return candidates[0]
        if len(candidates) > 1:
            raise ValueError(
                f"页面短名存在冲突，请使用完整路由键解析: {normalized}"
            )
        return None

    def iter_pages(self) -> Iterable[type[BasePage]]:
        """按注册顺序遍历全部主页面。"""
        return self._route_map.values()

    def iter_other_pages(self) -> Iterable[type[BasePage]]:
        """按注册顺序遍历全部其他页面。"""
        return self._other_pages.values()

    def iter_blueprint(self, blueprint: str) -> Iterable[type[BasePage]]:
        """遍历指定蓝图下的页面。"""
        return self._blueprints.get(blueprint, OrderedDict()).values()

    def has_blueprint(self, blueprint: str) -> bool:
        """检查蓝图是否已注册。"""
        return blueprint in self._blueprints

    def route_key_of(self, page_cls: Type[BasePage]) -> str:
        """获取页面类的完整路由键。"""
        return f"{page_cls.blueprint}.{page_cls.page_name}"
