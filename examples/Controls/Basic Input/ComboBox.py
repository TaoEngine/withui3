from withui3.enums import Backdrop, Orientation

from withui3 import App, ComboBox, StackPanel, TextBlock


def example_page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        # 用文本显示当前选中的选项
        selection_text = TextBlock("还没有选择颜色")

        def color_selection_changed(sender, args) -> None:
            selection_text.text = f"选中的颜色：{sender.selected_item}"

        # 在代码中直接定义选项，并设置标题、占位符和宽度
        ComboBox(
            header="颜色",
            placeholder_text="选择一种颜色",
            items=["蓝色", "绿色", "红色", "黄色"],
            max_width=200,
            on_selection_changed=color_selection_changed,
        )

        # 可编辑的 ComboBox：允许输入列表中没有的内容
        def font_size_submitted(sender, args) -> None:
            selection_text.text = f"输入的字体大小：{sender.text}"

        ComboBox(
            header="字体大小",
            items=["10", "12", "14", "16"],
            is_editable=True,
            max_width=200,
            on_text_submitted=font_size_submitted,
        )

        # 禁用状态的下拉框
        ComboBox(
            header="禁用的下拉框",
            placeholder_text="点不了",
            items=["选项1", "选项2"],
            max_width=200,
            is_enabled=False,
        )


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "下拉框展示"
    app.window_size = (480, 320)

    app.run()
