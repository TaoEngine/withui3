"""ToggleSplitButton：主体在开关状态间切换，右侧箭头展开菜单。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import (
    FontIcon,
    MenuFlyout,
    MenuFlyoutItem,
    StackPanel,
    TextBlock,
    ToggleSplitButton,
)
from withui3.enums import Orientation, Placement

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import TEXT_SECONDARY


def toggle_the_primary_action() -> None:
    """点击主体切换开关状态，点击箭头展开菜单执行其它操作。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        state = TextBlock("状态：关", foreground=TEXT_SECONDARY)
        action = TextBlock("上次操作：\u2014", foreground=TEXT_SECONDARY)

        def toggle(sender, _args) -> None:
            state.text = f"状态：{'开' if sender.is_checked else '关'}"

        def choose(sender, _args) -> None:
            action.text = f"上次操作：{sender.text}"

        with (
            ToggleSplitButton("Wi-Fi", on_click=toggle),
            MenuFlyout(placement=Placement.Bottom),
        ):
            MenuFlyoutItem("管理已知网络", on_click=choose)
            MenuFlyoutItem("网络设置", on_click=choose)


def initially_checked_with_icon() -> None:
    """可以设置初始选中状态，并让按钮主体带上 FontIcon。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        state = TextBlock("状态：开", foreground=TEXT_SECONDARY)
        action = TextBlock("上次操作：\u2014", foreground=TEXT_SECONDARY)

        def toggle(sender, _args) -> None:
            state.text = f"状态：{'开' if sender.is_checked else '关'}"

        def choose(sender, _args) -> None:
            action.text = f"上次操作：{sender.text}"

        with ToggleSplitButton("收藏夹", is_checked=True, on_click=toggle):
            FontIcon(glyph="\ue734")
            with MenuFlyout(placement=Placement.Bottom):
                MenuFlyoutItem("显示收藏夹", on_click=choose)
                MenuFlyoutItem("清空收藏夹", on_click=choose)


def build_toggle_split_button_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["ToggleSplitButton"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "切换主体操作",
        "点击主体可以切换 Wi-Fi 的开关状态，点击右侧箭头则展开相关命令菜单。",
        toggle_the_primary_action,
    )
    ui.example_card(
        "初始选中并使用图标",
        "在声明时设置 IsChecked，并为按钮加上 FontIcon；点击右侧箭头仍可展开菜单。",
        initially_checked_with_icon,
    )


__all__ = ["build_toggle_split_button_page"]
