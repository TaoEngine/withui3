from withui3.enums import Backdrop, Orientation

from withui3 import App, CheckBox, StackPanel, TextBlock


def example_page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        # 两态复选框：只有选中和未选中
        two_state_output = TextBlock("输出：未选中")

        def two_state_checked(sender, args) -> None:
            two_state_output.text = "输出：已选中"

        def two_state_unchecked(sender, args) -> None:
            two_state_output.text = "输出：未选中"

        CheckBox(
            "两态复选框",
            on_checked=two_state_checked,
            on_unchecked=two_state_unchecked,
        )

        # 三态复选框：选中、未选中和不确定
        three_state_output = TextBlock("输出：未选中")

        def three_state_checked(sender, args) -> None:
            three_state_output.text = "输出：已选中"

        def three_state_unchecked(sender, args) -> None:
            three_state_output.text = "输出：未选中"

        def three_state_indeterminate(sender, args) -> None:
            three_state_output.text = "输出：不确定"

        CheckBox(
            "三态复选框",
            is_three_state=True,
            on_checked=three_state_checked,
            on_unchecked=three_state_unchecked,
            on_indeterminate=three_state_indeterminate,
        )

        # 初始选中和禁用状态
        CheckBox("默认选中的复选框", is_checked=True)
        CheckBox("点不了的复选框", is_enabled=False)


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "复选框展示"
    app.window_size = (480, 320)

    app.run()
