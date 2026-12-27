"""TextBox：单行输入、占位符、多行文本、字符计数与禁用状态。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import StackPanel, TextBlock, TextBox
from withui3.enums import HorizontalAlignment, Orientation

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import TEXT_SECONDARY


def live_greeting() -> None:
    """单行 TextBox：每次输入都会触发 TextChanged 并实时更新输出。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("你好，陌生人！", foreground=TEXT_SECONDARY)

        def name_changed(sender, _args) -> None:
            name = sender.text.strip()
            output.text = f"你好，{name}！" if name else "你好，陌生人！"

        TextBox(
            header="显示名称",
            placeholder_text="请输入你的名字",
            width=320,
            horizontal_alignment=HorizontalAlignment.Left,
            on_text_changed=name_changed,
        )


def character_counter() -> None:
    """max_length 限制输入长度，TextChanged 实时刷新字符计数。"""

    max_length = 80
    initial_text = "热爱文本与设计"

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        counter = TextBlock(
            f"{len(initial_text)} / {max_length} 个字符",
            foreground=TEXT_SECONDARY,
        )

        def count_changed(sender, _args) -> None:
            counter.text = f"{len(sender.text)} / {max_length} 个字符"

        TextBox(
            header="简短介绍",
            placeholder_text="简单介绍一下自己",
            text=initial_text,
            max_length=max_length,
            width=360,
            horizontal_alignment=HorizontalAlignment.Left,
            on_text_changed=count_changed,
        )


def multiline_notes() -> None:
    """多行 TextBox：AcceptsReturn 让回车换行，TextWrapping 让长行折行。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        stats = TextBlock("行数：0 \u00b7 字符数：0", foreground=TEXT_SECONDARY)

        def stats_changed(sender, _args) -> None:
            text = sender.text
            lines = text.count("\n") + 1 if text else 0
            stats.text = f"行数：{lines} \u00b7 字符数：{len(text)}"

        TextBox(
            header="发布说明",
            placeholder_text="写一条说明，按 Enter 键即可换行。",
            accepts_return=True,
            text_wrapping=True,
            min_height=110,
            width=420,
            horizontal_alignment=HorizontalAlignment.Left,
            on_text_changed=stats_changed,
        )


def disabled_and_read_only() -> None:
    """禁用与只读状态：禁用时不可交互，只读时仍可选中并复制。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=10):
        TextBox(
            header="禁用的文本框",
            text="此文本框已禁用。",
            is_enabled=False,
            width=320,
            horizontal_alignment=HorizontalAlignment.Left,
        )
        TextBox(
            header="只读文本框",
            text="你可以选中并复制这段文字，但不能编辑它。",
            is_read_only=True,
            width=420,
            horizontal_alignment=HorizontalAlignment.Left,
        )
        TextBlock(
            "只读文本框仍然支持选中文本和复制到剪贴板。",
            font_size=12,
            foreground=TEXT_SECONDARY,
            text_wrapping=True,
        )


def build_text_box_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["TextBox"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "带实时输出的单行文本框",
        "标题和占位符文字用于说明字段用途；每次按键触发 TextChanged，"
        "问候语都会实时更新。",
        live_greeting,
    )
    ui.example_card(
        "字符计数",
        "MaxLength 限制输入长度，TextChanged 实时统计已输入的字符数。",
        character_counter,
    )
    ui.example_card(
        "多行文本框",
        "AcceptsReturn 让 Enter 键可以另起一行，TextWrapping 让长行在框内自动折行。",
        multiline_notes,
    )
    ui.example_card(
        "禁用与只读文本框",
        "禁用的文本框不接受输入，只读文本框仍允许用户选中并复制其中的内容。",
        disabled_and_read_only,
    )


__all__ = ["build_text_box_page"]
