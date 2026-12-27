"""第二批库控件的真窗口冒烟：进度条、进度环、徽标、展开器、列表与菜单分隔线。

    $env:WITHUI3_SMOKE_EXIT_MS = "1800"
    uv run python tests/smoke_library_controls.py

stdout 应出现 LIB2: 开头的检查 marker（progress-bar / progress-ring / info-badge /
expander / listview / menu / selected），以及 SMOKE: launched / activated / closed；
进程退出码为 0 且 stderr 为空。页面构建完成后会以代码选中 ListView 第一项，
由 SelectionChanged handler 打印 LIB2: selected=Alpha 并更新页面上的输出文字。
"""

from __future__ import annotations

from withui3 import (
    App,
    Button,
    Expander,
    InfoBadge,
    ListView,
    ListViewItem,
    MenuFlyout,
    MenuFlyoutItem,
    MenuFlyoutSeparator,
    ProgressBar,
    ProgressRing,
    StackPanel,
    TextBlock,
)
from withui3.enums import HorizontalAlignment, Orientation, Placement, VerticalAlignment


def library_controls_page() -> None:
    """声明全部控件；构建结束后打印 LIB2 检查结果并触发一次列表选择。"""

    selection_status: TextBlock | None = None

    def on_selection_changed(sender, _args) -> None:
        # selected_item 可能是包装对象、原生对象或 None：只打印可解释的文本。
        item = sender.selected_item
        if item is None:
            label = "none"
        elif isinstance(item, ListViewItem):
            label = str(item.content)
        else:
            label = "unknown"
        if selection_status is not None:
            selection_status.text = f"Selected: {label}"
        print(f"LIB2: selected={label}", flush=True)

    def on_menu_item_click(sender, _args) -> None:
        print(f"LIB2: menu-item={sender.text}", flush=True)

    with StackPanel(
        orientation=Orientation.Vertical,
        spacing=12,
        max_width=560,
        horizontal_alignment=HorizontalAlignment.Left,
    ) as root:
        TextBlock("WithUI3 library controls smoke", font_size=24)

        progress_bar = ProgressBar(
            value=40,
            maximum=100,
            width=300,
            is_indeterminate=False,
            horizontal_alignment=HorizontalAlignment.Left,
        )

        with StackPanel(orientation=Orientation.Horizontal, spacing=12):
            progress_ring = ProgressRing(is_active=True, width=40, height=40)
            TextBlock(
                "ProgressRing is active",
                vertical_alignment=VerticalAlignment.Center,
            )

        with StackPanel(orientation=Orientation.Horizontal, spacing=8):
            TextBlock(
                "Unread notifications",
                vertical_alignment=VerticalAlignment.Center,
            )
            info_badge = InfoBadge(value=7)

        # 内容 TextBlock 必须写在 Expander 的 with 块内，才会成为 Expander.content。
        with Expander(header="Details", is_expanded=True) as expander:
            TextBlock(
                "An Expander keeps secondary content out of the way until it is "
                "needed. This TextBlock is declared inside the Expander's with block.",
                text_wrapping=True,
            )

        selection_status = TextBlock("Selected: none", foreground="#5F5F5F")

        with ListView(
            width=320,
            height=140,
            horizontal_alignment=HorizontalAlignment.Left,
            on_selection_changed=on_selection_changed,
        ) as list_view:
            ListViewItem("Alpha")
            ListViewItem("Beta")

        with Button("Show menu", horizontal_alignment=HorizontalAlignment.Left):
            with MenuFlyout(placement=Placement.Bottom) as menu_flyout:
                MenuFlyoutItem("Open", on_click=on_menu_item_click)
                MenuFlyoutSeparator()
                MenuFlyoutItem("Close", on_click=on_menu_item_click)

    print(
        "LIB2: progress-bar value={:g} maximum={:g} indeterminate={}".format(
            progress_bar.native.value,
            progress_bar.native.maximum,
            progress_bar.native.is_indeterminate,
        ),
        flush=True,
    )
    print(f"LIB2: progress-ring active={progress_ring.native.is_active}", flush=True)
    print(f"LIB2: info-badge value={info_badge.native.value}", flush=True)
    print(
        "LIB2: expander expanded={} is-textblock={}".format(
            expander.native.is_expanded,
            isinstance(expander.content, TextBlock),
        ),
        flush=True,
    )
    print(f"LIB2: listview items={len(list_view.native.items)}", flush=True)
    print(f"LIB2: menu items={len(menu_flyout.native.items)}", flush=True)
    print(f"LIB2: root children={len(root.children)}", flush=True)

    # 页面构建完成后以代码选中第一项，触发 SelectionChanged 并验证 handler。
    list_view.native.selected_index = 0
    print(
        f"LIB2: selected-wrapper={isinstance(list_view.selected_item, ListViewItem)}",
        flush=True,
    )


if __name__ == "__main__":
    app = App(library_controls_page)
    app.window_title = "WithUI3 Library Controls"
    app.window_size = (760, 680)
    app.run()
