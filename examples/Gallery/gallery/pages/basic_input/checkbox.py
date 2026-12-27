"""CheckBox：两态、三态、默认选中与禁用状态。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import CheckBox, StackPanel, TextBlock
from withui3.enums import Orientation

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import TEXT_SECONDARY


def two_state_checkbox() -> None:
    """只有选中和未选中两种状态，并输出当前结果。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("输出：未选中", foreground=TEXT_SECONDARY)

        def check(_sender, _args) -> None:
            output.text = "输出：已选中"

        def uncheck(_sender, _args) -> None:
            output.text = "输出：未选中"

        CheckBox(
            "两态复选框",
            on_checked=check,
            on_unchecked=uncheck,
        )


def three_state_checkbox() -> None:
    """三态复选框：选中、未选中和不确定。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("输出：未选中", foreground=TEXT_SECONDARY)

        def check(_sender, _args) -> None:
            output.text = "输出：已选中"

        def uncheck(_sender, _args) -> None:
            output.text = "输出：未选中"

        def indeterminate(_sender, _args) -> None:
            output.text = "输出：不确定"

        CheckBox(
            "三态复选框",
            is_three_state=True,
            on_checked=check,
            on_unchecked=uncheck,
            on_indeterminate=indeterminate,
        )


def initial_and_disabled_states() -> None:
    """初始选中和禁用状态只是原生属性。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        CheckBox("默认选中的复选框", is_checked=True)
        CheckBox("点不了的复选框", is_enabled=False)


def build_checkbox_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["CheckBox"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "两态复选框",
        "复选框让用户勾选或取消一个选项，两种状态都会触发对应事件。",
        two_state_checkbox,
    )
    ui.example_card(
        "三态复选框",
        "设置 IsThreeState 后，除了选中和未选中，还支持不确定状态。",
        three_state_checkbox,
    )
    ui.example_card(
        "初始状态与禁用状态",
        "在声明元素时直接设置 IsChecked 或 IsEnabled 即可。",
        initial_and_disabled_states,
    )


__all__ = ["build_checkbox_page"]
