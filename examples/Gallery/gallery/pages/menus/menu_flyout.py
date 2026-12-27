"""MenuFlyout：挂载在按钮上的轻量命令菜单，支持文本与图标菜单项。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import (
    Button,
    DropDownButton,
    FontIcon,
    MenuFlyout,
    MenuFlyoutItem,
    StackPanel,
    TextBlock,
)
from withui3.enums import HorizontalAlignment, Orientation, Placement

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import TEXT_SECONDARY


def basic_menu_flyout() -> None:
    """点击普通按钮展开菜单，选择菜单项后更新输出文字。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("尚未选择命令。", foreground=TEXT_SECONDARY)

        def select_command(sender, _args) -> None:
            output.text = f"已选命令：{sender.text}"

        # MenuFlyout 写在 Button 的 with 块里，会挂到 Button 的 flyout 属性上。
        with (
            Button("显示命令", horizontal_alignment=HorizontalAlignment.Left),
            MenuFlyout(placement=Placement.Bottom),
        ):
            MenuFlyoutItem("打开", on_click=select_command)
            MenuFlyoutItem("保存", on_click=select_command)
            MenuFlyoutItem("关闭", on_click=select_command)


def menu_items_with_icons() -> None:
    """菜单项可以带图标：在 MenuFlyoutItem 的 with 块内声明 FontIcon。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("尚未选择项目命令。", foreground=TEXT_SECONDARY)

        def select_command(sender, _args) -> None:
            output.text = f"已选命令：{sender.text}"

        with (
            Button("项目菜单", horizontal_alignment=HorizontalAlignment.Left),
            MenuFlyout(placement=Placement.Bottom),
        ):
            with MenuFlyoutItem("保存", on_click=select_command):
                FontIcon(glyph="\ue74e")
            with MenuFlyoutItem("添加到收藏夹", on_click=select_command):
                FontIcon(glyph="\ue734")
            with MenuFlyoutItem("返回主页", on_click=select_command):
                FontIcon(glyph="\ue80f")


def dropdown_button_menu() -> None:
    """DropDownButton 点击后会自动展开挂载的 MenuFlyout。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("尚未选择导出格式。", foreground=TEXT_SECONDARY)

        def select_format(sender, _args) -> None:
            output.text = f"导出格式：{sender.text}"

        with (
            DropDownButton("选择导出格式", horizontal_alignment=HorizontalAlignment.Left),
            MenuFlyout(placement=Placement.Bottom),
        ):
            MenuFlyoutItem("CSV", on_click=select_format)
            MenuFlyoutItem("JSON", on_click=select_format)
            MenuFlyoutItem("PDF", on_click=select_format)


def build_menu_flyout_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["MenuFlyout"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "简单的菜单浮出控件",
        "把菜单浮出控件挂到按钮上，即可提供一组简短命令；"
        "选择菜单项后，下方的输出文字会随之更新。",
        basic_menu_flyout,
    )
    ui.example_card(
        "带图标的菜单项",
        "在 MenuFlyoutItem 的 with 块内声明 FontIcon，即可在命令文字旁显示图标。",
        menu_items_with_icons,
    )
    ui.example_card(
        "带菜单浮出控件的下拉按钮",
        "点击下拉按钮时，它会自动展开挂载的菜单浮出控件。",
        dropdown_button_menu,
    )


__all__ = ["build_menu_flyout_page"]
