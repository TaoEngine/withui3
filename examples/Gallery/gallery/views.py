"""分类页、全部控件页、搜索结果页与未移植页面的占位视图。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import StackPanel, TextBlock
from withui3.enums import HorizontalAlignment, Orientation

from . import ui
from .catalog import (
    ALL_PAGES,
    OFFICIAL_ITEM_COUNT,
    CategoryInfo,
    PageInfo,
    find_pages,
)
from .theme import (
    ACCENT_SOFT,
    BORDER,
    TEXT_ON_ACCENT,
)


def _count_badge(label: str) -> None:
    """小号胶囊计数标签。"""

    with StackPanel(
        spacing=0,
        background=ACCENT_SOFT,
        border_brush=BORDER,
        border_thickness=1,
        corner_radius=14,
        padding=(12, 5, 12, 5),
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        TextBlock(label, font_size=12, foreground=TEXT_ON_ACCENT)


def build_category_page(on_open: Callable[[str], None], category: CategoryInfo) -> None:
    ui.page_header(
        category.title,
        category.description,
        eyebrow="分类",
    )
    _count_badge(f"此分类有 {len(category.pages)} 个控件可在 Python 控件库中使用")
    ui.control_grid(category.pages, on_open)


def build_all_controls_page(on_open: Callable[[str], None]) -> None:
    ui.page_header(
        "全部控件",
        "浏览当前控件库中已经配有完整、可运行 Python 示例的所有控件。",
        eyebrow="控件库",
    )
    _count_badge(
        f"已移植 {len(ALL_PAGES)} / {OFFICIAL_ITEM_COUNT} 个官方条目到 withui3"
    )
    ui.control_grid(ALL_PAGES, on_open)
    ui.callout(
        "逐步移植、原生控件、声明式编写",
        "这些页面里的每个示例都是普通 Python，使用 withui3 的 with 声明式语法编写。"
        "随着更多 WinUI 控件完成封装，它们的官方 Gallery 条目也会陆续加入这里。",
    )


def build_search_page(on_open: Callable[[str], None], query: str) -> None:
    matches = find_pages(query)

    ui.page_header(
        "搜索结果",
        f"找到 {len(matches)} 个与“{query}”相关的结果",
        eyebrow="搜索",
    )
    if matches:
        ui.control_grid(matches, on_open)
    else:
        ui.empty_state(
            "没有找到匹配的 Python 示例",
            "可以尝试输入“按钮”“滑块”“网格视图”或“文本框”等控件名称。"
            "当前搜索只覆盖 Python 控件库中已经实现的控件。",
        )


def build_missing_page(page: PageInfo) -> None:
    ui.page_header(
        page.title,
        page.description or page.subtitle,
        eyebrow=page.group_title,
        docs=page.docs,
    )
    ui.empty_state(
        "这个页面还在移植中",
        "这里已经准备好官方 Gallery 的元数据，但这个控件的可运行 withui3 示例还没有加入。",
    )


__all__ = [
    "build_all_controls_page",
    "build_category_page",
    "build_missing_page",
    "build_search_page",
]
