"""TextBlock：标题、正文、说明文字、换行、行数限制与文本选择。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import Button, ButtonStyle, CheckBox, StackPanel, TextBlock
from withui3.enums import HorizontalAlignment, Orientation

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import ACCENT, TEXT_PRIMARY, TEXT_SECONDARY, TEXT_TERTIARY


def typography_roles() -> None:
    """用字号和前景色区分标题、正文与说明文字的层级。"""

    with StackPanel(
        orientation=Orientation.Vertical,
        spacing=4,
        max_width=640,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        TextBlock("大号标题", font_size=30, foreground=TEXT_PRIMARY)
        TextBlock("小节标题", font_size=21, foreground=TEXT_PRIMARY)
        TextBlock(
            "正文使用易读的默认字号。标签、说明文字以及其他少量只读文本，"
            "都可以用文本块来显示。",
            font_size=15,
            foreground=TEXT_PRIMARY,
            text_wrapping=True,
        )
        TextBlock(
            "说明文字：较小的字号配合次要颜色，让它与正文区分开来。",
            font_size=12,
            foreground=TEXT_SECONDARY,
            text_wrapping=True,
        )
        TextBlock(
            "眉题标签",
            font_size=11,
            foreground=ACCENT,
            character_spacing=80,
        )


def wrapping_text_block() -> None:
    """受限宽度内的长文本自动换行；取消勾选可对比不换行的效果。"""

    paragraph = (
        "文本块是在应用中显示只读文本的主要控件。启用文本换行后，长段落会自动折到"
        "后续行，以适应容器的宽度，而不会一直延伸到边缘之外。取消勾选下方复选框"
        "即可关闭换行，对比两种排布效果。"
    )

    with StackPanel(
        orientation=Orientation.Vertical,
        spacing=10,
        max_width=520,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        wrapped = TextBlock(
            paragraph,
            font_size=14,
            foreground=TEXT_PRIMARY,
            text_wrapping=True,
        )

        def wrap_checked(_sender, _args) -> None:
            wrapped.text_wrapping = True

        def wrap_unchecked(_sender, _args) -> None:
            wrapped.text_wrapping = False

        CheckBox(
            "文本换行",
            is_checked=True,
            on_checked=wrap_checked,
            on_unchecked=wrap_unchecked,
        )


def clamped_text_block() -> None:
    """max_lines 把长段落限制为固定行数，并可用按钮展开或收起。"""

    paragraph = (
        "文本块可以在保持紧凑占位的同时显示较长的说明文字。设置 MaxLines 可以限制"
        "可见的行数，这在摘要和卡片预览中非常实用。这段文字最初限制为两行；"
        "点击“显示更多”即可取消限制、读完剩余内容，点击“收起”会重新限制为两行。"
    )

    with StackPanel(
        orientation=Orientation.Vertical,
        spacing=8,
        max_width=480,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        details = TextBlock(
            paragraph,
            font_size=14,
            foreground=TEXT_PRIMARY,
            text_wrapping=True,
            max_lines=2,
        )

        def toggle_lines(sender, _args) -> None:
            if details.max_lines == 0:
                details.max_lines = 2
                sender.content = "显示更多"
            else:
                details.max_lines = 0
                sender.content = "收起"

        Button(
            "显示更多",
            on_click=toggle_lines,
            style=ButtonStyle.Subtle,
            horizontal_alignment=HorizontalAlignment.Left,
            padding=(8, 4, 8, 4),
            font_size=13,
        )


def selectable_text_block() -> None:
    """启用文本选择后，用户可以选中并复制只读的 TextBlock 内容。"""

    with StackPanel(
        orientation=Orientation.Vertical,
        spacing=6,
        max_width=560,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        TextBlock(
            "选中这段文字即可复制。文本块本身是只读的，但启用 "
            "is_text_selection_enabled 后，用户可以像在编辑器中一样高亮并复制"
            "其中的文字。",
            font_size=14,
            foreground=TEXT_PRIMARY,
            text_wrapping=True,
            is_text_selection_enabled=True,
        )
        TextBlock(
            "提示：用鼠标拖选上方段落，然后按 Ctrl+C 复制。",
            font_size=12,
            foreground=TEXT_TERTIARY,
            text_wrapping=True,
        )


def build_text_block_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["TextBlock"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "排版层级",
        "字号和前景色共同建立清晰的层级，用来区分标题、正文和说明文字。",
        typography_roles,
    )
    ui.example_card(
        "在窄列中换行",
        "长段落在 520 像素宽的列中自动换行；取消勾选复选框即可关闭换行。",
        wrapping_text_block,
    )
    ui.example_card(
        "用 MaxLines 限制行数",
        "MaxLines 把较长的说明文字限制为两行，直到读者将其展开。",
        clamped_text_block,
    )
    ui.example_card(
        "可选择的文本",
        "设置 is_text_selection_enabled，让用户可以高亮并复制只读文本。",
        selectable_text_block,
    )


__all__ = ["build_text_block_page"]
