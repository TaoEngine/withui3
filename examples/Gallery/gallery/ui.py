"""Gallery 复用的声明式界面组件：标题、示例卡片、控件卡片与空状态。"""

from __future__ import annotations

import inspect
import textwrap
from collections.abc import Callable, Iterable

from withui3 import (
    Border,
    Button,
    ButtonStyle,
    HyperlinkButton,
    Image,
    InfoBar,
    ItemsRepeater,
    StackPanel,
    TextBlock,
    UniformGridLayout,
)
from withui3.enums import (
    HorizontalAlignment,
    InfoBarSeverity,
    Orientation,
    VerticalAlignment,
)
from winrt.microsoft.ui.xaml.media import FontFamily

from .catalog import DocLink, PageInfo
from .theme import (
    ACCENT,
    BORDER,
    CODE_BACKGROUND,
    CODE_TEXT,
    SURFACE,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    TEXT_TERTIARY,
)

try:
    from winrt.microsoft.ui.xaml import Visibility
except ImportError:  # pragma: no cover - 只在非 Windows 环境触发
    Visibility = None

TEXT = str | None


def page_header(
    title: str,
    description: str,
    *,
    eyebrow: str | None = None,
    docs: Iterable[DocLink] = (),
) -> None:
    """页面头部：小标签、标题、说明和可选的官方文档入口。"""

    with StackPanel(
        orientation=Orientation.Vertical,
        spacing=7,
        max_width=920,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        if eyebrow:
            TextBlock(
                eyebrow.upper(),
                font_size=11,
                foreground=ACCENT,
                character_spacing=80,
            )
        TextBlock(title, font_size=34, foreground=TEXT_PRIMARY)
        TextBlock(
            description,
            font_size=15,
            foreground=TEXT_SECONDARY,
            text_wrapping=True,
            max_width=880,
            horizontal_alignment=HorizontalAlignment.Left,
        )
        doc_list = list(docs)
        if doc_list:
            HyperlinkButton(
                "Microsoft Learn 文档",
                navigate_uri=doc_list[0].uri,
                font_size=13,
                padding=(0, 4, 0, 0),
            )


def section_header(title: str, description: str | None = None) -> None:
    """首页、分类页和卡片分组使用的分区标题。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=3):
        TextBlock(title, font_size=21, foreground=TEXT_PRIMARY)
        if description:
            TextBlock(
                description,
                font_size=13,
                foreground=TEXT_SECONDARY,
                text_wrapping=True,
            )


def example_card(
    title: str,
    description: str,
    build: Callable[[], None],
) -> None:
    """一个可实时交互、可展开查看 Python 源码的官方风格示例卡片。"""

    try:
        source = textwrap.dedent(inspect.getsource(build)).rstrip()
    except (OSError, TypeError):
        source = "# 示例源码不可用（当前环境未保留 .py 源文件）"

    showing_code = False
    code_panel: Border | None = None

    def toggle_code(sender, _args) -> None:
        nonlocal showing_code
        showing_code = not showing_code
        sender.content = (
            "源代码  \u25b4" if showing_code else "源代码  \u25be"
        )
        if code_panel is not None:
            code_panel.visibility = (
                Visibility.VISIBLE if showing_code else Visibility.COLLAPSED
            )

    # 标题区直接放在预览卡上方，外层不再套一层整块卡片。
    with StackPanel(orientation=Orientation.Vertical, spacing=12):
        with StackPanel(orientation=Orientation.Vertical, spacing=3):
            TextBlock(title, font_size=16, foreground=TEXT_PRIMARY)
            if description:
                TextBlock(
                    description,
                    font_size=12,
                    foreground=TEXT_SECONDARY,
                    text_wrapping=True,
                )
        with StackPanel(
            spacing=0,
            background=SURFACE,
            border_brush=BORDER,
            border_thickness=1,
            corner_radius=6,
        ):
            with StackPanel(padding=(20, 18, 20, 16), spacing=12):
                # 示例函数直接写 with，元素会自动挂到这个实时预览区。
                build()
            # 带边框的 StackPanel 会把子元素放进装饰内层；以下创建顺序即
            # 视觉顺序：预览内容 → 通栏“源代码”按钮 → 源码面板。
            Button(
                "源代码  \u25be",
                on_click=toggle_code,
                style=ButtonStyle.Subtle,
                horizontal_alignment=HorizontalAlignment.Stretch,
                horizontal_content_alignment=HorizontalAlignment.Left,
                corner_radius=0,
                font_size=13,
                padding=(20, 10, 20, 10),
            )
            with Border(
                background=CODE_BACKGROUND,
                padding=(20, 16, 20, 16),
                visibility=Visibility.COLLAPSED,
            ) as code_panel:
                TextBlock(
                    source,
                    font_family=FontFamily("Consolas"),
                    font_size=12,
                    foreground=CODE_TEXT,
                    text_wrapping=True,
                    is_text_selection_enabled=True,
                )


def callout(title: str, description: str) -> None:
    """页面底部的信息提示块：使用原生 InfoBar 展示说明信息。"""

    InfoBar(
        title=title,
        message=description,
        severity=InfoBarSeverity.Informational,
        is_closable=False,
        is_open=True,
        horizontal_alignment=HorizontalAlignment.Stretch,
    )


def empty_state(title: str, description: str) -> None:
    with StackPanel(
        spacing=6,
        background=SURFACE,
        border_brush=BORDER,
        border_thickness=1,
        corner_radius=8,
        padding=(28, 24, 28, 24),
        max_width=760,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        TextBlock(title, font_size=20, foreground=TEXT_PRIMARY)
        TextBlock(
            description,
            font_size=14,
            foreground=TEXT_SECONDARY,
            text_wrapping=True,
        )


def control_grid(
    pages: Iterable[PageInfo],
    on_open: Callable[[str], None],
    *,
    # 自适应网格：默认约 4 列时填满常见窗口宽度，窗口变窄时自动减少列数。
    min_item_width: float = 274,
    min_item_height: float = 150,
    row_spacing: float = 14,
    column_spacing: float = 14,
) -> None:
    """用 ItemsRepeater + UniformGridLayout 排布可点击的控件卡片。"""

    page_list = list(pages)

    def card_template(page: PageInfo) -> None:
        def open_page(_sender, _args) -> None:
            on_open(page.unique_id)

        with Button(
            on_click=open_page,
            horizontal_alignment=HorizontalAlignment.Stretch,
            vertical_alignment=VerticalAlignment.Stretch,
            horizontal_content_alignment=HorizontalAlignment.Left,
            vertical_content_alignment=VerticalAlignment.Top,
            padding=(16, 12, 16, 12),
            background=SURFACE,
            border_brush=BORDER,
            border_thickness=1,
            corner_radius=8,
        ):
            with StackPanel(orientation=Orientation.Vertical, spacing=6):
                Image(
                    source=str(page.image_file),
                    width=34,
                    height=34,
                    horizontal_alignment=HorizontalAlignment.Left,
                )
                TextBlock(page.title, font_size=15, foreground=TEXT_PRIMARY)
                TextBlock(
                    page.subtitle,
                    font_size=12,
                    foreground=TEXT_SECONDARY,
                    text_wrapping=True,
                    max_lines=2,
                )

    ItemsRepeater(
        items=page_list,
        item_template=card_template,
        layout=UniformGridLayout(
            min_item_width=min_item_width,
            min_item_height=min_item_height,
            min_row_spacing=row_spacing,
            min_column_spacing=column_spacing,
        ),
        horizontal_alignment=HorizontalAlignment.Stretch,
    )


__all__ = [
    "callout",
    "control_grid",
    "empty_state",
    "example_card",
    "page_header",
    "section_header",
]
