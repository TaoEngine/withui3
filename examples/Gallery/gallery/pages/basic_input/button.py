"""Button：标准按钮、强调/低调样式、图标与尺寸。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import Button, FontIcon, StackPanel, TextBlock
from withui3.enums import HorizontalAlignment, Orientation
from withui3.styles import ButtonStyle

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import TEXT_SECONDARY


def standard_button() -> None:
    """点击普通按钮，并显示事件处理结果。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("你点击了：\u2014", foreground=TEXT_SECONDARY)

        def button_click(sender, _args) -> None:
            output.text = f"你点击了：{sender.content}"

        Button("普通按钮", on_click=button_click, horizontal_alignment=HorizontalAlignment.Left)


def accent_and_subtle_buttons() -> None:
    """内置按钮样式，以及禁用状态。"""

    with StackPanel(orientation=Orientation.Horizontal, spacing=10):
        Button("强调色按钮", style=ButtonStyle.Accent)
        Button("低调按钮", style=ButtonStyle.Subtle)
        Button("禁用按钮", is_enabled=False)


def buttons_with_icons() -> None:
    """按钮中可以包含图标；字符串内容和 FontIcon 会自动并排。"""

    with StackPanel(orientation=Orientation.Horizontal, spacing=10):
        with Button("保存"):
            FontIcon(glyph="\ue74e")
        with Button("收藏"):
            FontIcon(glyph="\ue734")


def button_sizes() -> None:
    """按钮的尺寸由内容、内边距或最小宽度共同决定。"""

    with StackPanel(orientation=Orientation.Horizontal, spacing=10):
        Button("紧凑", padding=(10, 4, 10, 4))
        Button("默认")
        Button("宽按钮", min_width=180)


def build_button_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["Button"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "最简单的按钮",
        "带文字内容的按钮，点击后会通过 Click 事件更新下方输出。",
        standard_button,
    )
    ui.example_card(
        "内置按钮样式",
        "强调色样式（Accent）适合主要操作，低调样式（Subtle）适合次要操作，也可以直接禁用按钮。",
        accent_and_subtle_buttons,
    )
    ui.example_card(
        "带图标的按钮",
        "按钮文字旁可以显示图标；把 FontIcon 放进 with 块，withui3 会自动把图标和文字排成一行。",
        buttons_with_icons,
    )
    ui.example_card(
        "按钮尺寸",
        "通过内边距和最小宽度，让原生按钮适应紧凑或宽大的布局。",
        button_sizes,
    )


__all__ = ["build_button_page"]
