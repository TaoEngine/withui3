# API 地图与自省方法

> 模块在不在、包什么版本，**以 `scripts/env_report.py` 的输出为准**；
> 本文的模块表只是快照。类型签名以 `.venv/Lib/site-packages/**/*.pyi` 为准。

pywinrt 没有"一个包"：每个命名空间一个包、一个模块。找 API 的顺序是 **本地 `.pyi` → `dir()` → 官方文档 → PyPI 包页面**，不要反过来——网上的示例经常是 1.x/2.x/3.x 时代的。

## 目录

- [1. 包家族与模块前缀](#1-包家族与模块前缀)
- [2. WinUI 3 常用模块](#2-winui-3-常用模块)
- [3. 核心运行期模块](#3-核心运行期模块)
- [4. 怎么定位"这个类型在哪个包"](#4-怎么定位这个类型在哪个包)
- [5. 自省技巧](#5-自省技巧)
- [6. 官方文档索引](#6-官方文档索引)

## 1. 包家族与模块前缀

`[文档]`（4.0 起）

| API 来源 | 发行包 | 模块前缀 | 例子 |
|---|---|---|---|
| Windows SDK | 每个 WinRT 命名空间一个包，`winrt-Windows.*` | `winrt.windows.*` | `winrt.windows.foundation` |
| Windows App SDK | 每个 NuGet 组件一个包，`winrt-Microsoft.WindowsAppSDK.*` | `winrt.microsoft.*` | `winrt.microsoft.ui.xaml` |
| WinUI 2 | `winui2-Microsoft.UI.Xaml` | `winui2.microsoft.*` | — |
| WebView2 | `winrt-Microsoft.Web.WebView2` | `winrt.microsoft.web.webview2.*` | — |
| Bootstrap | `winrt-Microsoft.WindowsAppRuntime.Bootstrap` | `winrt.microsoft.windows.applicationmodel.dynamicdependency.bootstrap` | — |

**关键历史包袱**：3.x 时代 WinUI 3 用 `winui3.` 前缀，4.0 改回 `winrt.microsoft.*` `[文档]`。老示例里的 `from winui3.microsoft.ui.xaml import ...` 在本项目里是错的。

## 2. WinUI 3 常用模块

`[实测]` 本项目安装的包提供的模块（`find_spec` 全为 True，除 `winrt.windows.graphics`）。
**这张表是 2026-11-20 的快照**：动手前跑 `scripts/env_report.py`，以它的输出为准。

| 模块 | 里面有什么 |
|---|---|
| `winrt.microsoft.ui.xaml` | `Application`、`Window`、`UIElement`、`FrameworkElement`、`Style`、`ResourceDictionary`、`ElementTheme`、`HorizontalAlignment`、`VerticalAlignment` 等（140 个导出） |
| `winrt.microsoft.ui.xaml.controls` | 控件：`Button`、`TextBlock`、`StackPanel`、`Grid`、`ListView`、`NavigationView`、`TabView`、`ContentDialog`、`XamlControlsResources`… |
| `winrt.microsoft.ui.xaml.controls.primitives` | 模板部件、`ButtonBase` 等 |
| `winrt.microsoft.ui.xaml.media` | `Brush`、`SolidColorBrush`、`MicaBackdrop`、`DesktopAcrylicBackdrop`、`ImageBrush` |
| `winrt.microsoft.ui.xaml.media.imaging` | `BitmapImage`、`WriteableBitmap` |
| `winrt.microsoft.ui.xaml.markup` | `IXamlMetadataProvider`、`XamlReader` |
| `winrt.microsoft.ui.xaml.xamltypeinfo` | `XamlControlsXamlMetaDataProvider` |
| `winrt.microsoft.ui.xaml.automation.peers` | `ButtonAutomationPeer`（**无鼠标触发 Click 的手段**） |
| `winrt.microsoft.ui.dispatching` | `DispatcherQueue`、`DispatcherQueueController`、`DispatcherQueueTimer` |
| `winrt.microsoft.ui.windowing` | `AppWindow`、`AppWindowPresenter` |
| `winrt.microsoft.ui.composition` | 合成层（未使用） |

Windows SDK 侧：

| 模块 | 里面有什么 |
|---|---|
| `winrt.windows.foundation` | `Uri`、`Rect`、`Point`、`Size`、`DateTime`、`TimeSpan`、`IPropertyValue`、`PropertyValue` |
| `winrt.windows.foundation.collections` | `IVector`、`IMap`、`PropertySet`、`StringMap` |
| `winrt.windows.storage.streams` | `DataWriter`、`DataReader`、`InMemoryRandomAccessStream`、`Buffer` |
| `winrt.windows.graphics` | **未安装**：`SizeInt32`、`RectInt32`、`PointInt32` |
| `winrt.windows.ui` | `Color` / `Colors` / `WindowId`：**命名空间包本身是空的**，要装 `winrt-windows-ui` 才有导出（本机没装） |
| `winrt.windows.ui.text` | `TextDecorations`、`FontWeights`；没装时 import 会 `ModuleNotFoundError`，先 `pip install winrt-windows-ui-text` |

## 3. 核心运行期模块

这三个是 PyWinRT 自己的，不是 WinRT 命名空间，所以**只在官方 API 参考里有**：

| 模块 | 关键成员 |
|---|---|
| `winrt.runtime` | `init_apartment(ApartmentType.SINGLE_THREADED)`、`uninit_apartment()`、`ApartmentType` |
| `winrt.system` | `Object`（`as_`、`_runtime_class_name_`、`_iids_`）、`Array`、`box_*` / `unbox_*`、标量别名 `Int32` / `UInt32` / `Char16`… |
| `winrt.runtime.interop` | `as_interface(obj, iid)`、`get_activation_factory(cls, iid)`、`wrap_interface(capsule, type)`、`interface_pointer(obj)`、`hresult_error(hresult)`、`initialize_with_window(obj, hwnd)` |
| `winrt.system.hresult` | `HResult`（`int` 子类） |

`initialize_with_window` 在**未打包桌面应用**里很实用：文件选择器、打印对话框这类需要 owner HWND 的 WinRT 对象：

```python
from winrt.runtime.interop import initialize_with_window
initialize_with_window(picker, hwnd)
```

## 4. 怎么定位"这个类型在哪个包"

`[文档]` 4.0 起，缺包时错误信息本身会点名：

```
ModuleNotFoundError: No module named 'winrt.windows.storage'
The winrt-Windows.Storage package provides it.
```

没有错误信息时（或想提前确认）：

```python
import importlib.util
importlib.util.find_spec("winrt.windows.graphics")   # None 表示没装
```

再不行就查 PyPI 包页面——它会列出该包提供的模块。注意"某个包的类型被另一个包的方法返回时，那个包不一定跟着装"，这是 `ModuleNotFoundError` 的主要来源 `[文档]`。

包名规则：`winrt-<命名空间>`（点保留、大小写保留），例如 `winrt-Windows.Devices.Bluetooth`、`winrt-Microsoft.WindowsAppSDK.WinUI`。

## 5. 自省技巧

`[实测]` 这套流程能回答"这个对象到底支持什么"：

```python
import winrt.microsoft.ui.xaml as x
len([n for n in dir(x) if not n.startswith("_")])   # 140 个导出

obj._runtime_class_name_          # 'Microsoft.UI.Xaml.Controls.Button'
obj._iids_                        # 实现了哪些接口
hasattr(type(obj), "content")     # 属性是否存在（查类型，避免 getter 副作用）
dir(obj) / help(obj)              # 成员与签名
obj.as_(SomeInterface)            # 拿到其它接口
```

`.pyi` 是最准的来源：投影包是纯数据 + 类型存根，例如

```
.venv/Lib/site-packages/winrt/microsoft/ui/xaml/__init__.pyi
```

里就是全部属性/事件/重载的签名。查一个成员是属性还是事件、参数是 `object` 还是 `IReference<T>`，看存根比试错快。

`[实测]` `hasattr(type(obj), name)` 是判断属性是否存在的好办法（**查类型而不是实例**，避免 getter 副作用）；`dir()` 会混淆事件方法（`add_*` / `remove_*`），做候选提示时要过滤掉。

## 6. 官方文档索引

| 主题 | URL |
|---|---|
| 首页 / 安装 | https://pywinrt.readthedocs.io/en/latest/ · https://pywinrt.readthedocs.io/en/latest/installing/ |
| 类型系统（对象/结构体/枚举/集合/数组/装箱/日期） | https://pywinrt.readthedocs.io/en/latest/types/ |
| 线程与 apartment | https://pywinrt.readthedocs.io/en/latest/threads/ |
| API 参考总入口 | https://pywinrt.readthedocs.io/en/latest/api/ |
| `winrt.runtime` | https://pywinrt.readthedocs.io/en/latest/api/runtime/ |
| `winrt.runtime.interop` | https://pywinrt.readthedocs.io/en/latest/api/runtime.interop/ |
| `winrt.system` | https://pywinrt.readthedocs.io/en/latest/api/system/ |
| Bootstrap | https://pywinrt.readthedocs.io/en/latest/api/microsoft/windows/applicationmodel/dynamicdependency/bootstrap/ |
| 版本规则 | https://pywinrt.readthedocs.io/en/latest/versioning/ |
| 4.0 变更 / 从 3.x 迁移 | https://pywinrt.readthedocs.io/en/latest/release-notes/4.0/ |
| 冻结成 exe（PyInstaller hook） | https://pywinrt.readthedocs.io/en/latest/freezing/ |

WinUI 3 的**控件** API 不在 pywinrt 文档里——那是 WinRT 命名空间，去 Microsoft Learn 查（搜索 `Microsoft.UI.Xaml.Controls.Button`）。pywinrt 文档只描述投影机制和 PyWinRT 自己的模块。
