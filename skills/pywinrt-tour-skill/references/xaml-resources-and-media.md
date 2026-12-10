# 资源、主题、图片与窗口材质

> 开工前先跑 `scripts/env_report.py`。资源 key 是否存在无法静态确认，用 `lookup()` 现场试（查不到是 `OSError`）。

WinUI 3 的样式/画刷都在 XAML 资源字典里，pywinrt 侧只有"按 key 查"这一条路。本文件记录查询的正确姿势，以及三个会静默失败的坑。

## 目录

- [1. 资源字典与合并](#1-资源字典与合并)
- [2. lookup：唯一可靠的查询方式](#2-lookup唯一可靠的查询方式)
- [3. 主题刷新](#3-主题刷新)
- [4. XamlReader 兜底](#4-xamlreader-兜底)
- [5. 图片与 URI](#5-图片与-uri)
- [6. 画刷与颜色](#6-画刷与颜色)
- [7. 样式复用](#7-样式复用)
- [8. 窗口材质](#8-窗口材质)

## 1. 资源字典与合并

`[实测]`

```python
from winrt.microsoft.ui.xaml import Application
from winrt.microsoft.ui.xaml.controls import XamlControlsResources

Application.current.resources.merged_dictionaries.append(XamlControlsResources())
```

- 必须在创建任何控件**之前**完成，否则控件模板缺失（表现为空白或纯文本，不抛异常）`[文档]`。
- `[实测]` 迭代 `merged_dictionaries` 时拿到的每个元素 `type(d).__name__` 都是 `"ResourceDictionary"`——投影看不到派生类型。所以别用 `isinstance` 判重；当前实现每进程只合并一次。
- `Application.current` 在 `on_launched` 里可用。

## 2. lookup：唯一可靠的查询方式

`[实测]` 直接命中，不需要 theme dictionary，也不需要 XamlReader：

```python
from winrt.system import box_string
from winrt.microsoft.ui.xaml import Style
from winrt.microsoft.ui.xaml.media import Brush

resources = Application.current.resources
style = resources.lookup(box_string("AccentButtonStyle")).as_(Style)
brush = resources.lookup(box_string("CardBackgroundFillColorDefaultBrush")).as_(Brush)
```

三条硬要求：

1. **key 必须装箱**：`lookup("Key")` → `TypeError: expected a WinRT object, not 'str'`。
2. **结果必须 `as_()`**：返回的是 `winrt.system.Object` 包装，不转就取不到派生类型成员。
3. 查不到抛 `OSError`（不是 `KeyError`）。

`[实测]` 验证过的 key 示例：`AccentButtonStyle`、`TitleTextBlockStyle`、`CardBackgroundFillColorDefaultBrush`。

**不要用 `theme_dictionaries`**：`[实测]` `Application.current.resources.theme_dictionaries[box_string("Light")]` 对四把 key（Default/Light/Dark/HighContrast）全部抛 `OSError`。所以查资源一律走 `Application.resources.lookup()`。

## 3. 主题刷新

`[文档]` + `[实测]` 从代码里赋值的画刷不会自动跟随系统深浅色切换，所以要自己重查。

```python
token = element.add_actual_theme_changed(lambda sender, args: refresh(sender.actual_theme))
```

- `[实测]` 事件存在且会触发：把内容根 `requested_theme` 设成 `ElementTheme.DARK` 后，600ms 内收到回调；`sender` 是 `FrameworkElement`，`args` 是 **`None`**（这个事件的参数就是 null），`sender.actual_theme` 变成 `2`（DARK）。
- 未验证：`remove_actual_theme_changed(token)` 没单独测，但 API 存在，`dispose` 时会调用。
- 自己维护刷新表时记 `(目标对象, 属性名, 资源 key)`：主题变化时重新 `lookup` 再赋值；对象销毁时把这条登记移除。

## 4. XamlReader 兜底

`[文档]` 可以用 `XamlReader.load(xaml_string)` 在运行时造控件/资源字典。本项目只在需要"整段 XAML"时考虑它（`[未验证]` 本仓库尚无使用场景）。

坑在于：`XamlReader.load` 解析成功 **不代表资源能用**。`[实测]` 解析 `Source="ms-appx:///..."` 也会成功，错误要等异步加载才出现（见下一节）。

## 5. 图片与 URI

`[实测]` 未打包应用上 `ms-appx:///` **不可用**：

```
file:///         -> ImageOpened
ms-appx:///      -> ImageFailed: E_NETWORK_ERROR
```

细节：

- `Uri("ms-appx:///assets/bg.png")` 构造不报错，`BitmapImage.uri_source = ...` 赋值也不报错，`XamlReader` 解析同样成功——**错误只发生在异步加载阶段**。所以不能用"没抛异常"判断可用。
- 判断可用性要看 `BitmapImage.image_opened` / `image_failed` 事件。
- 可用来源：绝对文件路径（`Path(p).resolve().as_uri()`，即 `file:///...`）或 `http(s)` 地址。
- 相对路径先转绝对路径，**不要**拼成 `ms-appx:///`。

```python
from winrt.windows.foundation import Uri
from winrt.microsoft.ui.xaml.media.imaging import BitmapImage

img = BitmapImage()
img.uri_source = Uri(Path("assets/bg.png").resolve().as_uri())
```

## 6. 画刷与颜色

- `SolidColorBrush(Color)`：`Color` 在 `winrt.windows.ui`，但那个**命名空间包默认是空的**——要 `pip install winrt-windows-ui` 才有 `Color` / `Colors` 导出。`find_spec` 返回真、`dir()` 为空，就是空命名空间包，别被骗 `[实测]`。
- 没装 `winrt-windows-ui` 时优先用资源画刷（`lookup("...Brush").as_(Brush)`），或从 `#RRGGBB` / `#AARRGGBB` 自己构造（上层转换的事，pywinrt 原生层不认字符串）。
- 主题画刷优先用资源（`CardBackgroundFillColorDefaultBrush`、`AccentTextFillColorPrimaryBrush` 等），这样深浅色切换有素材可用。
- 原生属性只收 `Brush` 对象；`"#FFFFFF"` 这类字符串是上层转换层的糖，pywinrt 本身不支持。

## 7. 样式复用

`[文档]` 优先用原生 `Style` 资源，不需要自建样式系统：

- 属性级复用：`resources.lookup(box_string("AccentButtonStyle")).as_(Style)`，赋给 `Button.style`。
- 值级复用：Python 层 `functools.partial(Button, style=..., padding=...)`。
- 不要发明 `EdgeInsets` / `flex` 这类抽象；直接用 XAML 的 `Thickness` 和布局面板。

## 8. 窗口材质

`[实测]` 见 `runtime-lifecycle.md` §9。这里只强调与资源相关的部分：

- `MicaBackdrop` / `DesktopAcrylicBackdrop` 在 `winrt.microsoft.ui.xaml.media`，**必须在 bootstrap 之后**实例化。
- 赋值给 `win.system_backdrop`。
- 读回得到基类 `SystemBackdrop`，别用它判断类型。
- `[未验证]` Windows 10 无 Mica 时的视觉效果；代码路径是"失败只警告"。
