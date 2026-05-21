from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import cv2
import numpy as np

from app.core.screenshot import ScreenshotService

Rect = Sequence[int]
ColorPoint = dict[str, object]


@dataclass(slots=True)
class TemplateMatchResult:
    """模板匹配结果。"""

    x: int
    y: int
    width: int
    height: int
    score: float


class VisionService:
    """统一封装基于单帧图像的识别能力。"""

    def __init__(self, screenshot_service: ScreenshotService | None = None) -> None:
        self._screenshot_service = screenshot_service
        self._template_cache: dict[str, np.ndarray] = {}

    def capture_frame(self, rect: Rect | None = None) -> np.ndarray:
        """通过统一截图入口获取一帧图像。"""
        if self._screenshot_service is None:
            raise RuntimeError("VisionService 未绑定 ScreenshotService")
        return self._screenshot_service.capture_frame(rect)

    def find_multi_color_from_frame(
        self,
        frame: np.ndarray,
        color_str: str,
        similarity: float = 0.95,
        rect: Rect | None = None,
    ) -> list[tuple[int, int]]:
        """在单帧图像中查找多点颜色。"""
        points = self._parse_color_str(color_str)
        if not points or frame is None:
            return []

        working_frame, offset_x, offset_y, points = self._prepare_region_frame(
            frame,
            rect,
            points,
        )
        return self._find_multi_color_in_frame(
            working_frame,
            points,
            similarity,
            offset_x,
            offset_y,
        )

    def is_multi_color(
        self,
        frame: np.ndarray,
        color_str: str,
        similarity: float = 0.95,
    ) -> bool:
        """检查单帧图像是否命中多点颜色。"""
        points = self._parse_color_str(color_str)
        if not points or frame is None:
            return False

        region = self._calculate_bounding_region(points)
        region_frame = ScreenshotService.crop_frame(frame, region)
        shifted_points = self._shift_points(points, -region[0], -region[1])
        delta = self._similarity_delta(similarity)
        if isinstance(shifted_points[0], list):
            return any(self._check_single_group_match(region_frame, group, delta) for group in shifted_points)
        return self._check_single_group_match(region_frame, shifted_points, delta)

    def find_template_from_frame(
        self,
        frame: np.ndarray,
        template: np.ndarray,
        similarity: float = 0.9,
        rect: Rect | None = None,
    ) -> TemplateMatchResult | None:
        """在单帧图像中执行单次模板匹配。"""
        if frame is None or template is None:
            return None

        working_frame = frame
        offset_x = 0
        offset_y = 0
        if rect is not None:
            x, y, _, _ = self._normalize_rect(rect)
            working_frame = ScreenshotService.crop_frame(frame, rect)
            offset_x = x
            offset_y = y

        if working_frame.shape[0] < template.shape[0] or working_frame.shape[1] < template.shape[1]:
            return None

        result = cv2.matchTemplate(working_frame, template, cv2.TM_CCOEFF_NORMED)
        _, max_score, _, max_loc = cv2.minMaxLoc(result)
        if max_score < similarity:
            return None
        return TemplateMatchResult(
            x=int(max_loc[0] + offset_x),
            y=int(max_loc[1] + offset_y),
            width=int(template.shape[1]),
            height=int(template.shape[0]),
            score=float(max_score),
        )

    def find_template_from_path(
        self,
        frame: np.ndarray,
        template_path: str | Path,
        similarity: float = 0.9,
        rect: Rect | None = None,
        use_cache: bool = True,
    ) -> TemplateMatchResult | None:
        """使用本地模板文件进行匹配，可复用缓存减少重复 IO。"""
        template = self.load_template(template_path, use_cache=use_cache)
        return self.find_template_from_frame(frame, template, similarity=similarity, rect=rect)

    def load_template(self, path: str | Path, use_cache: bool = True) -> np.ndarray:
        """加载模板图像，可选走内存缓存。"""
        cache_key = str(Path(path))
        if use_cache and cache_key in self._template_cache:
            return self._template_cache[cache_key]

        template = ScreenshotService.load_frame(path)
        if use_cache:
            self._template_cache[cache_key] = template
        return template

    def clear_template_cache(self, path: str | Path | None = None) -> None:
        """清理单个或全部模板缓存。"""
        if path is None:
            self._template_cache.clear()
            return
        self._template_cache.pop(str(Path(path)), None)

    @staticmethod
    def _normalize_rect(rect: Rect) -> list[int]:
        """标准化区域参数。"""
        if len(rect) != 4:
            raise ValueError("rect 必须为 [x, y, w, h] 四元组")
        x, y, w, h = (int(value) for value in rect)
        if w <= 0 or h <= 0:
            raise ValueError("rect 的宽高必须大于 0")
        return [x, y, w, h]

    @staticmethod
    def _similarity_delta(similarity: float) -> int:
        """将相似度转换为 RGB 通道允许偏差。"""
        normalized = min(max(float(similarity), 0.0), 1.0)
        return int((256 - 256 * normalized) // 2)

    def _prepare_region_frame(
        self,
        frame: np.ndarray,
        rect: Rect | None,
        points: list[ColorPoint] | list[list[ColorPoint]],
    ) -> tuple[np.ndarray, int, int, list[ColorPoint] | list[list[ColorPoint]]]:
        """按区域裁剪图像并同步调整点位。"""
        if rect is None:
            return frame, 0, 0, points
        x, y, _, _ = self._normalize_rect(rect)
        return ScreenshotService.crop_frame(frame, rect), x, y, self._shift_points(points, -x, -y)

    def _parse_color_str(self, color_str: str) -> list[ColorPoint] | list[list[ColorPoint]]:
        """解析点色字符串，支持 # 多组语法。"""
        if "#" in color_str:
            return [group for group in (self._parse_single_group(part) for part in color_str.split("#")) if group]
        return self._parse_single_group(color_str)

    @staticmethod
    def _parse_single_group(group_str: str) -> list[ColorPoint]:
        """解析单组点色。"""
        points: list[ColorPoint] = []
        for item in group_str.split(","):
            parts = item.split("|")
            if len(parts) < 3:
                continue
            color_hex = parts[2].split("-")[0]
            points.append({
                "x": int(parts[0]),
                "y": int(parts[1]),
                "bgr": [int(color_hex[4:6], 16), int(color_hex[2:4], 16), int(color_hex[0:2], 16)],
            })
        return points

    def _shift_points(
        self,
        points: list[ColorPoint] | list[list[ColorPoint]],
        offset_x: int,
        offset_y: int,
    ) -> list[ColorPoint] | list[list[ColorPoint]]:
        """平移颜色点坐标。"""
        if not points:
            return points
        if isinstance(points[0], list):
            return [self._shift_single_group(group, offset_x, offset_y) for group in points]
        return self._shift_single_group(points, offset_x, offset_y)

    @staticmethod
    def _shift_single_group(group: list[ColorPoint], offset_x: int, offset_y: int) -> list[ColorPoint]:
        """平移单组颜色点。"""
        return [
            {"x": int(point["x"]) + offset_x, "y": int(point["y"]) + offset_y, "bgr": list(point["bgr"])}
            for point in group
        ]

    def _calculate_bounding_region(self, points: list[ColorPoint] | list[list[ColorPoint]]) -> list[int]:
        """计算包含全部点的最小矩形区域。"""
        coords: list[tuple[int, int]] = []
        if isinstance(points[0], list):
            for group in points:
                coords.extend((int(point["x"]), int(point["y"])) for point in group)
        else:
            coords.extend((int(point["x"]), int(point["y"])) for point in points)

        min_x = min(x for x, _ in coords)
        max_x = max(x for x, _ in coords)
        min_y = min(y for _, y in coords)
        max_y = max(y for _, y in coords)
        return [min_x, min_y, max_x - min_x + 1, max_y - min_y + 1]

    def _find_multi_color_in_frame(
        self,
        frame: np.ndarray,
        points: list[ColorPoint] | list[list[ColorPoint]],
        similarity: float,
        offset_x: int,
        offset_y: int,
    ) -> list[tuple[int, int]]:
        """在图像中查找单组或多组点色。"""
        if isinstance(points[0], list):
            result: list[tuple[int, int]] = []
            for group in points:
                result.extend(self._find_single_group_in_frame(frame, group, similarity, offset_x, offset_y))
            result.sort(key=lambda item: item[1], reverse=True)
            return result
        return self._find_single_group_in_frame(frame, points, similarity, offset_x, offset_y)

    def _find_single_group_in_frame(
        self,
        frame: np.ndarray,
        points: list[ColorPoint],
        similarity: float,
        offset_x: int,
        offset_y: int,
    ) -> list[tuple[int, int]]:
        """查找单组点色。"""
        delta = self._similarity_delta(similarity)
        candidate_y, candidate_x = self._find_base_candidates(frame, points[0], delta)
        if len(candidate_y) == 0:
            return []

        valid_index = self._verify_offsets(frame, candidate_y, candidate_x, points, delta)
        if not valid_index.any():
            return []

        final_points = np.column_stack((candidate_x[valid_index] + offset_x, candidate_y[valid_index] + offset_y))
        return [(int(x), int(y)) for x, y in final_points.tolist()]

    @staticmethod
    def _find_base_candidates(frame: np.ndarray, first_point: ColorPoint, delta: int) -> tuple[np.ndarray, np.ndarray]:
        """扫描首个基准点颜色候选。"""
        ref_bgr = np.array(first_point["bgr"], dtype=np.int16)
        diff = np.abs(frame.astype(np.int16) - ref_bgr)
        return np.where((diff <= delta).all(axis=2))

    @staticmethod
    def _verify_offsets(
        frame: np.ndarray,
        candidate_y: np.ndarray,
        candidate_x: np.ndarray,
        points: list[ColorPoint],
        delta: int,
    ) -> np.ndarray:
        """对候选点执行偏移抽样校验。"""
        height, width = frame.shape[:2]
        ref_x = int(points[0]["x"])
        ref_y = int(points[0]["y"])
        valid_index = np.ones(len(candidate_y), dtype=bool)

        for point in points[1:]:
            offset_x = int(point["x"]) - ref_x
            offset_y = int(point["y"]) - ref_y
            current_y = candidate_y + offset_y
            current_x = candidate_x + offset_x
            valid_index &= (current_y >= 0) & (current_y < height) & (current_x >= 0) & (current_x < width)
            if not valid_index.any():
                break

            actual_colors = frame[current_y[valid_index], current_x[valid_index]].astype(np.int16)
            target_bgr = np.array(point["bgr"], dtype=np.int16)
            matched = (np.abs(actual_colors - target_bgr) <= delta).all(axis=1)
            new_valid = np.zeros(len(valid_index), dtype=bool)
            new_valid[np.where(valid_index)[0][matched]] = True
            valid_index = new_valid
            if not valid_index.any():
                break
        return valid_index

    @staticmethod
    def _check_single_group_match(frame: np.ndarray, points: list[ColorPoint], delta: int) -> bool:
        """检查单组点色是否完全匹配。"""
        if not points:
            return False

        height, width = frame.shape[:2]
        coords = np.array([[int(point["x"]), int(point["y"])] for point in points])
        x_coords = coords[:, 0]
        y_coords = coords[:, 1]
        if np.any((y_coords < 0) | (y_coords >= height) | (x_coords < 0) | (x_coords >= width)):
            return False

        actual_colors = frame[y_coords, x_coords].astype(np.int16)
        target_colors = np.array([point["bgr"] for point in points], dtype=np.int16)
        return bool((np.abs(actual_colors - target_colors) <= delta).all(axis=1).all())
