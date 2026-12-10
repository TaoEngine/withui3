from withui3 import App, StackPanel, TextBlock, ToggleSwitch
from withui3.enums import Backdrop, Orientation


def example_page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        # 用文本显示最近一次切换后的状态
        state_text = TextBlock("状态：开")

        def toggle_switch_toggled(sender, args) -> None:
            state_text.text = f"状态：{'开' if sender.is_on else '关'}"

        # 简单开关
        ToggleSwitch(on_toggled=toggle_switch_toggled)

        # 自定义标题以及开/关时显示的内容
        ToggleSwitch(
            header="切换工作状态",
            off_content="未工作",
            on_content="工作中",
            is_on=True,
            on_toggled=toggle_switch_toggled,
        )

        # 禁用状态的开关
        ToggleSwitch(
            header="开不了的放弃吧",
            off_content="不愿意的再怎么强开也没用",
            is_enabled=False,
        )


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "开关展示"
    app.window_size = (480, 320)

    app.run()
