from withui3.enums import Backdrop, Orientation

from withui3 import App, RatingControl, StackPanel, TextBlock


def example_page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        # 用文本显示当前评分
        rating_text = TextBlock("当前评分：-1")

        def rating_value_changed(sender, args) -> None:
            rating_text.text = f"当前评分：{sender.value}"

        # 简单评分控件：caption 显示星星旁的说明文字
        RatingControl(
            caption="312 条评分",
            is_clear_enabled=False,
            on_value_changed=rating_value_changed,
        )

        # 未评分时用 placeholder_value 显示 3 颗占位星
        RatingControl(placeholder_value=3)

        # 只读评分控件：用户不能修改，value 为初始评分
        RatingControl(value=4, is_read_only=True)

        # 禁用状态的评分控件
        RatingControl(is_enabled=False)


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "评分控件展示"
    app.window_size = (480, 360)

    app.run()
