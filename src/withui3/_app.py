"""应用生命周期：Bootstrap → Application → Window → 页面 → 退出。

``App`` 只保存配置，构造时不会创建任何 XAML 对象；真正创建窗口和控件都在
Windows App SDK Bootstrap 之后（``_on_launched`` 里）。
"""

from __future__ import annotations

import ctypes
import os
import sys
import traceback
from datetime import timedelta
from enum import Enum
from typing import Any, Callable

from winrt.microsoft.ui.xaml import Application, Window
from winrt.microsoft.ui.xaml.controls import XamlControlsResources
from winrt.microsoft.ui.xaml.markup import IXamlMetadataProvider
from winrt.microsoft.ui.xaml.xamltypeinfo import XamlControlsXamlMetaDataProvider
from winrt.microsoft.windows.applicationmodel.dynamicdependency.bootstrap import (
    InitializeOptions,
    initialize,
)

from ._core import Element, begin_page, end_page, live_elements
from .panels import StackPanel

SWP_NOMOVE = 0x0002
SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010


class App:
    """一个窗口的 WinUI 3 应用。"""

    def __init__(self, page: Callable[[], None] | None = None) -> None:
        self.page = page
        self.window_title = "WithUI3"
        self.window_size: tuple[int, int] = (800, 600)
        self.window_backdrop: Any = None

        self._window: Window | None = None
        self._timer: Any = None
        self._closed = False
        self._failed = False

    # ------------------------------------------------------------------ 生命周期

    def run(self) -> None:
        """启动消息循环，直到窗口关闭。构建或启动失败时以退出码 1 结束。"""
        if sys.platform != "win32":
            raise RuntimeError("withui3 只支持 Windows")

        _set_dpi_awareness()

        holder: list[Any] = []  # Application 实例必须保引用

        def create_app(_params: Any) -> None:
            try:
                holder.append(_WithUIApplication(self))
            except BaseException:  # noqa: BLE001
                self._failed = True
                traceback.print_exc()
                try:
                    Application.current.exit()
                except BaseException:  # noqa: BLE001
                    pass

        shutdown = initialize(options=InitializeOptions.ON_NO_MATCH_SHOW_UI)
        try:
            Application.start(create_app)  # 阻塞到消息循环退出
        finally:
            try:
                shutdown()
            except BaseException:  # noqa: BLE001
                traceback.print_exc()

        if self._failed:
            raise SystemExit(1)

    # ------------------------------------------------------------------ 页面

    def _build_page(self) -> Element:
        if self.page is None:
            raise RuntimeError("App 没有设置页面构建函数")
        begin_page()
        try:
            self.page()
        finally:
            roots = end_page()

        if not roots:
            raise RuntimeError("页面没有创建任何元素")
        if len(roots) == 1:
            return roots[0]

        # 多个顶层元素：自动包一层纵向 StackPanel。
        panel = StackPanel()
        for root in roots:
            panel._add_child(root)
        return panel


