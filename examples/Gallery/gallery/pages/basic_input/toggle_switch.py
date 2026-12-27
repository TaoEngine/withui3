"""ToggleSwitch：简单开关、标题与状态内容，以及禁用状态。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import StackPanel, TextBlock, ToggleSwitch
from withui3.enums import Orientation

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import TEXT_SECONDARY


def simple_toggle_switch() -> None:
    """切换开关，并通过 Toggled 输出当前状态。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("状态：关", foreground=TEXT_SECONDARY)

        def toggled(sender, _args) -> None:
            output.text = f"状态：{'开' if sender.is_on else '关'}"

        ToggleSwitch(on_toggled=toggled)


def toggle_switch_with_header() -> None:
    """自定义标题和开/关时显示的内容，初始为开启。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("状态：开", foreground=TEXT_SECONDARY)

        def toggled(sender, _args) -> None:
            output.text = f"状态：{'开' if sender.is_on else '关'}"

        ToggleSwitch(
            header="切换工作状态",
            off_content="未工作",
            on_content="工作中",
            is_on=True,
            on_toggled=toggled,
        )


def disabled_toggle_switch() -> None:
    """禁用的开关无法切换。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        ToggleSwitch(
            header="禁用的切换开关",
            off_content="不可用",
            on_content="可用",
            is_enabled=False,
        )


def build_toggle_switch_page(
    navigate: Callable[[str], None] | None = None,
) -> None:
    """构建 ToggleSwitch 页面。"""

    page = PAGE_LOOKUP["ToggleSwitch"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "简单开关",
        "切换开关即可改变状态；Toggled 会报告新的状态。",
        simple_toggle_switch,
    )
    ui.example_card(
        "自定义标题与状态内容",
        "Header、OnContent 和 OffContent 用于说明开关控制的内容以及两种状态各自的含义。",
        toggle_switch_with_header,
    )
    ui.example_card(
        "禁用的切换开关",
        "将 IsEnabled 设为 false 可显示一个无法切换的开关。",
        disabled_toggle_switch,
    )


__all__ = ["build_toggle_switch_page"]
