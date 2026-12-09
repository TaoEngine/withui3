from withui3.enums import Backdrop, HorizontalAlignment, Orientation
from withui3.styles import ButtonStyle

from withui3 import App, Button, StackPanel, TextBlock


def example_page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        # 最简单的按钮带文字
        Button(content="最简单的按钮")
        Button("同样是最简单的按钮")

        # 带内置元素的按钮
        with Button():
            TextBlock("按钮中的一些文字")

        # 带主题风格的按钮
        Button("显眼的按钮", style=ButtonStyle.Accent)
        Button("隐藏的按钮", style=ButtonStyle.Subtle)

        # 填满布局的按钮
        Button("覆盖纵向布局的按钮", horizontal_alignment=HorizontalAlignment.Stretch)

        # 带宽高尺寸的按钮
        Button("控制尺寸后的按钮", max_width=240, max_height=240)


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "按钮展示"
    app.window_size = (480, 320)

    app.run()
