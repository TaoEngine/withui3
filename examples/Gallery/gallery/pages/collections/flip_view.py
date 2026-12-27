"""FlipView：轮播本地电台图片，演示水平/垂直方向以及从代码切换页面。"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from withui3 import Border, Button, FlipView, Image, StackPanel, TextBlock
from withui3.enums import HorizontalAlignment, Orientation, VerticalAlignment

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import TEXT_SECONDARY

# 当前文件位于 examples/Gallery/gallery/pages/collections/，上溯三层到 Gallery/。
# 电台图片随 Gallery 的 assets/radio 保存，示例自身保持自包含。
STATIONS_DIR = Path(__file__).resolve().parents[3] / "assets" / "radio"
STATIONS = (
    (STATIONS_DIR / "安徽交通广播.jpg", "安徽交通广播"),
    (STATIONS_DIR / "安徽生活广播.jpg", "安徽生活广播"),
    (STATIONS_DIR / "安徽音乐广播.jpg", "安徽音乐广播"),
)


def basic_flip_view() -> None:
    """横向 FlipView：每次显示一张本地电台图片，并同步显示当前电台名称。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock(f"当前显示：{STATIONS[0][1]}", foreground=TEXT_SECONDARY)

        def selection_changed(sender, _args) -> None:
            index = sender.selected_index
            if 0 <= index < len(STATIONS):
                output.text = f"当前显示：{STATIONS[index][1]}"

        # 三张图片直接作为 FlipView 的 item，用左右箭头即可翻页。
        with FlipView(
            width=360,
            height=360,
            on_selection_changed=selection_changed,
        ) as flip_view:
            for source, _title in STATIONS:
                Image(source=str(source))

        # 显式选中第一项，让选中状态与输出文字一开始就保持一致。
        flip_view.selected_index = 0


def vertical_flip_view() -> None:
    """纵向 FlipView：items 面板换成纵向 StackPanel，上下翻看同一组图片。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock(f"当前显示：{STATIONS[0][1]}", foreground=TEXT_SECONDARY)

        def selection_changed(sender, _args) -> None:
            index = sender.selected_index
            if 0 <= index < len(STATIONS):
                output.text = f"当前显示：{STATIONS[index][1]}"

        with FlipView(
            width=360,
            height=360,
            orientation=Orientation.Vertical,
            on_selection_changed=selection_changed,
        ) as flip_view:
            for source, _title in STATIONS:
                Image(source=str(source))

        flip_view.selected_index = 0


def programmatic_flip_view() -> None:
    """用按钮修改 SelectedIndex，从代码切换到上一页或下一页。"""

    pages = (
        ("第一页", "#005FB8"),
        ("第二页", "#0F6CBD"),
        ("第三页", "#3A96DD"),
    )

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock(
            f"当前页面：{pages[0][0]}（第 1 页，共 {len(pages)} 页）",
            foreground=TEXT_SECONDARY,
        )

        def selection_changed(sender, _args) -> None:
            index = sender.selected_index
            if 0 <= index < len(pages):
                output.text = (
                    f"当前页面：{pages[index][0]}"
                    f"（第 {index + 1} 页，共 {len(pages)} 页）"
                )

        # FlipView 的 item 不一定是图片，这里放三张带文字的彩色页面。
        with FlipView(
            width=360,
            height=140,
            on_selection_changed=selection_changed,
        ) as flip_view:
            for title, color in pages:
                with Border(background=color, corner_radius=8):
                    TextBlock(
                        title,
                        font_size=20,
                        foreground="white",
                        horizontal_alignment=HorizontalAlignment.Center,
                        vertical_alignment=VerticalAlignment.Center,
                    )

        flip_view.selected_index = 0

        def previous_page(_sender, _args) -> None:
            flip_view.selected_index = (flip_view.selected_index - 1) % len(pages)

        def next_page(_sender, _args) -> None:
            flip_view.selected_index = (flip_view.selected_index + 1) % len(pages)

        with StackPanel(orientation=Orientation.Horizontal, spacing=8):
            Button("上一页", on_click=previous_page)
            Button("下一页", on_click=next_page)


def build_flip_view_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["FlipView"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "横向 FlipView",
        "FlipView 一次只显示一个项目。用内置箭头即可翻看三张本地电台图片，"
        "上方标签会同步显示当前电台。",
        basic_flip_view,
    )
    ui.example_card(
        "纵向 FlipView",
        "将 orientation 设为 Vertical，即可上下翻页而不是左右翻页。",
        vertical_flip_view,
    )
    ui.example_card(
        "从代码切换页面",
        "FlipView 的项目可以是任意内容。点击“上一页”或“下一页”按钮赋值 "
        "SelectedIndex，无需内置箭头也能切换当前页面。",
        programmatic_flip_view,
    )


__all__ = ["build_flip_view_page"]
