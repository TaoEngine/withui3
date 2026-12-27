from __future__ import annotations

from pathlib import Path

from withui3 import App, FlipView, Image, StackPanel
from withui3.enums import Backdrop, Orientation

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def example_page() -> None:
    with StackPanel(orientation=Orientation.Horizontal, spacing=8):
        with FlipView(max_width=400, height=400):
            Image(source=str(ASSETS / "安徽交通广播.jpg"))
            Image(source=str(ASSETS / "安徽生活广播.jpg"))
            Image(source=str(ASSETS / "安徽音乐广播.jpg"))

        with FlipView(max_width=400, height=400, orientation=Orientation.Vertical):
            Image(source=str(ASSETS / "安徽交通广播.jpg"))
            Image(source=str(ASSETS / "安徽生活广播.jpg"))
            Image(source=str(ASSETS / "安徽音乐广播.jpg"))


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "轮播视图展示"
    app.window_size = (840, 480)

    app.run()
