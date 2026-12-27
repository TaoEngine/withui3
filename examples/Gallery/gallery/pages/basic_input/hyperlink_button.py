"""HyperlinkButton：外观像超链接，可打开 URI 或响应 Click 事件。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import FontIcon, HyperlinkButton, StackPanel, TextBlock
from withui3.enums import Orientation

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import TEXT_SECONDARY


def navigate_to_a_uri() -> None:
    """设置 NavigateUri 后，点击会在默认浏览器中打开该地址。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        url = "https://learn.microsoft.com/windows/apps/develop/ui/controls/buttons"
        HyperlinkButton("打开 WinUI 按钮指南", navigate_uri=url)
        TextBlock(
            "设置 NavigateUri 后，会在默认浏览器中打开该链接。",
            font_size=12,
            foreground=TEXT_SECONDARY,
            text_wrapping=True,
        )


def handle_the_click_event() -> None:
    """不设置 NavigateUri 时，可以用 Click 事件执行自定义操作。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("尚未执行操作", foreground=TEXT_SECONDARY)

        def click(_sender, _args) -> None:
            output.text = "已点击超链接按钮。"

        HyperlinkButton("执行一个操作", on_click=click)


def icons_and_disabled_state() -> None:
    """超链接按钮可以带图标；禁用后不会响应点击。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        url = "https://learn.microsoft.com/windows/apps/develop/ui/controls/buttons"
        with HyperlinkButton("打开文档", navigate_uri=url):
            FontIcon(glyph="\ue71b")
        HyperlinkButton("禁用的链接", navigate_uri=url, is_enabled=False)
        TextBlock(
            "只有启用的链接才会响应点击。",
            font_size=12,
            foreground=TEXT_SECONDARY,
            text_wrapping=True,
        )


def build_hyperlink_button_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["HyperlinkButton"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "打开指定 URI",
        "设置 NavigateUri 后，点击链接会在默认浏览器中打开该地址。",
        navigate_to_a_uri,
    )
    ui.example_card(
        "处理 Click 事件",
        "不设置 NavigateUri，改为处理 Click 事件，在应用内部执行自定义代码。",
        handle_the_click_event,
    )
    ui.example_card(
        "图标与禁用的链接",
        "FontIcon 可以放在链接文字旁边；将 IsEnabled 设为 False 即可禁用交互。",
        icons_and_disabled_state,
    )


__all__ = ["build_hyperlink_button_page"]
