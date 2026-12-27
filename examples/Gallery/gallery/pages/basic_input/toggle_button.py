"""ToggleButton：在选中与未选中状态之间切换的按钮。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import StackPanel, TextBlock, ToggleButton
from withui3.enums import Orientation

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import TEXT_SECONDARY


def toggle_with_click_event() -> None:
    """点击按钮后读取 IsChecked，并更新输出文本。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("状态：关", foreground=TEXT_SECONDARY)

        def click(sender, _args) -> None:
            output.text = f"状态：{'开' if sender.is_checked else '关'}"

        ToggleButton("点我切换", on_click=click)


def checked_and_unchecked_events() -> None:
    """用 Checked 和 Unchecked 事件响应状态变化，初始选中状态同样生效。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("输出：已选中", foreground=TEXT_SECONDARY)

        def check(_sender, _args) -> None:
            output.text = "输出：已选中"

        def uncheck(_sender, _args) -> None:
            output.text = "输出：未选中"

        ToggleButton(
            "默认打开的切换按钮",
            is_checked=True,
            on_checked=check,
            on_unchecked=uncheck,
        )


def three_state_toggle_button() -> None:
    """IsThreeState=True 时，按钮除选中和未选中外还支持不确定状态。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("状态：未选中", foreground=TEXT_SECONDARY)

        def click(sender, _args) -> None:
            state = sender.is_checked
            if state is None:
                label = "不确定"
            elif state:
                label = "已选中"
            else:
                label = "未选中"
            output.text = f"状态：{label}"

        ToggleButton(
            "三态切换按钮",
            is_three_state=True,
            on_click=click,
        )


def build_toggle_button_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["ToggleButton"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "在 Click 事件中读取状态",
        "ToggleButton 用起来像复选框：在 Click 处理程序中读取 IsChecked，即可知道切换后的新状态。",
        toggle_with_click_event,
    )
    ui.example_card(
        "Checked 与 Unchecked 事件",
        "如果只需要响应状态变化，可以处理 Checked 和 Unchecked 事件。这个按钮初始处于选中状态。",
        checked_and_unchecked_events,
    )
    ui.example_card(
        "三态切换按钮",
        "设置 IsThreeState 后，除了选中和未选中，还会多出一个不确定状态。",
        three_state_toggle_button,
    )


__all__ = ["build_toggle_button_page"]
