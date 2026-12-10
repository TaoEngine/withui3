#!/usr/bin/env python
# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "winrt-runtime>=4.1",
#     "winrt-microsoft-windowsappsdk-winui>=4!2.6",
#     "winrt-microsoft-windowsappruntime-bootstrap>=4!2.6",
#     "winrt-windows-ui-xaml-interop>=4!10.0",
# ]
# ///
"""最小可运行的 WinUI 3 应用（纯 pywinrt，不依赖任何界面构建库）。

    uv run minimal_app.py
    $env:PYWINRT_SMOKE_EXIT_MS = "1200"; uv run minimal_app.py    # 自动关窗 + 打印 SMOKE 行
    $env:PYWINRT_BACKDROP = "acrylic";   uv run minimal_app.py    # mica(默认) / acrylic / none

退出码：0 正常；1 启动或构建期异常；2 非 Windows。
"""

from __future__ import annotations

import logging
import os
import sys
import traceback
from datetime import timedelta

SMOKE_MS = int(os.environ.get("PYWINRT_SMOKE_EXIT_MS", "0") or 0)
BACKDROP = os.environ.get("PYWINRT_BACKDROP", "mica").strip().lower()

LOG = logging.getLogger("minimal_app")

FAILED = False
CLICKS = 0


def smoke(message: str) -> None:
    """SMOKE 行是给外部断言用的协议输出，故意写 stdout（不是日志）。"""
    if SMOKE_MS:
        print(f"SMOKE: {message}", flush=True)


def build_ui():
    """用代码搭控件树：创建 → 设属性 → 追加到父节点集合。"""
    from winrt.microsoft.ui.xaml import HorizontalAlignment, VerticalAlignment
    from winrt.microsoft.ui.xaml.controls import Button, StackPanel, TextBlock

    panel = StackPanel()
    panel.spacing = 12
    panel.horizontal_alignment = HorizontalAlignment.CENTER
    panel.vertical_alignment = VerticalAlignment.CENTER

    title = TextBlock()
    title.text = "Hello, WinUI 3"
    title.font_size = 28

    label = TextBlock()
    label.text = "点击了 0 次"

    button = Button()  # content 是 object：放控件最省事，放 str 要 box_string

    def on_click(_sender, _args) -> None:
        global CLICKS
        CLICKS += 1
        label.text = f"点击了 {CLICKS} 次"
        smoke(f"click {CLICKS}")

    button.add_click(on_click)
    caption = TextBlock()
    caption.text = "点我"
    button.content = caption

    panel.children.append(title)
    panel.children.append(label)
    panel.children.append(button)

    if SMOKE_MS:  # 冒烟时自己点一次，证明事件链路通（不需要鼠标）
        from winrt.microsoft.ui.xaml.automation.peers import ButtonAutomationPeer

        try:
            ButtonAutomationPeer(button).invoke()
            smoke("invoked")
        except Exception as exc:  # noqa: BLE001
            LOG.warning("自动点击失败：%s", exc)

    return panel


def make_app_class():
    from winrt.microsoft.ui.xaml import Application
    from winrt.microsoft.ui.xaml.markup import IXamlMetadataProvider
    from winrt.microsoft.ui.xaml.xamltypeinfo import XamlControlsXamlMetaDataProvider

    class WinUIApp(Application, IXamlMetadataProvider):
        def __init__(self) -> None:
            super().__init__()
            self._provider = XamlControlsXamlMetaDataProvider()
            self._timer = None

        # IXamlMetadataProvider：三个方法原样转发，否则 XAML 类型/资源解析不可用
        def get_xaml_type(self, type_):
            return self._provider.get_xaml_type(type_)

        def get_xaml_type_by_full_name(self, name):
            return self._provider.get_xaml_type_by_full_name(name)

        def get_xmlns_definitions(self):
            return self._provider.get_xmlns_definitions()

        # 可覆写成员带前导下划线；异常绝不能穿回原生层
        def _on_launched(self, _args) -> None:
            try:
                self._launch()
            except BaseException:  # noqa: BLE001
                global FAILED
                FAILED = True
                traceback.print_exc()
                Application.current.exit()

        def _launch(self) -> None:
            from winrt.microsoft.ui.xaml import Window
            from winrt.microsoft.ui.xaml.controls import XamlControlsResources

            # 1) 合并控件资源，必须在创建控件之前
            Application.current.resources.merged_dictionaries.append(XamlControlsResources())

            # 2) 建窗口（bootstrap 之后才能建 XAML 对象）
            win = Window()
            win.title = "pywinrt minimal app"
            if BACKDROP not in ("", "none", "off"):
                try:
                    from winrt.microsoft.ui.xaml.media import (
                        DesktopAcrylicBackdrop,
                        MicaBackdrop,
                    )

                    win.system_backdrop = (
                        MicaBackdrop() if BACKDROP == "mica" else DesktopAcrylicBackdrop()
                    )
                    smoke("backdrop")
                except Exception as exc:  # noqa: BLE001
                    LOG.warning("backdrop 失败：%s", exc)

            # 3) 控件树 → content → 事件 → 冒烟定时器 → activate
            win.content = build_ui()
            smoke("content set")
            win.add_closed(self._on_closed)

            if SMOKE_MS:
                from winrt.microsoft.ui.dispatching import DispatcherQueue

                timer = DispatcherQueue.get_for_current_thread().create_timer()
                timer.interval = timedelta(milliseconds=SMOKE_MS)
                timer.is_repeating = False
                timer.add_tick(lambda t, _a: (t.stop(), win.close()))
                timer.start()
                self._timer = timer  # 必须保引用，否则可能不触发

            win.activate()
            smoke("launched")
            smoke("activated")

        def _on_closed(self, _sender=None, _args=None) -> None:
            self._timer = None
            smoke("closed")
            Application.current.exit()  # 防御性：有残留窗口/对话框时也能退

    return WinUIApp


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)-7s %(name)s: %(message)s")

    if sys.platform != "win32":
        LOG.error("这个模板只能在 Windows 上运行。")
        return 2

    try:  # Per-Monitor V2，必须在建窗口之前；失败只影响清晰度
        import ctypes

        ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
    except Exception:  # noqa: BLE001
        pass

    from winrt.microsoft.ui.xaml import Application
    from winrt.microsoft.windows.applicationmodel.dynamicdependency.bootstrap import (
        InitializeOptions,
        initialize,
    )

    AppClass = make_app_class()
    holder: list = []  # Application 实例必须保引用，否则可能被 GC

    def create_app(_params) -> None:
        try:
            holder.append(AppClass())
        except BaseException:  # noqa: BLE001
            global FAILED
            FAILED = True
            traceback.print_exc()
            try:
                Application.current.exit()
            except BaseException:  # noqa: BLE001
                pass

    shutdown = initialize(options=InitializeOptions.ON_NO_MATCH_SHOW_UI)
    try:
        Application.start(create_app)  # 阻塞到窗口关闭 / exit()
    finally:
        try:
            shutdown()
        except BaseException:  # noqa: BLE001
            traceback.print_exc()

    return 1 if FAILED else 0


if __name__ == "__main__":
    raise SystemExit(main())
