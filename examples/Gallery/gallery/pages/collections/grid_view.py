"""GridView：图片与标题网格、单选结果、多选汇总和从代码切换选中项。"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from withui3 import Border, Button, GridView, Image, StackPanel, TextBlock
from withui3.enums import (
    HorizontalAlignment,
    Orientation,
    SelectionMode,
    VerticalAlignment,
)

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import BORDER, SURFACE_ALT, TEXT_PRIMARY, TEXT_SECONDARY

# 当前文件位于 examples/Gallery/gallery/pages/collections/，上溯三层到 Gallery/。
# 电台图片随 Gallery 的 assets/radio 保存，示例自身保持自包含。
STATIONS_DIR = Path(__file__).resolve().parents[3] / "assets" / "radio"
STATIONS = (
    (STATIONS_DIR / "安徽交通广播.jpg", "安徽交通广播"),
    (STATIONS_DIR / "安徽生活广播.jpg", "安徽生活广播"),
    (STATIONS_DIR / "安徽音乐广播.jpg", "安徽音乐广播"),
)


def station_grid() -> None:
    """图片 + 标题网格：单选一张电台卡片，并在网格下方显示选中的电台。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock(f"已选电台：{STATIONS[0][1]}", foreground=TEXT_SECONDARY)

        def selection_changed(sender, _args) -> None:
            index = sender.selected_index
            if 0 <= index < len(STATIONS):
                output.text = f"已选电台：{STATIONS[index][1]}"
            else:
                output.text = "已选电台：无"

        # 每个网格项由一张图片和一行标题组成，GridView 自动处理选中外观。
        with GridView(
            width=720,
            height=300,
            selection_mode=SelectionMode.Single,
            on_selection_changed=selection_changed,
        ) as grid_view:
            for source, title in STATIONS:
                with StackPanel(orientation=Orientation.Vertical, spacing=4):
                    Image(source=str(source), width=200, height=200)
                    TextBlock(title)

        grid_view.selected_index = 0


def multiple_selection_grid() -> None:
    """SelectionMode.Multiple：同时选中多张名称卡片，并汇总选中的电台。"""

    names = [title for _source, title in STATIONS]

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("已选电台：无", foreground=TEXT_SECONDARY)

        def selection_changed(sender, _args) -> None:
            # selected_ranges 给出每一段连续选区的起始下标与长度。
            indices: list[int] = []
            for item_range in sender.selected_ranges:
                start = item_range.first_index
                indices.extend(range(start, start + item_range.length))
            chosen = [names[index] for index in sorted(indices) if 0 <= index < len(names)]
            output.text = "已选电台：" + ("、".join(chosen) if chosen else "无")

        with GridView(
            width=720,
            height=140,
            selection_mode=SelectionMode.Multiple,
            on_selection_changed=selection_changed,
        ):
            for name in names:
                with Border(
                    width=200,
                    height=64,
                    background=SURFACE_ALT,
                    border_brush=BORDER,
                    border_thickness=1,
                    corner_radius=6,
                ):
                    TextBlock(
                        name,
                        foreground=TEXT_PRIMARY,
                        horizontal_alignment=HorizontalAlignment.Center,
                        vertical_alignment=VerticalAlignment.Center,
                    )


def selection_from_code() -> None:
    """用按钮修改 SelectedIndex，下方结果通过 SelectionChanged 同步更新。"""

    names = [title for _source, title in STATIONS]

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock(f"已选电台：{names[0]}", foreground=TEXT_SECONDARY)

        def selection_changed(sender, _args) -> None:
            index = sender.selected_index
            if 0 <= index < len(names):
                output.text = f"已选电台：{names[index]}"
            else:
                output.text = "已选电台：无"

        with GridView(
            width=720,
            height=140,
            selection_mode=SelectionMode.Single,
            on_selection_changed=selection_changed,
        ) as grid_view:
            for name in names:
                with Border(
                    width=200,
                    height=64,
                    background=SURFACE_ALT,
                    border_brush=BORDER,
                    border_thickness=1,
                    corner_radius=6,
                ):
                    TextBlock(
                        name,
                        foreground=TEXT_PRIMARY,
                        horizontal_alignment=HorizontalAlignment.Center,
                        vertical_alignment=VerticalAlignment.Center,
                    )

        grid_view.selected_index = 0

        def previous_station(_sender, _args) -> None:
            index = grid_view.selected_index
            if index < 0:
                index = 0
            grid_view.selected_index = (index - 1) % len(names)

        def next_station(_sender, _args) -> None:
            grid_view.selected_index = (grid_view.selected_index + 1) % len(names)

        with StackPanel(orientation=Orientation.Horizontal, spacing=8):
            Button("上一个电台", on_click=previous_station)
            Button("下一个电台", on_click=next_station)


def build_grid_view_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["GridView"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "电台图片网格",
        "每个网格项由一张本地电台图片及其标题组成。选中一张卡片后，"
        "结果标签会随之更新。",
        station_grid,
    )
    ui.example_card(
        "多选",
        "将 SelectionMode 设为 Multiple 即可同时选中多张卡片；"
        "selected_ranges 给出选中的下标，结果标签会把选中的电台名称拼接起来。",
        multiple_selection_grid,
    )
    ui.example_card(
        "从代码切换选中项",
        "点击“上一个电台”或“下一个电台”按钮赋值 SelectedIndex，"
        "以代码方式移动选中项，结果标签会保持同步。",
        selection_from_code,
    )


__all__ = ["build_grid_view_page"]
