"""Border：文字边框、圆角彩色卡片，以及描边与背景的组合。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import Border, StackPanel, TextBlock
from withui3.enums import HorizontalAlignment, Orientation, VerticalAlignment

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import ACCENT, ACCENT_FILL, ACCENT_SOFT, BORDER, SURFACE, TEXT_PRIMARY

# 固定浅色 pastel 卡片上的文字显式使用深色，避免深色主题下白字看不清。
PASTEL_TEXT = "#1B1B1B"
# 实心强调色块上的文字使用 WinUI 主题画刷：浅色主题为白色，深色主题为黑色。
TEXT_ON_ACCENT = "@TextOnAccentFillColorPrimaryBrush"


def text_border() -> None:
    """用 Border 包住一段文字：描边标出边界，padding 留出文字与边框之间的空隙。"""

    with Border(
        background=SURFACE,
        border_brush=ACCENT_FILL,
        border_thickness=1,
        corner_radius=6,
        padding=(16, 12, 16, 12),
        max_width=380,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        TextBlock(
            "这段文字位于边框（Border）内部。描边标出边界，内边距让文字与边框保持距离。",
            font_size=14,
            foreground=TEXT_PRIMARY,
            text_wrapping=True,
        )


def rounded_colored_cards() -> None:
    """同一组浅色背景搭配不同 CornerRadius，得到从方到圆的彩色卡片。"""

    cards = (
        ("小圆角", "#E8F3FC", 4),
        ("中圆角", "#E6F4EA", 12),
        ("大圆角", "#F0EAFB", 22),
    )
    with StackPanel(
        orientation=Orientation.Horizontal,
        spacing=12,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        for label, background, radius in cards:
            with Border(
                width=170,
                height=84,
                background=background,
                border_brush=BORDER,
                border_thickness=1,
                corner_radius=radius,
            ):
                TextBlock(
                    label,
                    font_size=14,
                    foreground=PASTEL_TEXT,
                    horizontal_alignment=HorizontalAlignment.Center,
                    vertical_alignment=VerticalAlignment.Center,
                )


def stroke_and_background() -> None:
    """分别演示只填背景、只画描边，以及描边叠加背景三种组合。"""

    with StackPanel(
        orientation=Orientation.Horizontal,
        spacing=12,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        with Border(
            width=190,
            height=72,
            background=ACCENT_FILL,
            corner_radius=8,
            padding=(12, 10, 12, 10),
        ):
            TextBlock(
                "仅背景",
                font_size=13,
                foreground=TEXT_ON_ACCENT,
                horizontal_alignment=HorizontalAlignment.Center,
                vertical_alignment=VerticalAlignment.Center,
            )
        with Border(
            width=190,
            height=72,
            border_brush=ACCENT_FILL,
            border_thickness=2,
            corner_radius=8,
            padding=(12, 10, 12, 10),
        ):
            TextBlock(
                "仅描边",
                font_size=13,
                foreground=ACCENT,
                horizontal_alignment=HorizontalAlignment.Center,
                vertical_alignment=VerticalAlignment.Center,
            )
        with Border(
            width=190,
            height=72,
            background=ACCENT_SOFT,
            border_brush=ACCENT_FILL,
            border_thickness=2,
            corner_radius=8,
            padding=(12, 10, 12, 10),
        ):
            TextBlock(
                "描边和背景",
                font_size=13,
                foreground=TEXT_ON_ACCENT,
                text_wrapping=True,
                horizontal_alignment=HorizontalAlignment.Center,
                vertical_alignment=VerticalAlignment.Center,
            )


def build_border_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["Border"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "用边框包住文字",
        "边框（Border）可以围绕单个子元素绘制边界线并添加内边距。",
        text_border,
    )
    ui.example_card(
        "圆角与背景色",
        "CornerRadius 让边角变圆，Background 填充子内容后方的区域。",
        rounded_colored_cards,
    )
    ui.example_card(
        "描边与背景的组合",
        "使用 BorderBrush 和 BorderThickness 绘制轮廓，使用 Background 填充背景，也可以将两者组合起来。",
        stroke_and_background,
    )


__all__ = ["build_border_page"]
