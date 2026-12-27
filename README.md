# WithUI3

**用 Python 写原生 WinUI 3 界面。**

WithUI3 是 WinUI 3 的 Python 声明式封装（基于 pywinrt）。它把原生控件包装成 Python
对象，让你用 `with` 搭出控件树、用关键字参数设置属性。应用运行的是真正的 WinUI 3
控件：不生成 XAML，也没有额外的一层渲染引擎。

```python
from withui3 import App, Button, StackPanel, TextBlock
from withui3.enums import Backdrop, Orientation


def page() -> None:
    clicks = 0
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("你点击了 0 次")

        def button_click(_sender, _args) -> None:
            nonlocal clicks
            clicks += 1
            output.text = f"你点击了 {clicks} 次"

        Button("点我", on_click=button_click)


app = App(page)
app.window_title = "我的第一个 WithUI3 应用"
app.window_backdrop = Backdrop.Mica
app.run()
```

## 为什么用它

- **原生界面**：按钮、文本、网格、标题栏等都是 WinUI 3 原生控件，可以使用 Mica、
  主题资源、原生导航和无障碍能力。
- **声明式写法**：`with StackPanel(...):` 里创建的控件会自动挂到容器上，缩进就是
  界面层级，不需要手动实例化父控件再逐个 `append`。
- **属性就是原生属性**：统一使用 pywinrt 的 snake_case 名称，例如
  `orientation=Orientation.Vertical`、`foreground="@TextFillColorPrimaryBrush"`。
- **事件就是 Python 函数**：`on_click`、`on_text_changed` 等直接接普通函数；在回调里
  修改 Python 变量或控件属性，界面就会更新。
- **少写样板**：`App` 负责引导 WinUI、创建窗口和维护生命周期；常用颜色、尺寸、
  枚举、布局和控件都已封装好。需要原生对象时，通过 `.native` 取回。

## 能做什么

- **控件**：按钮、输入框、下拉框、滑块、列表、网格视图、轮播视图、导航栏、搜索框、
  进度条、信息条、弹出菜单、标题栏等 40 余个控件与容器。
- **布局**：`StackPanel`、`Grid`（行列、比例、自适应、跨行跨列）、`Border`、
  `ScrollViewer`，以及带多种布局的 `ItemsRepeater`。
- **颜色与主题**：十六进制颜色、颜色名和 `@ThemeBrushName` 主题画刷；内置
  `ButtonStyle.Accent` / `Subtle` 等样式，界面可随系统深浅主题切换。
- **窗口**：窗口标题、初始尺寸、最小尺寸、Mica / Acrylic 背景、原生集成
  `TitleBar` 和标题栏按钮配色。
- **图片与资源**：支持本地图片和 URL；中文路径经过处理，不会因为编码问题加载失败。

## 先跑起来

要求 Windows、Python ≥ 3.13 和 [uv](https://docs.astral.sh/uv/)。在项目根目录执行：

```powershell
uv sync
uv run "examples\Gallery\Gallery.py"
```

项目里有两个可以直接运行的示例：

| 示例 | 内容 |
|---|---|
| [Gallery](examples/Gallery/README.md) | 仿微软官方 WinUI Gallery 的中文控件库：25 个官方控件条目、77 张可交互示例卡片，使用原生 `TitleBar`、Mica、主题资源和自适应布局。 |
| [Minimal](examples/Minimal/README.md) | 17 个最小控件示例，每个文件只演示一个控件或一组核心用法；代码短、没有注释，适合快速对照语法。 |

单独运行一个 Minimal 示例：

```powershell
uv run "examples\Minimal\basic_input\button.py"
```

WithUI3 只支持 Windows；Mica 需要 Windows 11（在旧系统上背景材质会被自动跳过）。

## 文档

完整的手把手教程从 [docs/README.md](docs/README.md) 开始，建议先读：

1. [入门](docs/01-getting-started.md)：安装、第一个窗口、运行示例。
2. [声明式语法](docs/02-declarative-syntax.md)：`with`、参数、属性与事件。
3. [布局与列表](docs/03-layout-and-repeaters.md)：`StackPanel`、`Grid`、`ItemsRepeater` 和自适应布局。

之后按需要查阅：

- [控件](docs/04-controls.md) · [颜色、主题与样式](docs/05-colors-theme-and-styles.md) ·
  [事件与状态](docs/06-events-and-state.md)
- [窗口与标题栏](docs/07-windows-titlebar-and-app.md) ·
  [图片与资源](docs/08-images-and-assets.md)
- [测试与 Minimal](docs/09-testing-and-minimal.md) ·
  [扩展 withui3](docs/10-extending-withui3.md) ·
  [排错与限制](docs/11-troubleshooting.md)

`docs/` 既是教程，也是这个项目的写法参考。你可以直接编辑里面的示例和约定，把它改成
自己更顺手的风格。
