from withui3.enums import Backdrop, Orientation

from withui3 import App, RadioButton, RadioButtons, StackPanel, TextBlock


def example_page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        # 用文本显示当前选中的选项
        selection_text = TextBlock("输出：你选择了 选项 1")

        def radio_button_checked(sender, args) -> None:
            selection_text.text = f"输出：你选择了 {sender.content}"

        # 在 RadioButtons 组中放置多个 RadioButton
        with RadioButtons(header="选项："):
            RadioButton("选项 1", is_checked=True, on_checked=radio_button_checked)
            RadioButton("选项 2", on_checked=radio_button_checked)
            RadioButton("选项 3", on_checked=radio_button_checked)

        # 直接以字符串作为选项，并设置默认选中项和列数
        def background_selection_changed(sender, args) -> None:
            selection_text.text = f"输出：你选择了 {sender.selected_item}"

        RadioButtons(
            header="背景颜色：",
            items=["绿色", "黄色", "白色"],
            selected_index=0,
            max_columns=3,
            on_selection_changed=background_selection_changed,
        )

        # 禁用状态的单选按钮组
        RadioButtons(
            header="禁用的选项：",
            items=["选项 1", "选项 2", "选项 3"],
            max_columns=3,
            is_enabled=False,
        )


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "单选按钮展示"
    app.window_size = (480, 400)

    app.run()
