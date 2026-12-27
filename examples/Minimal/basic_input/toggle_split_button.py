from __future__ import annotations

from withui3.enums import Backdrop, Orientation, Placement

from withui3 import (
    App,
    FontIcon,
    MenuFlyout,
    MenuFlyoutItem,
    StackPanel,
    TextBlock,
    ToggleSplitButton,
)


def example_page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        state_text = TextBlock("状态：关")

        def toggle_split_button_click(sender, args) -> None:
            state_text.text = f"状态：{'开' if sender.is_checked else '关'}"

        with (
            ToggleSplitButton(
                "带文字的切换拆分按钮",
                on_click=toggle_split_button_click,
            ),
            MenuFlyout(placement=Placement.Bottom),
        ):
            MenuFlyoutItem("菜单选项1")
            MenuFlyoutItem("菜单选项2")

        with ToggleSplitButton(on_click=toggle_split_button_click):
            FontIcon(glyph="\ue715")
            with MenuFlyout(placement=Placement.Bottom):
                MenuFlyoutItem("菜单选项1")
                MenuFlyoutItem("菜单选项2")

        ToggleSplitButton("默认打开的切换拆分按钮", is_checked=True)

        ToggleSplitButton("点不了的切换拆分按钮", is_enabled=False)


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "切换拆分按钮展示"
    app.window_size = (480, 320)

    app.run()
