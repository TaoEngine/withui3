"""ComboBox：单项选择、可编辑输入、默认选中与禁用状态。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import ComboBox, StackPanel, TextBlock
from withui3.enums import HorizontalAlignment, Orientation

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import TEXT_SECONDARY


def combo_box_with_selection() -> None:
    """从下拉列表选择一个颜色，并输出当前选中项。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("选中的颜色：\u2014", foreground=TEXT_SECONDARY)

        def selection_changed(sender, _args) -> None:
            output.text = f"选中的颜色：{sender.selected_item}"

        ComboBox(
            header="颜色",
            placeholder_text="选择一种颜色",
            items=["蓝色", "绿色", "红色", "黄色"],
            max_width=220,
            horizontal_alignment=HorizontalAlignment.Left,
            on_selection_changed=selection_changed,
        )


def editable_combo_box() -> None:
    """可编辑的 ComboBox：允许输入列表中没有的内容，按回车提交。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("输入的字体大小：\u2014", foreground=TEXT_SECONDARY)

        def text_submitted(sender, _args) -> None:
            output.text = f"输入的字体大小：{sender.text}"

        ComboBox(
            header="字体大小",
            placeholder_text="输入字体大小",
            items=["10", "12", "14", "16"],
            is_editable=True,
            max_width=220,
            horizontal_alignment=HorizontalAlignment.Left,
            on_text_submitted=text_submitted,
        )


def preselected_and_disabled_combos() -> None:
    """展示默认选中项，以及不可操作的禁用状态。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=12):
        output = TextBlock("选中的项：第二项", foreground=TEXT_SECONDARY)

        def selection_changed(sender, _args) -> None:
            output.text = f"选中的项：{sender.selected_item}"

        ComboBox(
            header="默认选中",
            items=["第一项", "第二项", "第三项"],
            selected_index=1,
            max_width=220,
            horizontal_alignment=HorizontalAlignment.Left,
            on_selection_changed=selection_changed,
        )
        ComboBox(
            header="禁用的下拉框",
            placeholder_text="不可用",
            items=["选项1", "选项2"],
            max_width=220,
            horizontal_alignment=HorizontalAlignment.Left,
            is_enabled=False,
        )


def build_combo_box_page(navigate: Callable[[str], None] | None = None) -> None:
    """构建 ComboBox 页面。"""

    page = PAGE_LOOKUP["ComboBox"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "带选择事件的下拉框",
        "下拉框只显示当前选中的项，从而节省屏幕空间；SelectionChanged 会报告用户的选择。",
        combo_box_with_selection,
    )
    ui.example_card(
        "可编辑的下拉框",
        "设置 IsEditable 后，用户可以输入列表中没有的值；TextSubmitted 会报告提交的文本。",
        editable_combo_box,
    )
    ui.example_card(
        "默认选中与禁用状态",
        "设置 SelectedIndex 可预先选中某一项；将 IsEnabled 设为 false 可禁用控件。",
        preselected_and_disabled_combos,
    )


__all__ = ["build_combo_box_page"]
