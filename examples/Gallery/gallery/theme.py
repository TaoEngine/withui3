"""Gallery 的尺寸、配色和画刷工具。

这里只放纯常量与轻量工厂函数；真正的 XAML 对象都留给页面构建阶段创建。
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

GALLERY_ROOT = Path(__file__).resolve().parents[1]
ASSETS_DIR = GALLERY_ROOT / "assets"
CONTROL_IMAGES_DIR = ASSETS_DIR / "control_images"
HERO_IMAGE = ASSETS_DIR / "GalleryHeaderImage.png"

# 窗口与内容区尺寸（DIP）。
WINDOW_SIZE = (1460, 840)
# 对齐官方 WinUI Gallery 的最小窗口：避免标题栏、导航和示例内容挤成一团。
MIN_WINDOW_SIZE = (640, 500)
TOP_BAR_HEIGHT = 52

# 根容器保持透明，让 App 设置的 Mica 从窗口背景透出；
# 其余界面颜色使用 WinUI 主题资源，会跟随系统浅色/深色主题自动切换。
CANVAS = "transparent"
SIDEBAR_BACKGROUND = "@LayerFillColorDefaultBrush"
SURFACE = "@CardBackgroundFillColorDefaultBrush"
SURFACE_ALT = "@LayerFillColorDefaultBrush"
BORDER = "@CardStrokeColorDefaultBrush"
DIVIDER = "@DividerStrokeColorDefaultBrush"
TEXT_PRIMARY = "@TextFillColorPrimaryBrush"
TEXT_SECONDARY = "@TextFillColorSecondaryBrush"
TEXT_TERTIARY = "@TextFillColorTertiaryBrush"
ACCENT = "@AccentTextFillColorPrimaryBrush"
ACCENT_FILL = "@AccentFillColorDefaultBrush"
# AccentFillColorTertiaryBrush 是强调色系的三级填充，上面配 TextOnAccent 才能保证对比度。
ACCENT_SOFT = "@AccentFillColorTertiaryBrush"
ACCENT_HOVER = "@AccentFillColorSecondaryBrush"
TEXT_ON_ACCENT = "@TextOnAccentFillColorPrimaryBrush"
CODE_BACKGROUND = "#1F1F1F"
CODE_TEXT = "#F2F2F2"


def _rgba(value: str) -> tuple[int, int, int, int]:
    digits = value.lstrip("#")
    if len(digits) == 6:
        red, green, blue = (int(digits[i : i + 2], 16) for i in (0, 2, 4))
        return 255, red, green, blue
    if len(digits) == 8:
        alpha, red, green, blue = (
            int(digits[i : i + 2], 16) for i in (0, 2, 4, 6)
        )
        return alpha, red, green, blue
    raise ValueError(f"颜色需要 #RRGGBB 或 #AARRGGBB：{value!r}")


def gradient(
    stops: Iterable[tuple[float, str]],
    start: tuple[float, float] = (0.0, 0.0),
    end: tuple[float, float] = (1.0, 0.0),
):
    """创建线性渐变画刷；传给 background 时无需再套一层包装。"""

    from winrt.microsoft.ui.xaml.media import GradientStop, LinearGradientBrush
    from winrt.windows.foundation import Point
    from winrt.windows.ui import Color

    brush = LinearGradientBrush()
    brush.start_point = Point(*start)
    brush.end_point = Point(*end)
    for offset, value in stops:
        alpha, red, green, blue = _rgba(value)
        stop = GradientStop()
        stop.offset = offset
        stop.color = Color(alpha, red, green, blue)
        brush.gradient_stops.append(stop)
    return brush


def _dark_theme() -> bool:
    from winrt.microsoft.ui.xaml import Application, ApplicationTheme

    return Application.current.requested_theme == ApplicationTheme.DARK


def hero_background():
    """首页头图底层背景，对齐官方 HomePageHeader 的深浅主题配色。"""

    if _dark_theme():
        return "#020B20"
    return gradient(
        (
            (0.0, "#CED8E4"),
            (1.0, "#D5DBE3"),
        ),
        start=(0.5, 0.0),
        end=(0.5, 1.0),
    )


def hero_image_opacity() -> float:
    """头图图片的透明度；官方在深色下用 0.8、浅色下用 0.9。"""

    return 0.8 if _dark_theme() else 0.9


def hero_overlay():
    """头图底部的主题渐隐遮罩（透明 → 底层背景色）。"""

    if _dark_theme():
        return gradient(
            (
                (0.0, "#00020B20"),
                (0.72, "#00020B20"),
                (1.0, "#FF020B20"),
            ),
            start=(0.5, 0.0),
            end=(0.5, 1.0),
        )

    return gradient(
        (
            (0.0, "#00D5DBE3"),
            (0.72, "#00D5DBE3"),
            (1.0, "#FFD5DBE3"),
        ),
        start=(0.5, 0.0),
        end=(0.5, 1.0),
    )


__all__ = [
    "ACCENT",
    "ACCENT_FILL",
    "ACCENT_HOVER",
    "ACCENT_SOFT",
    "ASSETS_DIR",
    "BORDER",
    "CANVAS",
    "CODE_BACKGROUND",
    "CODE_TEXT",
    "CONTROL_IMAGES_DIR",
    "DIVIDER",
    "GALLERY_ROOT",
    "HERO_IMAGE",
    "MIN_WINDOW_SIZE",
    "SIDEBAR_BACKGROUND",
    "SURFACE",
    "SURFACE_ALT",
    "TEXT_PRIMARY",
    "TEXT_ON_ACCENT",
    "TEXT_SECONDARY",
    "TEXT_TERTIARY",
    "TOP_BAR_HEIGHT",
    "WINDOW_SIZE",
    "gradient",
    "hero_background",
    "hero_image_opacity",
    "hero_overlay",
]
