"""原生 TitleBar、Mica 背景与主题资源画刷的真窗口冒烟。

    $env:WITHUI3_SMOKE_EXIT_MS = "1600"
    uv run python tests/smoke_library_window.py

stdout 应出现 ``LIB3: titlebar-built``、``LIB3: theme-brush-ok``、
``LIB3: caption-colors-ok``、``LIB3: min-size-ok``，以及
``SMOKE: launched/activated/closed``；stderr 为空、退出码为 0。
"""

from __future__ import annotations

from datetime import timedelta

from winrt.microsoft.ui.dispatching import DispatcherQueue
from winrt.microsoft.ui.windowing import OverlappedPresenter

from withui3 import App, AutoSuggestBox, Border, Grid, StackPanel, TextBlock, TitleBar
from withui3.enums import Backdrop, HorizontalAlignment, Orientation

APP: App | None = None
TIMERS: list[object] = []


def titlebar_mica_page() -> None:
    with Grid(rows=("Auto", "*"), background="transparent"):
        with TitleBar(
            title="WithUI3 标题栏",
            is_pane_toggle_button_visible=False,
            is_back_button_visible=False,
            grid_row=0,
        ):
            AutoSuggestBox(
                placeholder_text="搜索控件和示例...",
                width=360,
                horizontal_alignment=HorizontalAlignment.Center,
            )
        print("LIB3: titlebar-built", flush=True)

        with StackPanel(
            orientation=Orientation.Vertical,
            spacing=12,
            margin=(28, 24, 28, 28),
            grid_row=1,
        ):
            TextBlock(
                "主题文字画刷",
                font_size=26,
                foreground="@TextFillColorPrimaryBrush",
            )
            TextBlock(
                "这张卡片使用原生主题资源画刷，会随浅色/深色主题自动切换。",
                foreground="@TextFillColorSecondaryBrush",
                text_wrapping=True,
            )
            with Border(
                padding=(16, 12, 16, 12),
                background="@CardBackgroundFillColorDefaultBrush",
                border_brush="@CardStrokeColorDefaultBrush",
                border_thickness=1,
                corner_radius=6,
            ):
                TextBlock(
                    "半透明卡片背景",
                    foreground="@TextFillColorPrimaryBrush",
                )
        print("LIB3: theme-brush-ok", flush=True)

    # 等首帧完成后核对标题栏按钮配色和最小尺寸确实生效。
    queue = DispatcherQueue.get_for_current_thread()
    if queue is not None and APP is not None:
        timer = queue.create_timer()
        timer.interval = timedelta(milliseconds=650)
        timer.is_repeating = False

        def verify(timer_: object, _args: object) -> None:
            timer_.stop()  # type: ignore[attr-defined]
            window = APP._window if APP is not None else None
            if window is None:
                print("LIB3: window-missing", flush=True)
                return
            bar = window.app_window.title_bar
            presenter = window.app_window.presenter.as_(OverlappedPresenter)
            foreground = bar.button_foreground_color
            hover = bar.button_hover_background_color
            print(
                "LIB3: caption-colors-ok"
                if foreground is not None and hover is not None and hover.a == 24
                else "LIB3: caption-colors-missing",
                flush=True,
            )
            print(
                "LIB3: min-size-ok"
                if presenter.preferred_minimum_width > 0
                and presenter.preferred_minimum_height > 0
                else "LIB3: min-size-missing",
                flush=True,
            )

        timer.add_tick(verify)
        timer.start()
        TIMERS.append(timer)


if __name__ == "__main__":
    app = App(
        titlebar_mica_page,
        scrollable=False,
        extends_content_into_title_bar=True,
    )
    app.window_backdrop = Backdrop.Mica
    app.window_title = "WithUI3 标题栏与 Mica"
    app.window_size = (900, 600)
    app.window_min_size = (720, 520)
    APP = app
    app.run()
