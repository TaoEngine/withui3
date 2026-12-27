"""Grid：用声明式 rows/columns 与 grid_row/grid_column 定位单元格，并演示跨列与跨行。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import Border, Grid, StackPanel, TextBlock
from withui3.enums import HorizontalAlignment, Orientation, VerticalAlignment

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import ACCENT_FILL

# 固定浅色 pastel 单元格上的文字显式使用深色，避免深色主题下白字看不清。
PASTEL_TEXT = "#1B1B1B"
PASTEL_TEXT_SECONDARY = "#5F5F5F"
# 实心强调色块上的文字使用 WinUI 主题画刷：浅色主题为白色，深色主题为黑色。
TEXT_ON_ACCENT = "@TextOnAccentFillColorPrimaryBrush"


def rows_and_columns() -> None:
    """用 rows 与 columns 定义轨迹，再给每个子元素写 grid_row 和 grid_column。"""

    with Grid(
        width=560,
        height=210,
        rows=("*", "*", "*"),
        columns=("1*", "2*"),
        column_spacing=10,
        row_spacing=10,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        backgrounds = (
            "#E8F3FC",
            "#E6F4EA",
            "#FFF4CE",
            "#F0EAFB",
            "#FDE7E9",
            "#E5F6F8",
        )
        headings = ("Star 1 倍", "Star 2 倍")
        for row_index in range(3):
            for column_index in range(2):
                with Border(
                    background=backgrounds[row_index * 2 + column_index],
                    corner_radius=8,
                    padding=(12, 8, 12, 8),
                    grid_row=row_index,
                    grid_column=column_index,
                ):
                    with StackPanel(
                        orientation=Orientation.Vertical,
                        spacing=4,
                        vertical_alignment=VerticalAlignment.Center,
                    ):
                        TextBlock(
                            f"第 {row_index} 行，第 {column_index} 列",
                            font_size=13,
                            foreground=PASTEL_TEXT,
                        )
                        TextBlock(
                            headings[column_index],
                            font_size=11,
                            foreground=PASTEL_TEXT_SECONDARY,
                        )


def column_spanning() -> None:
    """表头横跨三列，另一块横跨两列；其余单元格各占一列。"""

    with Grid(
        width=560,
        height=200,
        rows=("*", "*", "*"),
        columns=("*", "*", "*"),
        column_spacing=8,
        row_spacing=8,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        # (行, 列, 行跨度, 列跨度, 文案, 背景, 前景)
        cells = (
            (0, 0, 1, 3, "该表头横跨全部三列", ACCENT_FILL, TEXT_ON_ACCENT),
            (1, 0, 1, 1, "第 0 列", "#E8F3FC", PASTEL_TEXT),
            (1, 1, 1, 2, "第 1-2 列", "#E6F4EA", PASTEL_TEXT),
            (2, 0, 1, 1, "第 0 列", "#FFF4CE", PASTEL_TEXT),
            (2, 1, 1, 1, "第 1 列", "#F0EAFB", PASTEL_TEXT),
            (2, 2, 1, 1, "第 2 列", "#FDE7E9", PASTEL_TEXT),
        )
        for (
            row_index,
            column_index,
            row_span,
            column_span,
            label,
            background,
            foreground,
        ) in cells:
            with Border(
                background=background,
                corner_radius=8,
                padding=(10, 8, 10, 8),
                grid_row=row_index,
                grid_column=column_index,
                grid_row_span=row_span,
                grid_column_span=column_span,
            ):
                TextBlock(
                    label,
                    font_size=13,
                    foreground=foreground,
                    text_wrapping=True,
                    horizontal_alignment=HorizontalAlignment.Center,
                    vertical_alignment=VerticalAlignment.Center,
                )


def row_spanning() -> None:
    """左侧一块竖向跨三行，右侧三块各占一行，共同填满网格。"""

    with Grid(
        width=560,
        height=210,
        rows=("*", "*", "*"),
        columns=("1*", "2*"),
        column_spacing=8,
        row_spacing=8,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        with Border(
            background=ACCENT_FILL,
            corner_radius=8,
            padding=(12, 10, 12, 10),
            grid_row=0,
            grid_column=0,
            grid_row_span=3,
        ):
            TextBlock(
                "跨 3 行",
                font_size=15,
                foreground=TEXT_ON_ACCENT,
                text_wrapping=True,
                horizontal_alignment=HorizontalAlignment.Center,
                vertical_alignment=VerticalAlignment.Center,
            )

        backgrounds = ("#E8F3FC", "#E6F4EA", "#FFF4CE")
        for row_index in range(3):
            with Border(
                background=backgrounds[row_index],
                corner_radius=8,
                padding=(12, 8, 12, 8),
                grid_row=row_index,
                grid_column=1,
            ):
                TextBlock(
                    f"第 {row_index} 行，第 1 列",
                    font_size=13,
                    foreground=PASTEL_TEXT,
                    horizontal_alignment=HorizontalAlignment.Center,
                    vertical_alignment=VerticalAlignment.Center,
                )


def build_grid_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["Grid"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "行与列",
        "rows 和 columns 元组定义网格的行列，grid_row 和 grid_column 则把每个子元素放入对应单元格。",
        rows_and_columns,
    )
    ui.example_card(
        "跨列",
        "设置 grid_column_span，让表头占满整行，并让一个色块横跨三列中的两列。",
        column_spanning,
    )
    ui.example_card(
        "跨行",
        "通过 grid_row_span 让一个高色块跨满三行，同时由三个较矮的色块填满第二列。",
        row_spanning,
    )


__all__ = ["build_grid_page"]
