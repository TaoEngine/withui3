"""DropDownButton：点击后展开菜单并从中选择一项命令。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import (
    DropDownButton,
    FontIcon,
    MenuFlyout,
    MenuFlyoutItem,
    StackPanel,
    TextBlock,
)
from withui3.enums import Orientation, Placement

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import TEXT_SECONDARY


def simple_drop_down_button() -> None:
    """点击按钮展开菜单，选择一项后在输出文本中显示结果。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("你选择了：\u2014", foreground=TEXT_SECONDARY)

        def choose(sender, _args) -> None:
            output.text = f"你选择了：{sender.text}"

        with (
            DropDownButton("选择一种颜色"),
            MenuFlyout(placement=Placement.Bottom),
        ):
            MenuFlyoutItem("红色", on_click=choose)
            MenuFlyoutItem("绿色", on_click=choose)
            MenuFlyoutItem("蓝色", on_click=choose)


def drop_down_button_with_icons() -> None:
    """按钮主体和菜单项都可以包含 FontIcon。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("上次操作：\u2014", foreground=TEXT_SECONDARY)

        def choose(sender, _args) -> None:
            output.text = f"上次操作：{sender.text}"

        with DropDownButton("保存选项"):
            FontIcon(glyph="\ue74e")
            with MenuFlyout(placement=Placement.Bottom):
                with MenuFlyoutItem("保存副本", on_click=choose):
                    FontIcon(glyph="\ue74e")
                with MenuFlyoutItem("添加到收藏", on_click=choose):
                    FontIcon(glyph="\ue734")


def menu_items_change_other_content() -> None:
    """菜单项的回调可以修改页面上的其它控件。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        zoom = TextBlock("缩放：100%", foreground=TEXT_SECONDARY)
        output = TextBlock("上次操作：\u2014", foreground=TEXT_SECONDARY)

        def set_zoom_125(_sender, _args) -> None:
            zoom.text = "缩放：125%"
            output.text = "上次操作：将缩放设为 125%"

        def set_zoom_75(_sender, _args) -> None:
            zoom.text = "缩放：75%"
            output.text = "上次操作：将缩放设为 75%"

        def reset_zoom(_sender, _args) -> None:
            zoom.text = "缩放：100%"
            output.text = "上次操作：将缩放重置为 100%"

        with (
            DropDownButton("缩放"),
            MenuFlyout(placement=Placement.Bottom),
        ):
            MenuFlyoutItem("将缩放设为 125%", on_click=set_zoom_125)
            MenuFlyoutItem("将缩放设为 75%", on_click=set_zoom_75)
            MenuFlyoutItem("将缩放重置为 100%", on_click=reset_zoom)


def build_drop_down_button_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["DropDownButton"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "简单的下拉按钮",
        "点击按钮展开菜单；选择菜单项会触发 MenuFlyoutItem 的 Click 事件，并更新下方输出。",
        simple_drop_down_button,
    )
    ui.example_card(
        "带图标的下拉按钮",
        "可以在按钮或各个菜单项中添加 FontIcon，让命令更容易辨认。",
        drop_down_button_with_icons,
    )
    ui.example_card(
        "用菜单项更新其它控件",
        "MenuFlyoutItem 的处理程序就是普通的 Python 回调，因此可以修改页面上的任意控件。",
        menu_items_change_other_content,
    )


__all__ = ["build_drop_down_button_page"]
