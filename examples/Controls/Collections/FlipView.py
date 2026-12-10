from withui3 import App, FlipView, Image, StackPanel
from withui3.enums import Backdrop, Orientation


def example_page() -> None:
    with StackPanel(orientation=Orientation.Horizontal, spacing=8):
        # 简单 FlipView：在代码中直接声明要翻转的页面
        with FlipView(max_width=400, height=400):
            Image(source="examples/static/安徽交通广播.jpg")
            Image(source="examples/static/安徽生活广播.jpg")
            Image(source="examples/static/安徽音乐广播.jpg")

        # 垂直方向的 FlipView
        with FlipView(max_width=400, height=400, orientation=Orientation.Vertical):
            Image(source="examples/static/安徽交通广播.jpg")
            Image(source="examples/static/安徽生活广播.jpg")
            Image(source="examples/static/安徽音乐广播.jpg")


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "轮播视图展示"
    app.window_size = (840, 480)

    app.run()
