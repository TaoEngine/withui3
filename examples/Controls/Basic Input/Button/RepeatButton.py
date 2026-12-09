from withui3.enums import Backdrop, Orientation

from withui3 import App, RepeatButton, StackPanel, TextBlock


def example_page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        # 按住期间会持续触发点击事件，用文本记录点击次数
        count = 0
        count_text = TextBlock("点击次数：0")

        def repeat_button_click(sender, args) -> None:
            nonlocal count
            count += 1
            count_text.text = f"点击次数：{count}"

        RepeatButton("按住不放", on_click=repeat_button_click)

        # 禁用状态的长按按钮
        RepeatButton("点不了的长按按钮", is_enabled=False)


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "长按按钮展示"
    app.window_size = (480, 320)

    app.run()
