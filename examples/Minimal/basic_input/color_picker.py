from __future__ import annotations

from withui3 import App, ColorPicker, StackPanel
from withui3.enums import Backdrop, ColorSpectrumShape, Orientation


def example_page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        ColorPicker(
            color_spectrum_shape=ColorSpectrumShape.Box,
            is_more_button_visible=False,
            is_color_slider_visible=True,
            is_color_channel_text_input_visible=True,
            is_hex_input_visible=True,
            is_alpha_enabled=False,
            is_alpha_slider_visible=True,
            is_alpha_text_input_visible=True,
        )


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "颜色选择器展示"
    app.window_size = (480, 640)

    app.run()
