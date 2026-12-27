"""RatingControl：星级评分、占位星、只读与禁用状态。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import RatingControl, StackPanel, TextBlock
from withui3.enums import Orientation

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import TEXT_SECONDARY


def rating_with_value_changed() -> None:
    """点击星星评分，并通过 ValueChanged 输出当前评分。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("当前评分：\u2014", foreground=TEXT_SECONDARY)

        def value_changed(sender, _args) -> None:
            output.text = f"当前评分：{int(sender.value)}"

        RatingControl(
            caption="312 条评分",
            is_clear_enabled=False,
            on_value_changed=value_changed,
        )


def rating_with_placeholder() -> None:
    """未评分时显示 3 颗占位星；用户评分后显示实际评分。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("当前评分：\u2014", foreground=TEXT_SECONDARY)

        def value_changed(sender, _args) -> None:
            rating = int(sender.value)
            output.text = (
                f"当前评分：{rating}"
                if rating >= 0
                else "当前评分：未评分"
            )

        RatingControl(
            caption="为此项目评分",
            placeholder_value=3,
            is_clear_enabled=True,
            on_value_changed=value_changed,
        )


def read_only_and_disabled_ratings() -> None:
    """只读评分显示固定值；禁用评分不可交互。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        RatingControl(value=4, is_read_only=True, caption="只读评分（值为 4）")
        RatingControl(is_enabled=False, caption="禁用的评分控件")


def build_rating_control_page(
    navigate: Callable[[str], None] | None = None,
) -> None:
    """构建 RatingControl 页面。"""

    page = PAGE_LOOKUP["RatingControl"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "带值变化事件的评分控件",
        "选择星级评分；ValueChanged 会报告新的评分值。此示例关闭了清除功能，以保留用户的选择。",
        rating_with_value_changed,
    )
    ui.example_card(
        "占位星",
        "在用户选择评分之前，PlaceholderValue 会显示临时的占位星。",
        rating_with_placeholder,
    )
    ui.example_card(
        "只读与禁用评分",
        "设置 IsReadOnly 可显示固定评分；将 IsEnabled 设为 false 可禁止交互。",
        read_only_and_disabled_ratings,
    )


__all__ = ["build_rating_control_page"]
