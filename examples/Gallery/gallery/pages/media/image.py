"""Image：固定尺寸、Stretch 拉伸模式，以及从 assets/radio 加载的本地图片卡片。"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from withui3 import Border, Image, StackPanel, TextBlock
from withui3.enums import HorizontalAlignment, Orientation, VerticalAlignment
from winrt.microsoft.ui.xaml.media import Stretch

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import BORDER, SURFACE, SURFACE_ALT, TEXT_PRIMARY, TEXT_SECONDARY

RADIO_ASSETS_DIR = Path(__file__).resolve().parents[3] / "assets" / "radio"


def fixed_size_images() -> None:
    """三张本地电台图都以固定 120 x 120 尺寸显示，下方配说明文字。"""

    with StackPanel(
        orientation=Orientation.Horizontal,
        spacing=14,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        for file_name, caption in (
            ("安徽交通广播.jpg", "安徽交通广播"),
            ("安徽生活广播.jpg", "安徽生活广播"),
            ("安徽音乐广播.jpg", "安徽音乐广播"),
        ):
            with StackPanel(orientation=Orientation.Vertical, spacing=6):
                Image(
                    source=str(RADIO_ASSETS_DIR / file_name),
                    width=120,
                    height=120,
                    stretch=Stretch.UNIFORM,
                )
                TextBlock(
                    caption,
                    font_size=12,
                    foreground=TEXT_SECONDARY,
                    horizontal_alignment=HorizontalAlignment.Center,
                )


def image_stretch_modes() -> None:
    """同一张方图在 Uniform、UniformToFill 和 Fill 三种拉伸模式下的差异。"""

    with StackPanel(
        orientation=Orientation.Horizontal,
        spacing=14,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        for label, stretch in (
            ("Uniform（等比缩放）", Stretch.UNIFORM),
            ("UniformToFill（铺满）", Stretch.UNIFORM_TO_FILL),
            ("Fill（拉伸填充）", Stretch.FILL),
        ):
            with StackPanel(orientation=Orientation.Vertical, spacing=6):
                with Border(
                    width=160,
                    height=100,
                    background=SURFACE_ALT,
                    border_brush=BORDER,
                    border_thickness=1,
                    corner_radius=6,
                ):
                    Image(
                        source=str(RADIO_ASSETS_DIR / "安徽音乐广播.jpg"),
                        stretch=stretch,
                    )
                TextBlock(
                    label,
                    font_size=12,
                    foreground=TEXT_SECONDARY,
                    horizontal_alignment=HorizontalAlignment.Center,
                )


def local_image_card() -> None:
    """把本地电台图放进圆角卡片，并在旁边展示标题与说明。"""

    with StackPanel(
        orientation=Orientation.Horizontal,
        spacing=16,
        width=560,
        background=SURFACE,
        border_brush=BORDER,
        border_thickness=1,
        corner_radius=10,
        padding=(14, 14, 14, 14),
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        with Border(width=150, height=150, corner_radius=10):
            Image(
                source=str(RADIO_ASSETS_DIR / "安徽音乐广播.jpg"),
                stretch=Stretch.UNIFORM_TO_FILL,
            )
        with StackPanel(
            orientation=Orientation.Vertical,
            spacing=6,
            width=340,
            vertical_alignment=VerticalAlignment.Center,
        ):
            TextBlock("安徽音乐广播", font_size=18, foreground=TEXT_PRIMARY)
            TextBlock(
                "这张图片通过本地文件路径从 assets/radio 加载，不会发起任何网络请求。",
                font_size=13,
                foreground=TEXT_SECONDARY,
                text_wrapping=True,
            )


def build_image_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["Image"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "固定尺寸的图像",
        "三张本地电台图片均以 120 x 120 的固定尺寸显示，图片文件位于 assets/radio 目录。",
        fixed_size_images,
    )
    ui.example_card(
        "拉伸模式",
        "Uniform 会等比缩放并留出空白，UniformToFill 会裁剪图片以铺满边框，Fill 则会拉伸图片将其填满。",
        image_stretch_modes,
    )
    ui.example_card(
        "本地图片卡片",
        "图像（Image）可以放在圆角边框（Border）中，与标题和说明文字并排显示；其来源是本地文件，而不是网络地址。",
        local_image_card,
    )


__all__ = ["build_image_page"]