class _WithUIApplication(Application, IXamlMetadataProvider):
    """Application 子类：合并控件资源、建窗口、挂页面。"""

    def __init__(self, app: App) -> None:
        super().__init__()
        self._app = app
        self._provider = XamlControlsXamlMetaDataProvider()
        self._timer: Any = None
        self._interact_timer: Any = None
        self._image_timer: Any = None

    # IXamlMetadataProvider：三个方法原样转发，否则 XAML 类型/资源解析不可用。
    def get_xaml_type(self, type_: Any) -> Any:
        return self._provider.get_xaml_type(type_)

    def get_xaml_type_by_full_name(self, name: str) -> Any:
        return self._provider.get_xaml_type_by_full_name(name)

    def get_xmlns_definitions(self) -> Any:
        return self._provider.get_xmlns_definitions()

    # 可覆写成员带前导下划线；异常绝不能穿回原生层。
    def _on_launched(self, _args: Any) -> None:
        try:
            self._launch()
        except BaseException:  # noqa: BLE001
            self._app._failed = True
            traceback.print_exc()
            try:
                Application.current.exit()
            except BaseException:  # noqa: BLE001
                pass

    def _launch(self) -> None:
        app = self._app

        # 1) 合并控件资源，必须在创建控件之前。
        Application.current.resources.merged_dictionaries.append(XamlControlsResources())

        # 2) 建窗口。Bootstrap 之后才能建 XAML 对象。
        win = Window()
        app._window = win
        self._window = win
        win.title = app.window_title or "WithUI3"
        _apply_backdrop(win, app.window_backdrop)

        # 3) 页面 → 窗口内容。外层套 ScrollViewer：小窗口里内容超长时仍可滚动，
        #    这也是 WinUI Gallery 每个示例页的做法。
        root = app._build_page()
        win.content = _wrap_scrollable(root.native)

        # 4) 显示窗口。尺寸必须在 activate 之后设置：WinUI 首次激活会把窗口
        #    恢复成默认尺寸，activate 之前的 SetWindowPos 会被覆盖。
        win.add_closed(self._on_closed)
        win.activate()
        _apply_window_size(win, app.window_size)

        if _smoke_ms() > 0:
            print("SMOKE: launched", flush=True)
            print("SMOKE: activated", flush=True)
            self._smoke()

    def _smoke(self) -> None:
        """冒烟模式：可选模拟交互，然后定时关窗，不依赖鼠标。"""
        from winrt.microsoft.ui.dispatching import DispatcherQueue

        from .controls import Image

        queue = DispatcherQueue.get_for_current_thread()
        if queue is None:
            return

        ms = _smoke_ms()
        if os.environ.get("WITHUI3_SMOKE_INTERACT"):
            # 等首帧布局/Loaded 之后再操作，否则 RatingControl 这类控件还不会抛事件。
            interact_timer = queue.create_timer()
            interact_timer.interval = timedelta(milliseconds=min(250, max(1, ms // 3)))
            interact_timer.is_repeating = False

            def tick_interact(t: Any, _args: Any) -> None:
                try:
                    t.stop()
                    _smoke_interact()
                except BaseException:  # noqa: BLE001
                    traceback.print_exc()

            interact_timer.add_tick(tick_interact)
            interact_timer.start()
            self._interact_timer = interact_timer

        if any(isinstance(element, Image) for element in live_elements()):
            image_timer = queue.create_timer()
            image_timer.interval = timedelta(milliseconds=max(1, int(ms * 0.6)))
            image_timer.is_repeating = False
            image_timer.add_tick(lambda t, _a: (t.stop(), _smoke_report_images()))
            image_timer.start()
            self._image_timer = image_timer

        timer = queue.create_timer()
        timer.interval = timedelta(milliseconds=ms)
        timer.is_repeating = False

        def tick(t: Any, _args: Any) -> None:
            # 回调异常不能穿回原生层：这个 tick 里任何异常都会让进程直接消失。
            try:
                t.stop()
                self._window.close()
            except BaseException:  # noqa: BLE001
                traceback.print_exc()

        timer.add_tick(tick)
        timer.start()
        self._timer = timer  # 必须保引用，否则可能不触发

    def _on_closed(self, _sender: Any = None, _args: Any = None) -> None:
        if self._app._closed:
            return
        self._app._closed = True
        self._timer = None
        self._interact_timer = None
        self._image_timer = None
        if _smoke_ms() > 0:
            print("SMOKE: closed", flush=True)
        try:
            Application.current.exit()
        except BaseException:  # noqa: BLE001
            pass


# ---------------------------------------------------------------------- 窗口


def _wrap_scrollable(element: Any) -> Any:
    from winrt.microsoft.ui.xaml.controls import ScrollBarVisibility, ScrollViewer

    viewer = ScrollViewer()
    viewer.padding = (16, 16, 16, 16)
    viewer.vertical_scroll_bar_visibility = ScrollBarVisibility.AUTO
    viewer.horizontal_scroll_bar_visibility = ScrollBarVisibility.DISABLED
    viewer.content = element
    return viewer


def _set_dpi_awareness() -> None:
    try:  # Per-Monitor V2，必须在建窗口之前；失败只影响清晰度。
        ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
    except Exception:  # noqa: BLE001
        pass


def _apply_backdrop(win: Window, backdrop: Any) -> None:
    if backdrop is None:
        return
    key = backdrop.value if isinstance(backdrop, Enum) else str(backdrop).lower()
    if key in ("", "none", "default"):
        return
    try:
        from winrt.microsoft.ui.xaml.media import (
            DesktopAcrylicBackdrop,
            MicaBackdrop,
        )

        win.system_backdrop = (
            MicaBackdrop() if key == "mica" else DesktopAcrylicBackdrop()
        )
    except Exception:  # noqa: BLE001 - Windows 10 没有 Mica，降级即可
        pass


def _window_handle(title: str) -> int:
    """按当前进程 + 窗口类查找主窗口，避免抓到别的 WinUI 窗口。"""
    user32 = ctypes.windll.user32
    user32.EnumWindows.restype = ctypes.c_int
    user32.GetWindowThreadProcessId.restype = ctypes.c_ulong
    user32.GetWindowTextLengthW.restype = ctypes.c_int
    user32.GetClassNameW.restype = ctypes.c_int
    user32.IsWindowVisible.restype = ctypes.c_int

    pid = os.getpid()
    candidates: list[tuple[int, str, bool]] = []

    @ctypes.WINFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p)
    def callback(hwnd: int, _lparam: int) -> int:
        owner = ctypes.c_ulong()
        user32.GetWindowThreadProcessId(ctypes.c_void_p(hwnd), ctypes.byref(owner))
        if owner.value != pid:
            return 1
        class_name = ctypes.create_unicode_buffer(256)
        user32.GetClassNameW(ctypes.c_void_p(hwnd), class_name, 256)
        if class_name.value != "WinUIDesktopWin32WindowClass":
            return 1
        length = user32.GetWindowTextLengthW(ctypes.c_void_p(hwnd))
        buffer = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(ctypes.c_void_p(hwnd), buffer, length + 1)
        visible = bool(user32.IsWindowVisible(ctypes.c_void_p(hwnd)))
        candidates.append((hwnd, buffer.value, visible))
        return 1

    user32.EnumWindows(callback, None)
    if not candidates:
        return 0
    if title:
        for hwnd, text, _visible in candidates:
            if text == title:
                return hwnd
    visible = [item for item in candidates if item[2]]
    return (visible or candidates)[0][0]


def _apply_window_size(win: Window, size: Any) -> bool:
    """把 DIP 尺寸换算成物理像素后用 SetWindowPos 设置。"""
    if not size:
        return False
    try:
        width, height = int(size[0]), int(size[1])
    except (TypeError, ValueError, IndexError):
        return False

    hwnd = _window_handle(win.title)
    if not hwnd:
        return False

    user32 = ctypes.windll.user32
    user32.GetDpiForWindow.restype = ctypes.c_uint
    user32.GetDpiForWindow.argtypes = (ctypes.c_void_p,)
    user32.SetWindowPos.restype = ctypes.c_int
    user32.SetWindowPos.argtypes = (
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_uint,
    )

    try:
        dpi = user32.GetDpiForWindow(ctypes.c_void_p(hwnd)) or 96
    except AttributeError:  # Windows 10 1607 之前没有这个 API
        dpi = 96
    scale = dpi / 96.0
    user32.SetWindowPos(
        ctypes.c_void_p(hwnd),
        None,
        0,
        0,
        int(width * scale),
        int(height * scale),
        SWP_NOMOVE | SWP_NOZORDER | SWP_NOACTIVATE,
    )
    return True


# ---------------------------------------------------------------------- 冒烟


def _smoke_ms() -> int:
    try:
        return int(os.environ.get("WITHUI3_SMOKE_EXIT_MS", "0") or 0)
    except ValueError:
        return 0


def _smoke_interact() -> None:
    """用代码触发第一组可交互控件，证明事件绑定和 sender 代理都通。"""
    from winrt.microsoft.ui.xaml.automation.peers import (
        ButtonAutomationPeer,
        RepeatButtonAutomationPeer,
    )

    from .controls import (
        Button,
        CheckBox,
        ComboBox,
        GridView,
        HyperlinkButton,
        RadioButton,
        RadioButtons,
        RepeatButton,
        Slider,
        TextBlock,
        ToggleSwitch,
    )

    elements = live_elements()

    def first(predicate: Callable[[Element], bool]) -> Element | None:
        return next((element for element in elements if predicate(element)), None)

    target = first(
        lambda e: isinstance(e, Button)
        and not isinstance(e, HyperlinkButton)
        and "click" in e._events
    )
    if target is not None:
        try:
            if isinstance(target, RepeatButton):
                RepeatButtonAutomationPeer(target.native).invoke()
            else:
                ButtonAutomationPeer(target.native).invoke()
            print("SMOKE: interact click", flush=True)
        except Exception as exc:  # noqa: BLE001
            print(f"SMOKE: interact click failed: {exc}", flush=True)

    def toggle_switch(element: Element) -> None:
        # 先开再关：无论初始状态如何都会触发两次 Toggled，最后停在“关”。
        element.native.is_on = True
        element.native.is_on = False

    actions: list[tuple[str, type, str, Callable[[Element], None]]] = [
        ("checked", CheckBox, "checked", lambda e: setattr(e.native, "is_checked", True)),
        ("toggled", ToggleSwitch, "toggled", toggle_switch),
        ("value_changed", Slider, "value_changed", lambda e: setattr(e.native, "value", 42)),
        (
            "selection_changed",
            ComboBox,
            "selection_changed",
            lambda e: setattr(e.native, "selected_index", 1),
        ),
        (
            "selection_changed",
            RadioButtons,
            "selection_changed",
            lambda e: setattr(e.native, "selected_index", 1),
        ),
        (
            "selection_changed",
            GridView,
            "selection_changed",
            lambda e: setattr(e.native, "selected_index", 0),
        ),
        ("checked", RadioButton, "checked", lambda e: setattr(e.native, "is_checked", True)),
    ]
    for label, kind, event, action in actions:
        element = first(lambda e, k=kind, ev=event: isinstance(e, k) and ev in e._events)
        if element is None:
            continue
        try:
            action(element)
            print(f"SMOKE: interact {label}", flush=True)
        except Exception as exc:  # noqa: BLE001
            print(f"SMOKE: interact {label} failed: {exc}", flush=True)

    for index, element in enumerate(elements):
        if isinstance(element, TextBlock):
            print(f"SMOKE: text[{index}]={element.native.text!r}", flush=True)


def _smoke_report_images() -> None:
    """打印每张图片解码后的像素尺寸，0x0 表示 ImageFailed。"""
    from winrt.microsoft.ui.xaml.media.imaging import BitmapImage

    from .controls import Image

    for index, element in enumerate(live_elements()):
        if not isinstance(element, Image):
            continue
        try:
            bitmap = element.native.source.as_(BitmapImage)
            print(
                f"SMOKE: image[{index}] {bitmap.pixel_width}x{bitmap.pixel_height}",
                flush=True,
            )
        except BaseException as exc:  # noqa: BLE001
            print(f"SMOKE: image[{index}] unavailable: {exc}", flush=True)
