"""ColorPicker：色谱选择、环形色谱、Alpha 通道与运行时切换色谱选项。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import ColorPicker, StackPanel, TextBlock, ToggleSwitch
from withui3.enums import ColorSpectrumShape, HorizontalAlignment, Orientation

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import TEXT_SECONDARY


def color_picker_with_output() -> None:
    """标准方形色谱；选择颜色后在下方输出十六进制 RGB 值。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("选中的颜色：\u2014", foreground=TEXT_SECONDARY)

        def color_changed(sender, _args) -> None:
            color = sender.color
            red, green, blue = int(color.r), int(color.g), int(color.b)
            output.text = f"选中的颜色：#{red:02X}{green:02X}{blue:02X}"

        ColorPicker(
            width=360,
            horizontal_alignment=HorizontalAlignment.Left,
            color_spectrum_shape=ColorSpectrumShape.Box,
            is_more_button_visible=False,
            is_color_slider_visible=True,
            is_color_channel_text_input_visible=True,
            is_hex_input_visible=True,
            is_alpha_enabled=False,
            is_alpha_slider_visible=True,
            is_alpha_text_input_visible=True,
            on_color_changed=color_changed,
        )


def ring_spectrum_with_alpha() -> None:
    """环形色谱并启用 Alpha 通道，输出带透明度的 AARRGGBB 值。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("选中的颜色：\u2014", foreground=TEXT_SECONDARY)

        def color_changed(sender, _args) -> None:
            color = sender.color
            alpha, red, green, blue = (
                int(color.a),
                int(color.r),
                int(color.g),
                int(color.b),
            )
            output.text = (
                f"选中的颜色：#{alpha:02X}{red:02X}{green:02X}{blue:02X}"
            )

        ColorPicker(
            width=360,
            horizontal_alignment=HorizontalAlignment.Left,
            color_spectrum_shape=ColorSpectrumShape.Ring,
            is_more_button_visible=True,
            is_color_slider_visible=True,
            is_color_channel_text_input_visible=True,
            is_hex_input_visible=True,
            is_alpha_enabled=True,
            is_alpha_slider_visible=True,
            is_alpha_text_input_visible=True,
            on_color_changed=color_changed,
        )


def customize_color_picker() -> None:
    """用 ToggleSwitch 在运行时切换色谱形状与 Alpha 通道。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=12):
        picker = ColorPicker(
            width=360,
            horizontal_alignment=HorizontalAlignment.Left,
            is_alpha_slider_visible=True,
            is_alpha_text_input_visible=True,
        )

        def shape_toggled(sender, _args) -> None:
            picker.color_spectrum_shape = (
                ColorSpectrumShape.Ring if sender.is_on else ColorSpectrumShape.Box
            )

        def alpha_toggled(sender, _args) -> None:
            picker.is_alpha_enabled = sender.is_on

        with StackPanel(orientation=Orientation.Horizontal, spacing=16):
            ToggleSwitch(header="环形色谱", on_toggled=shape_toggled)
            ToggleSwitch(header="Alpha 通道", on_toggled=alpha_toggled)


def build_color_picker_page(navigate: Callable[[str], None] | None = None) -> None:
    """构建 ColorPicker 页面。"""

    page = PAGE_LOOKUP["ColorPicker"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "颜色选择器",
        "通过色谱、滑块或文本输入框选择颜色；ColorChanged 会报告选中颜色的 RGB 值。",
        color_picker_with_output,
    )
    ui.example_card(
        "环形色谱与 Alpha 通道",
        "将 ColorSpectrumShape 设为 Ring 并启用 Alpha 通道，即可选择带透明度的颜色。",
        ring_spectrum_with_alpha,
    )
    ui.example_card(
        "自定义颜色选择器",
        "使用开关在运行时切换色谱形状，并启用或关闭 Alpha 通道。",
        customize_color_picker,
    )


__all__ = ["build_color_picker_page"]
