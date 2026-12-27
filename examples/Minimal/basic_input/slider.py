from __future__ import annotations

from withui3 import App, Slider, StackPanel, TextBlock
from withui3.enums import Backdrop, Orientation, SliderSnapsTo, TickPlacement


def example_page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("当前值：0")

        def slider_value_changed(sender, args) -> None:
            output.text = f"当前值：{sender.value}"

        Slider(width=200, on_value_changed=slider_value_changed)

        Slider(
            header="控制标题",
            width=200,
            minimum=500,
            maximum=1000,
            step_frequency=10,
            small_change=10,
            value=800,
            on_value_changed=slider_value_changed,
        )

        Slider(
            width=200,
            tick_frequency=20,
            tick_placement=TickPlacement.Outside,
            snaps_to=SliderSnapsTo.StepValues,
            on_value_changed=slider_value_changed,
        )

        Slider(
            orientation=Orientation.Vertical,
            width=100,
            height=200,
            minimum=-50,
            maximum=50,
            tick_frequency=10,
            tick_placement=TickPlacement.Outside,
            on_value_changed=slider_value_changed,
        )

        Slider(width=200, is_enabled=False)


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "滑块展示"
    app.window_size = (480, 560)

    app.run()
