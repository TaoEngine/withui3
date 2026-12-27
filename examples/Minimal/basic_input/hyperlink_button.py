from __future__ import annotations

from withui3.enums import Backdrop, Orientation

from withui3 import App, HyperlinkButton, StackPanel


def example_page() -> None:
    url = "https://www.example.com"
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        HyperlinkButton("链接", navigate_uri=url)

        HyperlinkButton("点不了的链接", navigate_uri=url, is_enabled=False)


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "超链接按钮展示"
    app.window_size = (480, 320)

    app.run()
