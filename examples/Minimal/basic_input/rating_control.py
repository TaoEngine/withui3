from __future__ import annotations

from withui3 import App, RatingControl, StackPanel, TextBlock
from withui3.enums import Backdrop, Orientation


def example_page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        rating_text = TextBlock("当前评分：-1")

        def rating_value_changed(sender, args) -> None:
            rating_text.text = f"当前评分：{sender.value}"

        RatingControl(
            caption="312 条评分",
            is_clear_enabled=False,
            on_value_changed=rating_value_changed,
        )

        RatingControl(placeholder_value=3)

        RatingControl(value=4, is_read_only=True)

        RatingControl(is_enabled=False)


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "评分控件展示"
    app.window_size = (480, 360)

    app.run()
