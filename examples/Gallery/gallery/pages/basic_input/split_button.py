"""SplitButton：主体执行默认操作，右侧箭头展开菜单。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import (
    FontIcon,
    MenuFlyout,
    MenuFlyoutItem,
    SplitButton,
    StackPanel,
    TextBlock,
)
from withui3.enums import Orientation, Placement

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import TEXT_SECONDARY


def primary_action_and_menu() -> None:
    """点击主体执行默认操作，点击箭头展开菜单；两者都会更新输出。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("上次操作：\u2014", foreground=TEXT_SECONDARY)

        def save(_sender, _args) -> None:
            output.text = "上次操作：保存"

        def choose(sender, _args) -> None:
            output.text = f"上次操作：{sender.text}"

        with (
            SplitButton("保存", on_click=save),
            MenuFlyout(placement=Placement.Bottom),
        ):
            MenuFlyoutItem("另存为", on_click=choose)
            MenuFlyoutItem("保存副本", on_click=choose)


def button_and_menu_icons() -> None:
    """主体内容和菜单项都可以包含 FontIcon。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("上次操作：\u2014", foreground=TEXT_SECONDARY)

        def save(_sender, _args) -> None:
            output.text = "上次操作：保存"

        def choose(sender, _args) -> None:
            output.text = f"上次操作：{sender.text}"

        with SplitButton("保存", on_click=save):
            FontIcon(glyph="\ue74e")
            with MenuFlyout(placement=Placement.Bottom):
                with MenuFlyoutItem("保存副本", on_click=choose):
                    FontIcon(glyph="\ue74e")
                with MenuFlyoutItem("添加到收藏", on_click=choose):
                    FontIcon(glyph="\ue734")


def build_split_button_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["SplitButton"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "主体操作与菜单",
        "点击按钮主体执行保存操作，或点击右侧箭头从 MenuFlyout 中选择其它命令。",
        primary_action_and_menu,
    )
    ui.example_card(
        "按钮与菜单项图标",
        "FontIcon 既可以用在按钮主体中，也可以设置为各个 MenuFlyoutItem 的 Icon。",
        button_and_menu_icons,
    )


__all__ = ["build_split_button_page"]
