# 启动链路：Bootstrap → Application → Window → 退出

> 开工前先跑 `scripts/env_report.py` 确认环境；可直接运行的版本是 `scripts/minimal_app.py`。
> 标 `[实测]` 的结论都在这台 Windows 11 + pywinrt 4.1 上跑过。

任何 pywinrt WinUI 3 应用都走这条链路。**顺序本身就是正确性的一部分**，不是风格问题。

## 目录

- [1. 硬性顺序](#1-硬性顺序)
- [2. Apartment](#2-apartment)
- [3. Bootstrap](#3-bootstrap)
- [4. Application 子类](#4-application-子类)
- [5. 合并 XamlControlsResources](#5-合并-xamlcontrolsresources)
- [6. Window](#6-window)
- [7. DPI 感知](#7-dpi-感知)
- [8. 窗口尺寸](#8-窗口尺寸)
- [9. 背景材质](#9-背景材质)
- [10. 退出与异常路径](#10-退出与异常路径)

## 1. 硬性顺序

`[实测]` 全链路已在 Windows 11 + App SDK 2.6.x 跑通（`examples/01_hello.py`，退出码 0、stderr 空）：

1. `SetProcessDpiAwarenessContext(-4)`（Per-Monitor V2，**必须在建窗口之前**）
2. `initialize(options=ON_NO_MATCH_SHOW_UI)`（Windows App SDK Bootstrap）
3. `Application.start(init_cb)` —— **阻塞**到消息循环退出；`init_cb` 里创建 Application 实例
4. `on_launched` 里：合并 `XamlControlsResources` → `Window()`
5. 设置 `title` → `size` → `backdrop` → `setup(window)`
6. 以 Window 为根执行 `build()`
7. `activate()`；关窗后 `dispose()` 节点树 → `Application.current.exit()` → `Application.start` 返回 → `shutdown()`

顺序里最容易错的只有一处：**第 4 步的所有 XAML 对象都在第 2 步之后**。`App(...)` 构造函数里创建 `MicaBackdrop()` 会 `OSError -2147221164`，就是这样来的。

## 2. Apartment

`[文档]` 每个 WinRT 线程都在一个 COM apartment 里。没有 UI 的线程默认进 MTA；**跑界面的线程必须是 STA**，在创建任何界面对象之前：

```python
from winrt.runtime import ApartmentType, init_apartment
init_apartment(ApartmentType.SINGLE_THREADED)
```

`[实测]` 用 `Application.start()` 启动的 WinUI 3 应用，UI 线程已经是 STA，模板里没有显式调用 `init_apartment`，一切正常。只有你自己新建 UI 线程时才需要它。

STA 带来的两个后果（后面 `[文档]` 结论在 `threads-and-async.md` 展开）：

- 异步操作的阻塞式 `get()` / `wait()` 抛 `RuntimeError`（避免冻界面）；
- XAML 元素只能在创建它的线程上使用，跨线程 → `OSError` + `RPC_E_WRONG_THREAD`。

## 3. Bootstrap

`[文档]` + `[实测]`

```python
from winrt.microsoft.windows.applicationmodel.dynamicdependency.bootstrap import (
    InitializeOptions, initialize,
)

shutdown = initialize(options=InitializeOptions.ON_NO_MATCH_SHOW_UI)
try:
    ...
finally:
    shutdown()
```

- 签名：`initialize(version=RELEASE_VERSION, min_version=RUNTIME_VERSION, options=NONE) -> Shutdown`。
- `Shutdown` 既可直接调用，也可当上下文管理器；重复关闭无副作用；**被 GC 掉而没关闭**会抛 `RuntimeWarning` —— 所以一定要显式持有并调用它。
- `initialize()` 失败抛 `OSError`。
- 不初始化 Bootstrap 就直接碰 XAML 运行时，会 `OSError [WinError -2147221164] 没有注册类`。

## 4. Application 子类

`[实测]` 三件事缺一不可：

```python
from winrt.microsoft.ui.xaml import Application
from winrt.microsoft.ui.xaml.markup import IXamlMetadataProvider
from winrt.microsoft.ui.xaml.xamltypeinfo import XamlControlsXamlMetaDataProvider

class WinUIApp(Application, IXamlMetadataProvider):
    def __init__(self):
        super().__init__()
        self._provider = XamlControlsXamlMetaDataProvider()

    # IXamlMetadataProvider：三个方法原样转发
    def get_xaml_type(self, type_): return self._provider.get_xaml_type(type_)
    def get_xaml_type_by_full_name(self, name): return self._provider.get_xaml_type_by_full_name(name)
    def get_xmlns_definitions(self): return self._provider.get_xmlns_definitions()

    def _on_launched(self, args):   # ← 带下划线
        ...
```

- **可覆写成员带前导下划线**（`[文档]` 的命名规则）。写成 `on_launched` 不会报错，只是永远不触发。
- 多继承里的第二个基类只能是 **WinRT 接口**；加 Python mixin、第二个 runtime class 或 `typing.Generic` 都抛 `TypeError` `[文档]`。
- 实例必须自己保引用（`holder.append(app)`），否则可能被 GC `[实测]`。
- `[文档]` 4.0 起：`__init__` 里调用 `super().__init__()` 之前，实例没有任何 WinRT 成员可用；可覆写成员一律带下划线。
- 需要自定义 runtime class 名时用 `class X(Page, runtime_class_name="MyApp.MainPage")` `[文档]`。

## 5. 合并 XamlControlsResources

`[实测]` 必须在创建任何控件之前：

```python
Application.current.resources.merged_dictionaries.append(XamlControlsResources())
```

两个坑：

- `[实测]` 迭代 `merged_dictionaries` 时 `type(d).__name__` 一律是 `"ResourceDictionary"`，**看不到派生类型**，所以 `isinstance(d, XamlControlsResources)` 判重不可靠。当前实现每个进程只合并一次。
- `[文档]` 漏掉这一步的典型症状是控件没有模板（空白/纯文本），而不是抛异常。

## 6. Window

`[实测]`

```python
win = Window()
win.title = "标题"            # string，直接传 str
win.content = panel           # 单值 UIElement；读回来是基类 UIElement
win.add_closed(on_closed)     # (sender, args)；args 是 WindowEventArgs
win.activate()                # 之后 win.visible == True
win.close()                   # 触发 Closed
win.bounds                    # Windows.Foundation.Rect（DIP）
win.app_window                # Microsoft.UI.Windowing.AppWindow
```

- `[实测]` `dispatcher_shutdown_mode` 默认 `ON_LAST_WINDOW_CLOSE`：关最后一个窗口，`Application.start` 自然返回，**不调 `exit()` 也行**；模板仍显式 `exit()` 作为防御（多窗口、未关对话框）。
- `[实测]` 默认窗口 `bounds` ≈ 1184×571 DIP（96 DPI 下 `GetWindowRect` 1200×610 px）。
- `[实测]` `Closed` 的 `sender` 是 `winrt.system.Object` 包装，不是 Window 实例。
- `[未验证]` 自定义标题栏（`ExtendsContentIntoTitleBar` + `SetTitleBar`）本项目没做；要改标题栏先写 spike，或用 `setup(window)` 逃生口。

## 7. DPI 感知

`[实测]` 建窗口之前：

```python
import ctypes
ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))  # Per-Monitor V2
```

失败只影响清晰度，降级为警告即可。`[未验证]` 高 DPI（150%/200%）下的视觉与尺寸换算没测过，只有 96 DPI 数据。

## 8. 窗口尺寸

`[实测]` 推荐路径是 `win.app_window.resize((w, h))`，但它需要 `SizeInt32`，而 `SizeInt32` 来自**独立包** `winrt-windows-graphics`：

```python
import importlib.util
if importlib.util.find_spec("winrt.windows.graphics"):
    win.app_window.resize((w, h))
else:
    # Win32 兜底：DIP → 物理像素，再 SetWindowPos
    ...
```

注意 `[实测]`：pyi 里写的是 `resize(size: SizeInt32 | tuple[int, int])`，看起来支持 tuple，但**类型解析仍然要 import `winrt.windows.graphics`**，缺包时 tuple 也救不了。缺包报的是 `ModuleNotFoundError`。

可用的 Win32 兜底（`[实测]` 生效）：

```python
hwnd = user32.FindWindowW(None, title)                        # title 必须唯一
hwnd = user32.FindWindowW("WinUIDesktopWin32WindowClass", None)  # 类名可用
# "Microsoft.UI.Win32" 实测返回 0，不要用
dpi = user32.GetDpiForWindow(hwnd) or 96
scale = dpi / 96.0
user32.SetWindowPos(hwnd, 0, 0, 0,
                    int(width * scale), int(height * scale),
                    0x0002 | 0x0004 | 0x0010)                # NOMOVE | NOZORDER | NOACTIVATE
```

`[实测]` 96 DPI 下 `(480, 300)` 设完 `GetWindowRect` 正好 480×300。兜底路径**不要往 stderr 打警告**——它是设计好的路径，会毁掉"stderr 为空"的冒烟判定；只有两条路都失败才警告。

## 9. 背景材质

`[实测]` Mica / 亚克力在 Windows 11 25H2 生效：

```python
from winrt.microsoft.ui.xaml.media import DesktopAcrylicBackdrop, MicaBackdrop
win.system_backdrop = MicaBackdrop()          # 或 DesktopAcrylicBackdrop()
```

- 必须在 **bootstrap 之后**创建（`on_launched` 里），这就是 `App(backdrop=...)` 只收 `"mica"` / `"acrylic"` 字符串的原因。
- `[实测]` 从 `setup` 里读回 `win.system_backdrop` 得到的是投影基类 `SystemBackdrop`，判断是否成功要看创建时的具体类名，不要靠读回值。
- 设置失败只警告、不中断启动（Windows 10 没有 Mica）。
- `[未验证]` Windows 10 上的降级表现。

## 10. 退出与异常路径

`[实测]` 两种关窗方式都干净（`exit code 0`、stderr 空）：

- 自然返回：靠 `ON_LAST_WINDOW_CLOSE`，`Closed` 里什么都不做；
- 显式退出：`Closed` 里调 `Application.current.exit()`。

推荐做法：`Closed` → 释放应用状态（幂等，带 `_closed` 守卫）→ `Application.current.exit()` → `start` 返回 → `shutdown()`。

构建期异常绝不能穿回原生层：

- `on_launched` 整体 `try/except BaseException` → 打印 traceback → dispose 根节点 → `exit()` → `SystemExit(1)`；
- 事件 / timer 回调里的异常交给 `report_error()`（`_errors.py`），只打印不退出。

`[未验证]` Python 异常穿回 C++ 原生层后是否会让进程直接死。当前策略是"处处 try/except"，所以没有实测数据。
