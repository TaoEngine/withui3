"""Slider：数值范围、步进、刻度吸附、垂直方向与禁用状态。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import Slider, StackPanel, TextBlock
from withui3.enums import (
    HorizontalAlignment,
    Orientation,
    SliderSnapsTo,
    TickPlacement,
    VerticalAlignment,
)

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import TEXT_SECONDARY


def simple_slider() -> None:
    """拖动滑块，并通过 ValueChanged 输出当前值。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("当前值：0", foreground=TEXT_SECONDARY)

        def value_changed(sender, _args) -> None:
            output.text = f"当前值：{int(sender.value)}"

        Slider(
            width=200,
            horizontal_alignment=HorizontalAlignment.Left,
            on_value_changed=value_changed,
        )


def slider_with_range_and_steps() -> None:
    """设置范围、步进和初始值，并输出当前值。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("当前值：800", foreground=TEXT_SECONDARY)

        def value_changed(sender, _args) -> None:
            output.text = f"当前值：{int(sender.value)}"

        Slider(
            header="范围 500-1000",
            width=200,
            horizontal_alignment=HorizontalAlignment.Left,
            minimum=500,
            maximum=1000,
            step_frequency=10,
            small_change=10,
            value=800,
            on_value_changed=value_changed,
        )


def slider_with_ticks() -> None:
    """显示刻度线，并让滑块吸附到步进值。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("当前值：0", foreground=TEXT_SECONDARY)

        def value_changed(sender, _args) -> None:
            output.text = f"当前值：{int(sender.value)}"

        Slider(
            width=200,
            horizontal_alignment=HorizontalAlignment.Left,
            tick_frequency=20,
            tick_placement=TickPlacement.Outside,
            snaps_to=SliderSnapsTo.StepValues,
            on_value_changed=value_changed,
        )


def vertical_and_disabled_sliders() -> None:
    """展示带刻度的垂直滑块，以及禁用状态的滑块。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("当前值：0", foreground=TEXT_SECONDARY)

        def value_changed(sender, _args) -> None:
            output.text = f"当前值：{int(sender.value)}"

        with StackPanel(orientation=Orientation.Horizontal, spacing=24):
            Slider(
                orientation=Orientation.Vertical,
                width=100,
                height=200,
                minimum=-50,
                maximum=50,
                tick_frequency=10,
                tick_placement=TickPlacement.Outside,
                on_value_changed=value_changed,
            )
            Slider(
                header="禁用的滑块",
                width=200,
                is_enabled=False,
                vertical_alignment=VerticalAlignment.Center,
            )


def build_slider_page(navigate: Callable[[str], None] | None = None) -> None:
    """构建 Slider 页面。"""

    page = PAGE_LOOKUP["Slider"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "简单滑块",
        "拖动滑块即可改变数值；ValueChanged 会更新下方的输出标签。",
        simple_slider,
    )
    ui.example_card(
        "范围、步进和初始值",
        "Minimum、Maximum、StepFrequency 和 Value 共同决定范围与起始值。",
        slider_with_range_and_steps,
    )
    ui.example_card(
        "刻度线与吸附",
        "TickFrequency 和 TickPlacement 用于绘制刻度线；SnapsTo 让滑块对齐到步进值。",
        slider_with_ticks,
    )
    ui.example_card(
        "垂直滑块与禁用滑块",
        "将 Orientation 设为 Vertical 可获得支持负值的竖向滑块；将 IsEnabled 设为 false 可禁用滑块。",
        vertical_and_disabled_sliders,
    )


__all__ = ["build_slider_page"]
