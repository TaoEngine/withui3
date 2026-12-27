"""RadioButton：从一组互斥的选项中选择一个。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import RadioButton, RadioButtons, StackPanel, TextBlock
from withui3.enums import Orientation

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import TEXT_SECONDARY


def radio_buttons_group() -> None:
    """RadioButtons 容器把多个 RadioButton 组合成一组。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("你选择了：选项 1", foreground=TEXT_SECONDARY)

        def select(sender, _args) -> None:
            output.text = f"你选择了：{sender.content}"

        with RadioButtons(header="选项"):
            RadioButton("选项 1", is_checked=True, on_checked=select)
            RadioButton("选项 2", on_checked=select)
            RadioButton("选项 3", on_checked=select)


def items_from_strings() -> None:
    """直接传入字符串列表作为选项，并用 MaxColumns 规定最多列数。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("你选择了：绿色", foreground=TEXT_SECONDARY)

        def selection_changed(sender, _args) -> None:
            selected = sender.selected_item
            if selected is not None:
                output.text = f"你选择了：{selected}"

        RadioButtons(
            header="喜欢的颜色",
            items=["绿色", "黄色", "白色"],
            selected_index=0,
            max_columns=3,
            on_selection_changed=selection_changed,
        )


def grouped_radio_buttons() -> None:
    """在普通面板中使用 GroupName，把 RadioButton 分成互不影响的组。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        selected = {"size": "中", "color": "蓝色"}
        output = TextBlock("你选择了：中，蓝色", foreground=TEXT_SECONDARY)

        def select(sender, _args) -> None:
            selected[sender.group_name] = sender.content
            output.text = f"你选择了：{selected['size']}，{selected['color']}"

        TextBlock("尺寸", font_size=12, foreground=TEXT_SECONDARY)
        RadioButton("小", group_name="size", on_checked=select)
        RadioButton("中", group_name="size", is_checked=True, on_checked=select)
        RadioButton("大", group_name="size", on_checked=select)
        TextBlock("颜色", font_size=12, foreground=TEXT_SECONDARY)
        RadioButton("红色", group_name="color", on_checked=select)
        RadioButton("蓝色", group_name="color", is_checked=True, on_checked=select)


def build_radio_button_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["RadioButton"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "一组单选按钮",
        "RadioButtons 把一组互斥的 RadioButton 组合在一起，并统一管理选中状态。",
        radio_buttons_group,
    )
    ui.example_card(
        "用字符串提供选项",
        "把字符串列表传给 Items，用 SelectedIndex 指定默认选中项，并用 MaxColumns 让选项按列排布。",
        items_from_strings,
    )
    ui.example_card(
        "直接对单选按钮分组",
        "当 RadioButton 放在普通面板中时，为每组设置不同的 GroupName，各组之间就不会互相影响。",
        grouped_radio_buttons,
    )


__all__ = ["build_radio_button_page"]
