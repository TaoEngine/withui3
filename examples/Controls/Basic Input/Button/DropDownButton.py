from withui3.enums import Backdrop, Orientation, Placement

from withui3 import (
    App,
    DropDownButton,
    FontIcon,
    MenuFlyout,
    MenuFlyoutItem,
    StackPanel,
)


def example_page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        # 最简单的下拉按钮带文字
        with (
            DropDownButton(content="最简单的下拉按钮"),
            MenuFlyout(placement=Placement.Bottom),
        ):
            MenuFlyoutItem(text="下拉菜单1")
            MenuFlyoutItem("下拉菜单2")

        # 带图案的下拉按钮带文字
        with DropDownButton(content="带图案的下拉按钮"):
            FontIcon(glyph="\ue715")
            with MenuFlyout(placement=Placement.Bottom):
                with MenuFlyoutItem("下拉菜单1"):
                    FontIcon(glyph="\ue715")
                with MenuFlyoutItem("下拉菜单2"):
                    FontIcon(glyph="\ue715")


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "下拉按钮展示"
    app.window_size = (480, 320)

    app.run()
