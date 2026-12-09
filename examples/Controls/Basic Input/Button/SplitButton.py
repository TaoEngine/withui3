from withui3.enums import Backdrop, Orientation, Placement

from withui3 import (
    App,
    FontIcon,
    MenuFlyout,
    MenuFlyoutItem,
    SplitButton,
    StackPanel,
    TextBlock,
)


def example_page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        # 用文本显示主体按钮最近一次执行的操作
        output = TextBlock("还没有执行操作")

        def split_button_click(sender, args) -> None:
            output.text = "执行了默认操作"

        # 带文字的拆分按钮：点击主体执行默认操作，点击箭头展开菜单
        with (
            SplitButton("带文字的拆分按钮", on_click=split_button_click),
            MenuFlyout(placement=Placement.Bottom),
        ):
            MenuFlyoutItem("菜单选项1")
            MenuFlyoutItem("菜单选项2")

        # 带图案的拆分按钮
        with SplitButton(on_click=split_button_click):
            FontIcon(glyph="\ue715")
            with MenuFlyout(placement=Placement.Bottom):
                MenuFlyoutItem("菜单选项1")
                MenuFlyoutItem("菜单选项2")

        # 禁用状态的拆分按钮
        SplitButton("点不了的拆分按钮", is_enabled=False)


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "拆分按钮展示"
    app.window_size = (480, 320)

    app.run()
