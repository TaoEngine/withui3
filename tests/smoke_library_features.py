"""新库能力的真窗口冒烟：Grid 行列、附加属性、非滚动 App、导航与搜索控件。

    $env:WITHUI3_SMOKE_EXIT_MS = "1800"
    uv run python tests/smoke_library_features.py

stdout 中应出现 LIB: 开头的检查结果，并且进程正常退出、stderr 为空。
"""

from __future__ import annotations

from withui3 import (
    App,
    AutoSuggestBox,
    FontIcon,
    Grid,
    InfoBar,
    NavigationView,
    NavigationViewItem,
    NavigationViewItemHeader,
    NavigationViewItemSeparator,
    StackPanel,
    TextBlock,
)
from withui3.enums import (
    HorizontalAlignment,
    InfoBarSeverity,
    NavigationViewPaneDisplayMode,
    Orientation,
    VerticalAlignment,
)


def library_features_page() -> None:
    from winrt.microsoft.ui.xaml.controls import Grid as NativeGrid

    status: TextBlock | None = None

    def on_selection_changed(sender, _args) -> None:
        item = sender.selected_item
        if isinstance(item, NavigationViewItem):
            if status is not None:
                status.text = f"Selected: {item.tag}"
            print(f"LIB: nav-selected={item.tag} wrapper=True", flush=True)

    with Grid(
        rows=("Auto", "*"),
        columns=("*", "Auto"),
        background="#F3F3F3",
        column_spacing=12,
        row_spacing=8,
    ) as root:
        heading = TextBlock(
            "WithUI3 library feature smoke",
            font_size=24,
            grid_row=0,
            grid_column=0,
            margin=(12, 8, 0, 4),
        )
        search = AutoSuggestBox(
            placeholder_text="Search controls and samples...",
            items=["Button", "Slider", "GridView"],
            width=420,
            grid_row=0,
            grid_column=1,
            margin=(0, 8, 12, 4),
        )

        print(
            "LIB: grid rows={} cols={}".format(
                len(root.native.row_definitions),
                len(root.native.column_definitions),
            ),
            flush=True,
        )
        print(
            "LIB: attached row={} column={}".format(
                NativeGrid.get_row(heading.native),
                NativeGrid.get_column(search.native),
            ),
            flush=True,
        )
        print(
            "LIB: thickness2={}".format(
                (
                    heading.native.margin.left,
                    heading.native.margin.top,
                    heading.native.margin.right,
                    heading.native.margin.bottom,
                )
            ),
            flush=True,
        )

        with NavigationView(
            grid_row=1,
            grid_column=0,
            grid_column_span=2,
            is_settings_visible=False,
            pane_display_mode=NavigationViewPaneDisplayMode.Left,
            open_pane_length=220,
            on_selection_changed=on_selection_changed,
        ) as nav:
            NavigationViewItemHeader("LIBRARY")
            with NavigationViewItem("Home", tag="home") as home_item:
                FontIcon(glyph="\ue80f")
                NavigationViewItem("Nested", tag="nested")
            NavigationViewItem("Details", tag="details")
            NavigationViewItemSeparator()

            with StackPanel(
                orientation=Orientation.Vertical,
                spacing=10,
                margin=(16, 16, 16, 16),
                max_width=620,
                horizontal_alignment=HorizontalAlignment.Left,
                vertical_alignment=VerticalAlignment.Top,
            ):
                InfoBar(
                    title="Library check",
                    message="NavigationView, AutoSuggestBox and InfoBar are live.",
                    severity=InfoBarSeverity.Informational,
                    is_closable=False,
                    is_open=True,
                )
                status = TextBlock("Awaiting selection", foreground="#5F5F5F")
                with StackPanel(
                    background="#FFFFFF",
                    border_brush="#DDDDDD",
                    border_thickness=1,
                    corner_radius=6,
                    padding=(10, 8, 10, 8),
                    spacing=4,
                ) as card:
                    TextBlock("Decorated StackPanel")
                    TextBlock("children property should count two items.")
                print(f"LIB: decorated-children={len(card.children)}", flush=True)

    print(f"LIB: nav-items={len(nav.native.menu_items)}", flush=True)
    print(
        f"LIB: auto-suggest-items={len(search.native.items)}",
        flush=True,
    )
    nav.native.selected_item = home_item.native
    print(
        f"LIB: selected-is-wrapper={nav.selected_item is home_item}",
        flush=True,
    )
    search.text = "Button"


if __name__ == "__main__":
    app = App(library_features_page, scrollable=False)
    app.window_title = "WithUI3 Library Features"
    app.window_size = (980, 620)
    app.run()
