"""RepeatButton：按住期间会持续触发 Click 事件。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import RepeatButton, StackPanel, TextBlock
from withui3.enums import Orientation

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import TEXT_SECONDARY


def press_and_hold() -> None:
    """按住按钮时持续计数，松开后停止。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        count = 0
        output = TextBlock("点击次数：0", foreground=TEXT_SECONDARY)

        def repeat(_sender, _args) -> None:
            nonlocal count
            count += 1
            output.text = f"点击次数：{count}"

        RepeatButton("按住不放", on_click=repeat)


def custom_delay_and_interval() -> None:
    """Delay 控制开始重复前的等待时间，Interval 控制之后的触发间隔（毫秒）。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        count = 0
        output = TextBlock("重复次数：0", foreground=TEXT_SECONDARY)

        def repeat(_sender, _args) -> None:
            nonlocal count
            count += 1
            output.text = f"重复次数：{count}"

        with StackPanel(orientation=Orientation.Horizontal, spacing=10):
            RepeatButton(
                "慢速重复（间隔 500 毫秒）",
                delay=400,
                interval=500,
                on_click=repeat,
            )
            RepeatButton(
                "快速重复（间隔 50 毫秒）",
                delay=200,
                interval=50,
                on_click=repeat,
            )


def build_repeat_button_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["RepeatButton"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "按住不放，持续触发",
        "与普通按钮不同，RepeatButton 在被按住期间会不断触发 Click 事件。",
        press_and_hold,
    )
    ui.example_card(
        "控制重复速度",
        "Delay 决定开始重复前要等待多久；Interval 决定之后每次重复之间的间隔（以毫秒为单位）。",
        custom_delay_and_interval,
    )


__all__ = ["build_repeat_button_page"]
