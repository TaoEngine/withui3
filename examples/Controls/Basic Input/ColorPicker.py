from withui3.enums import Backdrop, ColorSpectrumShape, Orientation

from withui3 import App, ColorPicker, StackPanel


def example_page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        # 可选择的色谱，属性与 Gallery 示例保持一致
        # 将 color_spectrum_shape 换成 ColorSpectrumShape.Ring 即可显示环形色谱
        ColorPicker(
            # 色谱形状：Box 为方形色谱，Ring 为环形色谱
            color_spectrum_shape=ColorSpectrumShape.Box,
            # 是否显示“更多”按钮，用于展开更多颜色选项
            is_more_button_visible=False,
            # 是否显示颜色滑块（用于调整色相、饱和度或明度）
            is_color_slider_visible=True,
            # 是否显示颜色通道的数值输入框（如 Hue、Saturation、Value）
            is_color_channel_text_input_visible=True,
            # 是否显示十六进制颜色值输入框
            is_hex_input_visible=True,
            # 是否启用 Alpha（透明度）通道
            is_alpha_enabled=False,
            # 是否显示 Alpha 滑块；未启用 Alpha 时仍显示，但处于不可操作状态
            is_alpha_slider_visible=True,
            # 是否显示 Alpha 数值输入框；未启用 Alpha 时仍显示，但处于不可操作状态
            is_alpha_text_input_visible=True,
        )


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "颜色选择器展示"
    app.window_size = (480, 640)

    app.run()
