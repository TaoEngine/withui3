from withui3.enums import Backdrop, Orientation

from withui3 import App, StackPanel, ToggleButton


def example_page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        # 初始就处于打开状态的切换按钮
        ToggleButton("默认打开的切换按钮", is_checked=True)

        # 禁用状态的切换按钮
        ToggleButton("点不了的切换按钮", is_enabled=False)


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "切换按钮展示"
    app.window_size = (480, 320)

    app.run()
