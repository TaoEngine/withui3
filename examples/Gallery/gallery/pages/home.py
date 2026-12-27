"""官方风格首页：Hero、快捷入口与最近可用控件。"""

from __future__ import annotations

from collections.abc import Callable, Sequence

from withui3 import (
    Border,
    Button,
    ButtonStyle,
    Grid,
    Image,
    ItemsRepeater,
    StackPanel,
    TextBlock,
    UniformGridLayout,
)
from withui3.enums import HorizontalAlignment, Orientation, VerticalAlignment

from .. import ui
from ..catalog import ALL_PAGES, PAGE_LOOKUP
from ..theme import (
    ACCENT,
    ACCENT_SOFT,
    BORDER,
    CONTROL_IMAGES_DIR,
    HERO_IMAGE,
    SURFACE,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    TEXT_TERTIARY,
    TEXT_ON_ACCENT,
    hero_background,
    hero_image_opacity,
    hero_overlay,
)

try:
    from winrt.microsoft.ui.xaml.media import Stretch
except ImportError:  # pragma: no cover - 只在非 Windows 环境触发
    Stretch = None

QUICK_LINKS = (
    ("all", "全部控件", f"{len(ALL_PAGES)} 个可直接运行的 Python 示例", "Button.png"),
    ("BasicInput", "基本输入", "按钮、选择项与输入控件", "Slider.png"),
    ("Collections", "集合", "轮播视图、网格视图与项重复器", "GridView.png"),
    ("Layout", "布局", "边框、网格与堆栈面板", "Grid.png"),
)

FEATURED_IDS = (
    "Button",
    "ColorPicker",
    "ItemsRepeater",
    "ToggleSwitch",
    "GridView",
    "MenuFlyout",
)


def _hero_grid(on_open: Callable[[str], None]) -> None:
    def open_all(_sender, _args) -> None:
        on_open("all")

    with Grid(
        height=300,
        horizontal_alignment=HorizontalAlignment.Stretch,
        background=hero_background(),
    ):
        Image(
            source=str(HERO_IMAGE),
            height=300,
            horizontal_alignment=HorizontalAlignment.Stretch,
            vertical_alignment=VerticalAlignment.Stretch,
            stretch=Stretch.UNIFORM_TO_FILL,
            opacity=hero_image_opacity(),
        )
        Border(
            height=300,
            horizontal_alignment=HorizontalAlignment.Stretch,
            background=hero_overlay(),
        )
        with Border(
            max_width=700,
            padding=(40, 28, 0, 0),
            vertical_alignment=VerticalAlignment.Top,
            horizontal_alignment=HorizontalAlignment.Left,
            background="#00FFFFFF",
        ):
            with StackPanel(orientation=Orientation.Vertical, spacing=8):
                with Border(
                    background=ACCENT_SOFT,
                    corner_radius=13,
                    padding=(11, 4, 11, 4),
                    horizontal_alignment=HorizontalAlignment.Left,
                ):
                    TextBlock(
                        "WINDOWS APP SDK  \u00b7  PYTHON 声明式控件库",
                        font_size=11,
                        foreground=TEXT_ON_ACCENT,
                        character_spacing=60,
                    )
                TextBlock("WinUI 3 控件库", font_size=46, foreground=TEXT_PRIMARY)
                TextBlock(
                    "用 Python 声明式编写原生 WinUI 控件的交互式画廊。",
                    font_size=18,
                    foreground=TEXT_SECONDARY,
                    text_wrapping=True,
                    max_width=520,
                    horizontal_alignment=HorizontalAlignment.Left,
                )
                TextBlock(
                    "基于 withui3 \u00b7 原生 WinUI 控件 \u00b7 with 声明式语法",
                    font_size=13,
                    foreground=ACCENT,
                )
                Button(
                    "浏览控件",
                    on_click=open_all,
                    style=ButtonStyle.Accent,
                    horizontal_alignment=HorizontalAlignment.Left,
                    padding=(16, 7, 16, 7),
                    margin=(0, 6, 0, 0),
                )


def _quick_links(on_open: Callable[[str], None]) -> None:
    def quick_template(entry: tuple[str, str, str, str]) -> None:
        key, title, description, image_name = entry

        def open_entry(_sender, _args) -> None:
            on_open(key)

        with Button(
            on_click=open_entry,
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
            with StackPanel(orientation=Orientation.Vertical, spacing=8):
                with StackPanel(orientation=Orientation.Horizontal, spacing=10):
                    Image(
                        source=str(CONTROL_IMAGES_DIR / image_name),
                        width=32,
                        height=32,
                    )
                    TextBlock(
                        title,
                        font_size=15,
                        foreground=TEXT_PRIMARY,
                        vertical_alignment=VerticalAlignment.Center,
                    )
                TextBlock(
                    description,
                    font_size=12,
                    foreground=TEXT_SECONDARY,
                    text_wrapping=True,
                    max_lines=2,
                )

    ItemsRepeater(
        items=list(QUICK_LINKS),
        item_template=quick_template,
        layout=UniformGridLayout(
            min_item_width=265,
            min_item_height=112,
            min_row_spacing=12,
            min_column_spacing=12,
        ),
        horizontal_alignment=HorizontalAlignment.Stretch,
    )


def build_home(
    on_open: Callable[[str], None],
    visited: Sequence[str] = (),
) -> None:
    """首页：Hero、分类入口、最近访问与推荐控件。"""

    _hero_grid(on_open)

    with StackPanel(orientation=Orientation.Vertical, spacing=12):
        ui.section_header(
            "探索控件库",
            "从已经配有原生、声明式 Python 示例的控件开始浏览。",
        )
        _quick_links(on_open)

    visited_pages = [PAGE_LOOKUP[key] for key in visited if key in PAGE_LOOKUP]
    if visited_pages:
        with StackPanel(orientation=Orientation.Vertical, spacing=12):
            ui.section_header(
                "最近访问",
                "从这里继续查看刚才浏览过的控件。列表仅在本次打开控件库期间保留。",
            )
            ui.control_grid(visited_pages, on_open)

    with StackPanel(orientation=Orientation.Vertical, spacing=12):
        ui.section_header(
            "最近添加或更新",
            "精选的 Python 控件库交互式示例页面。",
        )
        ui.control_grid([PAGE_LOOKUP[key] for key in FEATURED_IDS], on_open)

    ui.callout(
        "官方结构，Python 实现",
        "导航、分类、控件元数据与图标素材来自微软 WinUI Gallery；"
        "每个实时示例都用 Python 和 withui3 的 with 声明式语法编写。",
    )


__all__ = ["build_home"]
