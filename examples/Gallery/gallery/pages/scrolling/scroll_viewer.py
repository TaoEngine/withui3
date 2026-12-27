"""ScrollViewer：纵向列表、横向卡片行，以及双向滚动的固定视口。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import Border, ScrollViewer, StackPanel, TextBlock
from withui3.enums import HorizontalAlignment, Orientation, VerticalAlignment
from winrt.microsoft.ui.xaml.controls import (
    ScrollBarVisibility,
    ScrollMode,
    ZoomMode,
)

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import BORDER, SURFACE, TEXT_SECONDARY

# 固定浅色 pastel 条目/卡片上的文字显式使用深色，避免深色主题下白字看不清。
PASTEL_TEXT = "#1B1B1B"
PASTEL_TEXT_SECONDARY = "#5F5F5F"


def vertical_scrolling_list() -> None:
    """固定 360 x 240 的纵向滚动区域，容纳 20 条明显超出高度的内容。"""

    with StackPanel(
        orientation=Orientation.Vertical,
        spacing=8,
        max_width=640,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        TextBlock(
            "20 条带序号的条目在固定为 360 x 240 的视口内滚动。请先在这个框内滚动；"
            "列表到达末尾后，外层的 Gallery 页面会接着滚动。",
            font_size=12,
            foreground=TEXT_SECONDARY,
            text_wrapping=True,
        )
        with Border(
            background=SURFACE,
            border_brush=BORDER,
            border_thickness=1,
            corner_radius=8,
            padding=1,
            horizontal_alignment=HorizontalAlignment.Left,
        ):
            with ScrollViewer(
                width=360,
                height=240,
                vertical_scroll_bar_visibility=ScrollBarVisibility.AUTO,
                horizontal_scroll_bar_visibility=ScrollBarVisibility.DISABLED,
                vertical_scroll_mode=ScrollMode.ENABLED,
                horizontal_scroll_mode=ScrollMode.DISABLED,
                is_vertical_scroll_chaining_enabled=True,
                zoom_mode=ZoomMode.DISABLED,
            ):
                with StackPanel(orientation=Orientation.Vertical, spacing=6):
                    for index in range(1, 21):
                        with Border(
                            width=312,
                            height=40,
                            background="#E8F3FC" if index % 2 else "#F0F6FB",
                            corner_radius=6,
                            padding=(12, 8, 12, 8),
                            horizontal_alignment=HorizontalAlignment.Left,
                        ):
                            TextBlock(
                                f"条目 {index:02d}",
                                font_size=13,
                                foreground=PASTEL_TEXT,
                                vertical_alignment=VerticalAlignment.Center,
                            )


def horizontal_scrolling_cards() -> None:
    """固定 620 x 200 的横向滚动区域，12 张卡片排成一行并超出宽度。"""

    with StackPanel(
        orientation=Orientation.Vertical,
        spacing=8,
        max_width=640,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        TextBlock(
            "12 张卡片在固定为 620 x 200 的视口内排成一行。可以拖动滚动条或使用触控板"
            "横向滚动，查看其余的卡片。",
            font_size=12,
            foreground=TEXT_SECONDARY,
            text_wrapping=True,
        )
        with Border(
            background=SURFACE,
            border_brush=BORDER,
            border_thickness=1,
            corner_radius=8,
            padding=1,
            horizontal_alignment=HorizontalAlignment.Left,
        ):
            with ScrollViewer(
                width=620,
                height=200,
                vertical_scroll_bar_visibility=ScrollBarVisibility.DISABLED,
                horizontal_scroll_bar_visibility=ScrollBarVisibility.AUTO,
                vertical_scroll_mode=ScrollMode.DISABLED,
                horizontal_scroll_mode=ScrollMode.ENABLED,
                is_horizontal_scroll_chaining_enabled=True,
                zoom_mode=ZoomMode.DISABLED,
            ):
                with StackPanel(orientation=Orientation.Horizontal, spacing=10):
                    colors = ("#E8F3FC", "#E6F4EA", "#FFF4CE", "#F0EAFB")
                    for index in range(1, 13):
                        with Border(
                            width=120,
                            height=156,
                            background=colors[(index - 1) % len(colors)],
                            corner_radius=8,
                            padding=(12, 12, 12, 12),
                        ):
                            with StackPanel(
                                orientation=Orientation.Vertical,
                                spacing=4,
                                vertical_alignment=VerticalAlignment.Center,
                            ):
                                TextBlock(
                                    f"卡片 {index:02d}",
                                    font_size=16,
                                    foreground=PASTEL_TEXT,
                                )
                                TextBlock(
                                    "宽行中的卡片",
                                    font_size=11,
                                    foreground=PASTEL_TEXT_SECONDARY,
                                    text_wrapping=True,
                                )


def scrolling_in_both_directions() -> None:
    """固定 460 x 220 的双向滚动区域，10 x 10 的格子同时超出宽度和高度。"""

    with StackPanel(
        orientation=Orientation.Vertical,
        spacing=8,
        max_width=640,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        TextBlock(
            "一个 10 x 10 的方块网格位于固定为 460 x 220 的视口内。内容的宽度和高度都超出了"
            "边框范围，因此两个方向的滚动条都会启用。",
            font_size=12,
            foreground=TEXT_SECONDARY,
            text_wrapping=True,
        )
        with Border(
            background=SURFACE,
            border_brush=BORDER,
            border_thickness=1,
            corner_radius=8,
            padding=1,
            horizontal_alignment=HorizontalAlignment.Left,
        ):
            with ScrollViewer(
                width=460,
                height=220,
                vertical_scroll_bar_visibility=ScrollBarVisibility.AUTO,
                horizontal_scroll_bar_visibility=ScrollBarVisibility.AUTO,
                vertical_scroll_mode=ScrollMode.ENABLED,
                horizontal_scroll_mode=ScrollMode.ENABLED,
                is_vertical_scroll_chaining_enabled=True,
                is_horizontal_scroll_chaining_enabled=True,
                zoom_mode=ZoomMode.DISABLED,
            ):
                colors = ("#E8F3FC", "#E6F4EA", "#FFF4CE", "#F0EAFB")
                with StackPanel(orientation=Orientation.Vertical, spacing=6):
                    for row in range(1, 11):
                        with StackPanel(orientation=Orientation.Horizontal, spacing=6):
                            for column in range(1, 11):
                                with Border(
                                    width=56,
                                    height=30,
                                    background=colors[(row + column) % len(colors)],
                                    corner_radius=4,
                                ):
                                    TextBlock(
                                        f"{row},{column}",
                                        font_size=11,
                                        foreground=PASTEL_TEXT,
                                        horizontal_alignment=HorizontalAlignment.Center,
                                        vertical_alignment=VerticalAlignment.Center,
                                    )


def build_scroll_viewer_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["ScrollViewer"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "垂直滚动视图",
        "垂直滚动视图的视口固定为 360 x 240，内部包含 20 个条目，内容高度明显超出视口，因此会出现垂直滚动条。",
        vertical_scrolling_list,
    )
    ui.example_card(
        "水平滚动视图",
        "水平滚动视图中，12 张 120 像素宽的卡片排成一行，总宽度超出固定为 620 x 200 的视口。",
        horizontal_scrolling_cards,
    )
    ui.example_card(
        "双向滚动",
        "双向滚动视图中的 10 x 10 方块网格在宽度和高度上都超出了固定为 460 x 220 的视口，因此边框内的两个滚动条都会启用。",
        scrolling_in_both_directions,
    )


__all__ = ["build_scroll_viewer_page"]
