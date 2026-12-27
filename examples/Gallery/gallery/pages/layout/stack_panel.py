"""StackPanel：垂直与水平排列、spacing 间距，以及子元素对齐组合。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import Border, StackPanel, TextBlock
from withui3.enums import HorizontalAlignment, Orientation, VerticalAlignment

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import BORDER, SURFACE, TEXT_SECONDARY

# 固定浅色 pastel 块上的文字显式使用深色，避免深色主题下白字看不清。
PASTEL_TEXT = "#1B1B1B"


def vertical_stack_panel() -> None:
    """垂直 StackPanel 从上到下排列彩色小块，spacing 控制相邻间距。"""

    with StackPanel(
        orientation=Orientation.Vertical,
        spacing=8,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        for label, background in (
            ("第一项", "#E8F3FC"),
            ("第二项", "#E6F4EA"),
            ("第三项", "#FFF4CE"),
            ("第四项", "#F0EAFB"),
        ):
            with Border(
                width=220,
                height=36,
                background=background,
                corner_radius=6,
            ):
                TextBlock(
                    label,
                    font_size=13,
                    foreground=PASTEL_TEXT,
                    horizontal_alignment=HorizontalAlignment.Center,
                    vertical_alignment=VerticalAlignment.Center,
                )


def horizontal_stack_panel() -> None:
    """水平 StackPanel 从左到右排列彩色小块，spacing 控制相邻间距。"""

    with StackPanel(
        orientation=Orientation.Horizontal,
        spacing=10,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        for label, background in (
            ("一", "#E8F3FC"),
            ("二", "#E6F4EA"),
            ("三", "#FFF4CE"),
            ("四", "#F0EAFB"),
            ("五", "#FDE7E9"),
        ):
            with Border(
                width=72,
                height=44,
                background=background,
                corner_radius=8,
            ):
                TextBlock(
                    label,
                    font_size=13,
                    foreground=PASTEL_TEXT,
                    horizontal_alignment=HorizontalAlignment.Center,
                    vertical_alignment=VerticalAlignment.Center,
                )


def horizontal_alignment_example() -> None:
    """垂直 StackPanel 中，子元素通过 HorizontalAlignment 靠左、居中或靠右。"""

    with StackPanel(
        orientation=Orientation.Vertical,
        spacing=10,
        width=420,
        background=SURFACE,
        border_brush=BORDER,
        border_thickness=1,
        corner_radius=8,
        padding=(16, 14, 16, 14),
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        TextBlock(
            "垂直堆栈面板中子元素的对齐方式",
            font_size=12,
            foreground=TEXT_SECONDARY,
            text_wrapping=True,
        )
        for label, background, alignment in (
            ("靠左", "#E8F3FC", HorizontalAlignment.Left),
            ("居中", "#E6F4EA", HorizontalAlignment.Center),
            ("靠右", "#FFF4CE", HorizontalAlignment.Right),
        ):
            with Border(
                width=130,
                height=32,
                background=background,
                corner_radius=6,
                horizontal_alignment=alignment,
            ):
                TextBlock(
                    label,
                    font_size=13,
                    foreground=PASTEL_TEXT,
                    horizontal_alignment=HorizontalAlignment.Center,
                    vertical_alignment=VerticalAlignment.Center,
                )


def vertical_alignment_example() -> None:
    """固定高度的水平 StackPanel 中，子元素通过 VerticalAlignment 靠上、居中或靠下。"""

    with StackPanel(
        orientation=Orientation.Horizontal,
        spacing=14,
        width=420,
        height=124,
        background=SURFACE,
        border_brush=BORDER,
        border_thickness=1,
        corner_radius=8,
        padding=(16, 12, 16, 12),
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        for label, background, alignment in (
            ("靠上", "#E8F3FC", VerticalAlignment.Top),
            ("居中", "#E6F4EA", VerticalAlignment.Center),
            ("靠下", "#FFF4CE", VerticalAlignment.Bottom),
        ):
            with Border(
                width=96,
                height=36,
                background=background,
                corner_radius=6,
                vertical_alignment=alignment,
            ):
                TextBlock(
                    label,
                    font_size=13,
                    foreground=PASTEL_TEXT,
                    horizontal_alignment=HorizontalAlignment.Center,
                    vertical_alignment=VerticalAlignment.Center,
                )


def build_stack_panel_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["StackPanel"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "垂直堆栈面板",
        "Orientation.Vertical 将彩色块从上到下依次堆叠，块与块之间的间距为 8 像素。",
        vertical_stack_panel,
    )
    ui.example_card(
        "水平堆栈面板",
        "Orientation.Horizontal 将彩色块排成一行，块与块之间的间距为 10 像素。",
        horizontal_stack_panel,
    )
    ui.example_card(
        "水平对齐子元素",
        "在垂直堆栈面板中，子元素的 HorizontalAlignment 可以让它靠左、居中或靠右。",
        horizontal_alignment_example,
    )
    ui.example_card(
        "垂直对齐子元素",
        "在高度固定的水平堆栈面板中，子元素的 VerticalAlignment 可以让它靠上、居中或靠下。",
        vertical_alignment_example,
    )


__all__ = ["build_stack_panel_page"]
