"""ItemsRepeater：布局切换与增删、FlowLayout 自动换行、点击卡片联动颜色预览。"""

from __future__ import annotations

from collections.abc import Callable

from withui3 import (
    Border,
    Button,
    Ellipse,
    Grid,
    ItemsRepeater,
    RadioButtons,
    Rectangle,
    ScrollViewer,
    Slider,
    StackPanel,
    TextBlock,
)
from withui3.enums import (
    FlowLayoutLineAlignment,
    HorizontalAlignment,
    Orientation,
    VerticalAlignment,
)
from withui3.layouts import FlowLayout, StackLayout, UniformGridLayout

from ... import ui
from ...catalog import PAGE_LOOKUP
from ...theme import ACCENT_FILL, BORDER, SURFACE_ALT, TEXT_PRIMARY, TEXT_SECONDARY


def basic_repeater() -> None:
    """基础 ItemsRepeater：增删项目，并在 StackLayout 与 UniformGridLayout 之间切换。"""

    max_length = 425.0
    bars = [300.0, 25.0, 175.0]

    def bar_template(length: float) -> None:
        with Border(width=max_length, background="#E6E6E6"):
            Rectangle(
                width=length,
                height=24,
                horizontal_alignment=HorizontalAlignment.Left,
                fill=ACCENT_FILL,
            )

    def circle_template(length: float) -> None:
        with Grid():
            Ellipse(
                width=max_length / 6,
                height=max_length / 6,
                horizontal_alignment=HorizontalAlignment.Center,
                vertical_alignment=VerticalAlignment.Center,
                fill="#E6E6E6",
            )
            Ellipse(
                width=length / 6,
                height=length / 6,
                horizontal_alignment=HorizontalAlignment.Center,
                vertical_alignment=VerticalAlignment.Center,
                fill=ACCENT_FILL,
            )

    with StackPanel(orientation=Orientation.Vertical, spacing=10):
        output = TextBlock(f"{len(bars)} 个项目", foreground=TEXT_SECONDARY)

        with ScrollViewer(
            max_height=260,
            max_width=460,
            horizontal_alignment=HorizontalAlignment.Left,
        ):
            repeater = ItemsRepeater(
                items=bars,
                item_template=bar_template,
                layout=StackLayout(orientation=Orientation.Vertical, spacing=8),
                max_width=437,
            )

        def add_bar(_sender, _args) -> None:
            # 用确定性的长度序列追加数据，方便反复点击观察列表变化。
            bars.append(float((len(bars) * 113 + 60) % 426))
            repeater.refresh()
            output.text = f"{len(bars)} 个项目"

        def remove_bar(_sender, _args) -> None:
            if bars:
                bars.pop()
            repeater.refresh()
            output.text = f"{len(bars)} 个项目"

        def change_layout(sender, _args) -> None:
            if sender.selected_item == "UniformGridLayout":
                repeater.layout = UniformGridLayout(
                    min_item_width=110,
                    min_item_height=110,
                    min_row_spacing=8,
                    min_column_spacing=8,
                )
                repeater.item_template = circle_template
            else:
                repeater.layout = StackLayout(orientation=Orientation.Vertical, spacing=8)
                repeater.item_template = bar_template
            # 修改布局或模板后刷新，按新外观重建所有项目元素。
            repeater.refresh()

        with StackPanel(orientation=Orientation.Horizontal, spacing=8):
            Button("添加项目", on_click=add_bar)
            Button("移除项目", on_click=remove_bar)

        RadioButtons(
            header="布局",
            items=["StackLayout", "UniformGridLayout"],
            selected_index=0,
            on_selection_changed=change_layout,
        )


def wrapping_flow_layout() -> None:
    """FlowLayout：等尺寸卡片自动换行，拖动滑块改变可用宽度。"""

    labels = [f"项目 {index}" for index in range(1, 17)]

    def flow_item_template(label: str) -> None:
        with Border(
            width=96,
            height=64,
            background=SURFACE_ALT,
            border_brush=BORDER,
            border_thickness=1,
            corner_radius=4,
        ):
            TextBlock(
                label,
                foreground=TEXT_PRIMARY,
                horizontal_alignment=HorizontalAlignment.Center,
                vertical_alignment=VerticalAlignment.Center,
            )

    with StackPanel(orientation=Orientation.Vertical, spacing=10):
        flow_repeater = ItemsRepeater(
            items=labels,
            item_template=flow_item_template,
            layout=FlowLayout(
                orientation=Orientation.Horizontal,
                line_alignment=FlowLayoutLineAlignment.Start,
                min_item_spacing=8,
                line_spacing=8,
            ),
            width=360,
            horizontal_alignment=HorizontalAlignment.Left,
        )

        def width_changed(sender, _args) -> None:
            # 滑块可能给出很小的值，这里保底，避免布局宽度缩到 0。
            flow_repeater.width = max(140.0, sender.value)

        Slider(
            header="换行宽度",
            width=300,
            minimum=140,
            maximum=480,
            value=360,
            step_frequency=20,
            horizontal_alignment=HorizontalAlignment.Left,
            on_value_changed=width_changed,
        )


def color_linked_tiles() -> None:
    """点击列表中的颜色按钮，右侧预览块与说明文字随之更新。"""

    colors = (
        ("蓝色", "#0000FF"),
        ("绯红色", "#DC143C"),
        ("深青色", "#008B8B"),
        ("深品红色", "#8B008B"),
        ("橙红色", "#FF4500"),
    )

    def color_template(color: tuple[str, str]) -> None:
        name, value = color

        def tile_clicked(_sender, _args) -> None:
            # preview 与 caption 在本函数后面创建，但点击发生时它们一定已经存在。
            preview.background = value
            caption.text = f"颜色预览：{name}"

        Button(
            name,
            on_click=tile_clicked,
            background=value,
            foreground="white",
            horizontal_alignment=HorizontalAlignment.Stretch,
        )

    with StackPanel(orientation=Orientation.Horizontal, spacing=16):
        with ScrollViewer(width=220, height=210):
            ItemsRepeater(
                items=colors,
                item_template=color_template,
                layout=StackLayout(orientation=Orientation.Vertical, spacing=6),
            )

        with StackPanel(orientation=Orientation.Vertical, spacing=8):
            caption = TextBlock("颜色预览：点击一个色块", foreground=TEXT_SECONDARY)
            preview = Border(
                width=170,
                height=150,
                background=ACCENT_FILL,
                corner_radius=8,
            )


def build_items_repeater_page(navigate: Callable[[str], None] | None = None) -> None:
    page = PAGE_LOOKUP["ItemsRepeater"]
    ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)
    ui.example_card(
        "基础 ItemsRepeater：切换布局与增删项目",
        "用 Python 列表为重复器提供数据。可以添加或移除项目，"
        "也可以在 StackLayout 与 UniformGridLayout 之间切换，"
        "让同一份数据以全新的外观重建。",
        basic_repeater,
    )
    ui.example_card(
        "用 FlowLayout 自动换行",
        "FlowLayout 会把等尺寸卡片自动换到新行。拖动滑块改变可用宽度，"
        "观察项目如何重新排列。",
        wrapping_flow_layout,
    )
    ui.example_card(
        "点击色块联动颜色预览",
        "每个色块都是由项目模板创建的 Button。点击其中一个，"
        "列表旁的预览块和说明文字会同步更新。",
        color_linked_tiles,
    )


__all__ = ["build_items_repeater_page"]
