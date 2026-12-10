from withui3 import App, GridView, Image, StackPanel, TextBlock
from withui3.enums import Backdrop, Orientation, SelectionMode


def example_page() -> None:
    # 每张图片及其标题
    images = [
        ("examples/static/安徽交通广播.jpg", "安徽交通广播"),
        ("examples/static/安徽生活广播.jpg", "安徽生活广播"),
        ("examples/static/安徽音乐广播.jpg", "安徽音乐广播"),
    ]

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        # 用文本显示当前选中的网格项
        output = TextBlock("点击收听电台")

        def grid_view_selection_changed(sender, args) -> None:
            # selected_index 为当前选中项的下标，-1 表示没有选中
            if sender.selected_index >= 0:
                output.text = f"正在收听{images[sender.selected_index][1]}"

        # 每个网格项由一张图片和一行标题组成
        with GridView(
            max_width=614,
            selection_mode=SelectionMode.Single,
            on_selection_changed=grid_view_selection_changed,
        ):
            for source, title in images:
                with StackPanel(orientation=Orientation.Vertical, spacing=4):
                    Image(source=source, width=200, height=200)
                    TextBlock(title)


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "网格视图展示"
    app.window_size = (700, 340)

    app.run()
