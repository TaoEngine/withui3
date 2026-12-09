from withui3.enums import Backdrop, Orientation, SliderSnapsTo, TickPlacement

from withui3 import App, Slider, StackPanel, TextBlock


def example_page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        # 用文本显示当前滑块的值
        output = TextBlock("当前值：0")

        def slider_value_changed(sender, args) -> None:
            output.text = f"当前值：{sender.value}"

        # 简单滑块
        Slider(width=200, on_value_changed=slider_value_changed)

        # 指定范围、步进值和初始值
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

        # 显示刻度线，并对齐到步进值
        Slider(
            width=200,
            tick_frequency=20,
            tick_placement=TickPlacement.Outside,
            snaps_to=SliderSnapsTo.StepValues,
            on_value_changed=slider_value_changed,
        )

        # 垂直滑块：范围为 -50 到 50，并显示刻度线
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

        # 禁用状态的滑块
        Slider(width=200, is_enabled=False)


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "滑块展示"
    app.window_size = (480, 560)

    app.run()
