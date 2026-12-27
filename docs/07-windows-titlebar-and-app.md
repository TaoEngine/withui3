# 07 · 窗口、标题栏与应用

## 本章目标

读完本章，你可以用自己的 Python 脚本控制 WinUI 3 窗口：

- 用 `App(page, ...)` 启动应用，理解“构造时只保存配置、`run()` 里才真正建窗”；
- 选择自动滚动容器，或关闭它、让固定外壳自己管理滚动；
- 设置窗口标题、初始尺寸、最小尺寸与 Mica / Acrylic 背景；
- 用 `TitleBar` 与 `App(..., extends_content_into_title_bar=True)` 做出集成到系统标题栏的搜索框和汉堡按钮；
- 理解标题栏按钮配色、Mica 透出条件，以及 Gallery 如何把 `NavigationView`、最小窗口和响应式搜索组合起来。

> 先读：[入门](01-getting-started.md)、[声明式语法](02-declarative-syntax.md) 与 [布局与响应式](03-layout-and-repeaters.md)。本章示例需要 Windows 和已同步的项目虚拟环境；命令都在项目根目录执行。

## 1. App 的生命周期：构造只记配置

`App` 在构造时**不创建任何 XAML 对象**，只保存 `page` 回调与选项。真正建窗发生在
`app.run()` 里、Windows App SDK 引导（Bootstrap）之后。记住这几条：

- 控件必须在 `page()` 回调里创建：App 在 `Application.start` 之后才调用它。模块导入阶段只能 `import`，不能实例化控件。
- `page()` 返回 `None`；它创建的元素自动进入元素树，最终成为窗口内容。
- 页面至少要有一个顶层元素；有多个顶层元素时，App 会自动用纵向 `StackPanel` 把它们包起来。
- 窗口配置（`window_title`、`window_size`、`window_min_size`、`window_backdrop`）在 `app.run()` 之前赋值；之后再改不会影响已创建的窗口。
- 页面构建失败、页面没有创建任何元素，或开启集成标题栏却没有 `TitleBar` 时，会打印 traceback，进程以退出码 1 结束。

`app.run()` 的执行顺序（源码见 [`_app.py`](../src/withui3/_app.py)）：

1. 检查平台（非 Windows 抛 `RuntimeError: withui3 只支持 Windows`），设置进程 DPI 感知。
2. 用 `initialize(ON_NO_MATCH_SHOW_UI)` 引导 Windows App Runtime；缺少运行时会弹系统提示。
3. 调用 `Application.start(...)` 启动 WinUI（阻塞直到窗口关闭）。启动回调里先合并 `XamlControlsResources`，然后：
   - 创建 `Window`，写入 `window_title`，应用 `window_backdrop`；
   - 如果开启了 `extends_content_into_title_bar`，先设置 `Window.ExtendsContentIntoTitleBar`；
   - 调用你的 `page()` 构建元素树；
   - `scrollable=True` 时把页面根元素包进 `ScrollViewer` 并应用 `content_padding`；`scrollable=False` 时根元素直接成为窗口内容；
   - 集成标题栏时，在页面元素中找到 `TitleBar`，调用原生 `Window.SetTitleBar`；
   - `activate()` 显示窗口；随后依次应用标题栏配色、最小窗口尺寸、初始窗口尺寸（尺寸必须在 `activate()` 之后设置，否则会被 WinUI 重置成默认大小）；
   - 如果设置了 `WITHUI3_SMOKE_EXIT_MS`，启动冒烟定时器（见 [09 测试与 Minimal](09-testing-and-minimal.md)）。
4. 窗口关闭后退出应用，`run()` 结束时调用 Bootstrap 的 `shutdown()`。

### App 配置一览

| 配置 | 写法 | 默认值 | 说明 |
|---|---|---|---|
| 页面回调 `page` | `App(page)` | `None` | 必须创建至少一个顶层元素；之后也可以再赋给 `app.page` |
| 自动滚动 `scrollable` | `App(page, scrollable=...)` | `True` | `True`：自动包一层 `ScrollViewer`；`False`：根元素直接铺满窗口，由页面自己滚动 |
| 自动滚动内边距 `content_padding` | `App(page, content_padding=...)` | `16` | 只作用于自动添加的 `ScrollViewer`；数字或 1/2/4 元组（2 元组是“水平, 垂直”）；不能直接传字符串 |
| 集成标题栏 `extends_content_into_title_bar` | `App(page, extends_content_into_title_bar=True)` | `False` | 页面里必须有一个 `TitleBar`，否则启动报 `RuntimeError` |
| `app.window_title` | 属性 | `"WithUI3"` | 窗口标题（任务栏与系统显示的标题） |
| `app.window_size` | 属性 | `(800, 600)` | 初始窗口尺寸，单位 DIP；在 `activate()` 之后按 DPI 换算设置 |
| `app.window_min_size` | 属性 | `None` | 最小窗口尺寸，单位 DIP；`None` 表示不限制（见下一节） |
| `app.window_backdrop` | 属性 | `None` | `Backdrop.Mica`、`Backdrop.Acrylic` 或 `Backdrop.Default` |

`page` 是第一个参数（位置或关键字传入均可）；`scrollable`、`content_padding`、`extends_content_into_title_bar` 是关键字参数；其余是构造后设置的属性。

### 自动滚动还是自己滚动

```python
from withui3 import App, StackPanel, TextBlock
from withui3.enums import Backdrop, Orientation


def page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        for index in range(30):
            TextBlock(f"第 {index + 1} 行：内容超过窗口高度时，外层 ScrollViewer 会自动出现滚动条。")


app = App(page)                              # 默认：自动 ScrollViewer + 16 DIP 内边距
# app = App(page, content_padding=(20, 12))  # 水平 20、垂直 12
# app = App(page, content_padding=0)         # 不要自动内边距
# app = App(shell_page, scrollable=False)    # 固定外壳：根元素直接铺满窗口
app.window_title = "自动滚动示例"
app.window_size = (600, 360)
app.window_backdrop = Backdrop.Mica
app.run()
```

- `scrollable=True`（默认）时，`App` 创建的外层 `ScrollViewer` 纵向滚动条为自动、横向滚动条禁用，并加上 `content_padding`（默认 16 DIP）。`content_padding` 接受数字或 1/2/4 个数值的元组/列表：数字表示四边一致，二元组是“水平, 垂直”，四元组是“左, 上, 右, 下”。
- `scrollable=False` 时，根元素直接作为 `Window.Content`，`content_padding` 不再生效。长内容需要页面自己提供 `ScrollViewer`，或者像 Gallery 那样把滚动交给 `NavigationView` 内容区的 `ScrollViewer`。
- 顶层有多个元素时，自动包裹它们的纵向 `StackPanel` 和上面说的自动 `ScrollViewer` 是两层不同的包装：前者只负责排列，后者负责滚动。
- 固定外壳（例如自带侧栏和滚动区的 `NavigationView` 布局）请用 `scrollable=False`，否则外层滚动容器可能让应用看起来“滚错了地方”，也拿不到铺满窗口的布局。

把上面的代码保存为项目根目录的 `my_window.py` 后运行：

```powershell
uv run python my_window.py
```

想看它在无人值守时启动并自动关闭，可以设置冒烟环境变量（毫秒）：

```powershell
$env:WITHUI3_SMOKE_EXIT_MS = "1500"
uv run python my_window.py
Remove-Item Env:\WITHUI3_SMOKE_EXIT_MS -ErrorAction SilentlyContinue
```

本章相关的真窗口测试是 `tests\smoke_library_window.py`（需要自己设置
`WITHUI3_SMOKE_EXIT_MS`），完整说明见 [09 测试与 Minimal](09-testing-and-minimal.md)。

## 2. 窗口尺寸、最小尺寸与背景

### 2.1 `window_size`：初始大小

`window_size = (宽, 高)` 使用 DIP（与控件尺寸同一逻辑单位）。可用的写法如下（片段，赋值在 `app.run()` 之前）：

```python
app.window_size = (1460, 840)   # Gallery 的初始窗口尺寸
```

它在 `activate()` 之后再通过系统 `SetWindowPos` 设置：先按窗口 DPI 把 DIP 换算成物理像素（`DIP × DPI / 96`），所以高 DPI 屏幕上实际像素更大。窗口生成后 WinUI 首次激活会把尺寸恢复成默认值，这也是为什么库不提前设置。传入无法解析的尺寸会被静默忽略。

### 2.2 `window_min_size`：最小大小

`window_min_size` 默认是 `None`（不限制）。要禁止窗口被拖得过小，赋一个 DIP 二元组（片段）：

```python
app.window_min_size = (640, 500)   # Gallery 的最小窗口
```

它的生效方式：

- 在 `activate()` 之后，取当前窗口的 `OverlappedPresenter`（先向下转换为具体类型），按 DPI 把 DIP 换算成物理像素，写入 `PreferredMinimumWidth` 与 `PreferredMinimumHeight`。
- 只在 `Overlapped` 窗口和系统支持该属性时有效；其它情况库会保守忽略，不抛异常。
- 宽或高不是正数、或者无法解析成整数的值会被忽略。
- 实际能拖到的最小外框还受系统标题栏与窗口边框影响，可能与设定的 DIP 略有出入；它不能保证像素级精确，但窗口无法再明显小于设定值。想禁用限制请重新设为 `None`，并且要在 `app.run()` 之前设置。

Gallery 在 [`theme.py`](../examples/Gallery/gallery/theme.py) 中定义了
`WINDOW_SIZE = (1460, 840)` 与 `MIN_WINDOW_SIZE = (640, 500)`，在 `run()` 里分别写入
`window_size` 和 `window_min_size`。

### 2.3 `window_backdrop`：窗口背景材质

常见的 `window_backdrop` 写法（片段，赋值在 `app.run()` 之前）：

```python
from withui3.enums import Backdrop

app.window_backdrop = Backdrop.Mica       # 对应原生 MicaBackdrop
# app.window_backdrop = Backdrop.Acrylic  # 对应原生 DesktopAcrylicBackdrop
# app.window_backdrop = Backdrop.Default  # 不设置材质
```

- 在 `app.run()` 之前赋值；它设置的是 `Window.SystemBackdrop`。
- 不支持材质或旧系统（例如 Windows 10 上通常没有 Mica）时，设置会被静默忽略，控件照常工作。
- `Backdrop.Default` 与 `None` 等价，都不设置窗口背景材质。

## 3. Mica 与主题资源画刷

Mica 是 Windows 11 的窗口材质，显示在**窗口内容的下方**。页面根元素不透明时，Mica
会被遮住。要让材质透出来：

1. 设置 `app.window_backdrop = Backdrop.Mica`；
2. 让根容器透明，或使用 WinUI 主题资源画刷作为背景。

Gallery 的外壳就是这样做的：根 `Grid` 使用 `background="transparent"`（`theme.py` 的
`CANVAS`），文字、卡片和边框使用 `@TextFillColorPrimaryBrush`、
`@CardBackgroundFillColorDefaultBrush` 等主题画刷。一个反例是给根容器写
`background="#FFFFFF"` 或深色不透明底，那样 Mica 完全不会出现。

主题资源画刷（以 `@` 开头）在控件构造时解析，会跟随 WinUI 主题资源变为浅色/深色，
详见 [颜色、主题与样式](05-colors-theme-and-styles.md)。注意两个边界：

- 运行中切换系统主题时，`@` 主题画刷和标题栏配色**不保证**已创建的控件立即更新；重新打开窗口最稳妥。
- 普通浅色十六进制背景（不含 `@`）会把该元素的主题切到 Light（避免深色主题下白字落在浅色块上看不清）；`@` 资源画刷不会触发这个切换。

## 4. 集成标题栏：TitleBar

### 4.1 开启方式与运行时行为

在已有 `App(page)` 的基础上开启集成标题栏（片段，赋值在 `app.run()` 之前）：

```python
app = App(page, scrollable=False, extends_content_into_title_bar=True)
app.window_backdrop = Backdrop.Mica
```

开启后库会做三件事：

1. 建窗时设置 `Window.ExtendsContentIntoTitleBar = True`；
2. 页面构建完成后，在页面元素里查找第一个 `TitleBar`，调用 `Window.SetTitleBar(titleBar.native)`；
3. 在 `activate()` 之后应用标题栏按钮配色与最小/初始窗口尺寸。

页面里**必须**包含一个 `withui3.TitleBar`。找不到时，traceback 中会出现：

```
RuntimeError: 开启了 extends_content_into_title_bar，但页面里没有 TitleBar
```

### 4.2 TitleBar 的参数与内容

`TitleBar` 没有位置参数：不要写 `TitleBar("我的应用")`，标题请用关键字。常用参数：

| 参数 | 说明 |
|---|---|
| `title="..."` | 标题栏上显示的文字（与 `app.window_title` 是两回事；Gallery 两者都设为 `"WinUI 3 控件库"`） |
| `is_pane_toggle_button_visible=True/False` | 是否显示左侧汉堡按钮（导航窗格开关） |
| `is_back_button_visible=True/False` | 是否显示返回按钮（这里是布尔值，不是 `NavigationView` 的枚举） |
| `on_pane_toggle_requested=handler` | 汉堡按钮被点击时回调（原生 `PaneToggleRequested` 事件），可以在这里切换 `NavigationView.is_pane_open` |

`TitleBar` 的 `content` 通过 `with` 块填充。最常见的用法是把 `AutoSuggestBox` 放进标题栏：

```python
from withui3 import App, AutoSuggestBox, Grid, StackPanel, TextBlock, TitleBar
from withui3.enums import HorizontalAlignment, Orientation


def page() -> None:
    with Grid(rows=("Auto", "*"), background="transparent"):
        with TitleBar(
            title="我的应用",
            is_pane_toggle_button_visible=False,
            is_back_button_visible=False,
        ):
            AutoSuggestBox(
                placeholder_text="搜索...",
                width=320,
                horizontal_alignment=HorizontalAlignment.Center,
            )

        with StackPanel(
            orientation=Orientation.Vertical,
            spacing=12,
            grid_row=1,
            margin=24,
        ):
            TextBlock("正文内容", font_size=24)


app = App(page, scrollable=False, extends_content_into_title_bar=True)
app.window_title = "我的应用"
app.run()
```

关键点：

- 根 `Grid` 用 `rows=("Auto", "*")`：`TitleBar` 在第 0 行自动占位，正文用 `grid_row=1` 放到第 1 行。
- `with TitleBar(...):` 里的子元素进入标题栏的 `content`；注意只有写在 `with` 块里的元素才会挂到标题栏里。
- `TitleBar` 的其它原生属性与事件照常透传。例如 Gallery 给 `TitleBar` 绑定 `on_size_changed`（原生 `SizeChanged`）让搜索框随宽度收缩。
- 只有标题栏里的 `TitleBar` 内容会随系统标题栏布局；`app.window_title` 仍然负责窗口标题本身。两个都设置，任务栏和标题栏文字才一致。

### 4.3 系统标题栏按钮配色

开启集成标题栏时，库在 `Window.SetTitleBar` 与 `activate()` **之后**调用
`_apply_caption_theme`，做两件事：

- 把系统标题栏高度选项设为 `TitleBarHeightOption.TALL`（高标题栏，与微软 Gallery 一致）；
- 按当前深浅主题（`Application.current.requested_theme == ApplicationTheme.DARK`）写入系统最小化/最大化/关闭按钮的前景、悬停前景与悬停背景：

  | 当前主题 | 按钮前景 / 悬停前景 | 悬停背景 |
  |---|---|---|
  | 深色 | 白色 | `RGBA(24, 255, 255, 255)`（约 9% 不透明度的白） |
  | 浅色 | 黑色 | `RGBA(24, 0, 0, 0)`（约 9% 不透明度的黑） |

  悬停背景的 alpha 都是 24；它不是系统默认的强调色悬停底，三个按钮本身仍由系统绘制。

**为什么要在后面调用**：系统在设置标题栏和激活窗口时会重置按钮颜色；过早设置会退回默认
强调色。所以库在 `activate()` 之后再写一次。

**为什么需要额外的辅助模块**：pywinrt 目前不能自动把 Python 的 `Color` 装箱成
`Windows.Foundation.IReference<Color>`，而这个可空类型正是标题栏颜色属性的要求。
[`_titlebar.py`](../src/withui3/_titlebar.py) 用 `ctypes` 实现了一个最小的
`IReference<Color>` COM 对象，并直接调用 `IAppWindowTitleBar` 的稳定 vtable 槽位写入颜色
（前景槽位 11、悬停背景槽位 13、悬停前景槽位 15）。COM 细节和取舍见
[agents/ARCHITECTURE.md](../agents/ARCHITECTURE.md) 与源码注释。

边界：

- 配色只在**启动时**按当前主题写入一次；运行期间切换系统深浅主题不保证按钮立即变色。
- 如果系统不支持自定义标题栏按钮，相关异常会被忽略，保留系统默认外观；窗口其它功能不受影响。
- 测试 `tests\smoke_library_window.py` 会在首帧后回读按钮前景色、悬停背景色与最小尺寸，期望看到 `LIB3: caption-colors-ok`、`LIB3: min-size-ok`。
- 不要绕过库直接去改标题栏颜色属性；可空 `Color` 的装箱问题在库内部处理好了。

## 5. 完整示例：Mica + TitleBar + 最小窗口 + 自适应搜索与导航

下面这个脚本把本章的能力组合起来：Mica 背景、集成标题栏、标题栏里的居中的搜索框
（随标题栏宽度在 160–620 DIP 之间收缩）、汉堡按钮切换 `NavigationView`，以及
`NavigationView` 在窗口变窄时收起为图标栏。把代码保存为项目根目录的
`titlebar_demo.py`，然后运行 `uv run python titlebar_demo.py`：

```python
from withui3 import (
    App,
    AutoSuggestBox,
    FontIcon,
    Grid,
    NavigationView,
    NavigationViewItem,
    NavigationViewItemHeader,
    StackPanel,
    TextBlock,
    TitleBar,
)
from withui3.enums import (
    Backdrop,
    HorizontalAlignment,
    NavigationViewBackButtonVisible,
    NavigationViewPaneDisplayMode,
    Orientation,
    VerticalAlignment,
)

WINDOW_SIZE = (1200, 760)


def page() -> None:
    search_box: AutoSuggestBox | None = None
    nav: NavigationView | None = None

    def fit_search(width: float) -> None:
        if search_box is not None:
            # 为左侧标题/汉堡按钮与右侧系统按钮留出空间：160–620 DIP。
            search_box.width = max(160.0, min(620.0, width - 420.0))

    def titlebar_size_changed(sender, args) -> None:
        try:
            fit_search(float(args.new_size.width))
        except (AttributeError, TypeError, ValueError):
            fit_search(float(sender.actual_width))

    def toggle_pane(_sender, _args) -> None:
        if nav is not None:
            nav.is_pane_open = not nav.is_pane_open

    with Grid(rows=("Auto", "*"), background="transparent"):
        with TitleBar(
            title="我的 WinUI 应用",
            is_pane_toggle_button_visible=True,
            is_back_button_visible=False,
            on_pane_toggle_requested=toggle_pane,
            on_size_changed=titlebar_size_changed,
            grid_row=0,
        ):
            search_box = AutoSuggestBox(
                placeholder_text="搜索...",
                width=620,
                max_width=620,
                horizontal_alignment=HorizontalAlignment.Center,
                vertical_alignment=VerticalAlignment.Center,
            )
            fit_search(float(WINDOW_SIZE[0]))

        with NavigationView(
            grid_row=1,
            is_settings_visible=False,
            is_pane_toggle_button_visible=False,
            is_back_button_visible=NavigationViewBackButtonVisible.Collapsed,
            always_show_header=False,
            pane_display_mode=NavigationViewPaneDisplayMode.Auto,
            compact_mode_threshold_width=600,
            open_pane_length=240,
        ) as nav:
            NavigationViewItemHeader("导航")
            with NavigationViewItem("首页", tag="home"):
                FontIcon(glyph="\ue80f")
            with NavigationViewItem("设置", tag="settings"):
                FontIcon(glyph="\ue713")

            with StackPanel(
                orientation=Orientation.Vertical,
                spacing=12,
                margin=24,
            ):
                TextBlock("把窗口拖窄一些", font_size=24)
                TextBlock(
                    "搜索框会随标题栏宽度收缩；导航会在窗口变窄时先收成图标栏。"
                    "标题栏左侧的汉堡按钮可以折叠或展开导航。",
                    foreground="@TextFillColorSecondaryBrush",
                    text_wrapping=True,
                )


if __name__ == "__main__":
    app = App(page, scrollable=False, extends_content_into_title_bar=True)
    app.window_title = "我的 WinUI 应用"
    app.window_size = WINDOW_SIZE
    app.window_min_size = (640, 500)
    app.window_backdrop = Backdrop.Mica
    app.run()
```

逐段解释：

- **根 `Grid`**：`rows=("Auto", "*")` 让标题栏占顶部自适应的一行，`NavigationView` 占剩下整行；`background="transparent"` 让 Mica 从窗口背景透出。
- **`TitleBar`**：`on_pane_toggle_requested` 里翻转 `NavigationView.is_pane_open`；`on_size_changed` 里用 `args.new_size.width` 调用 `fit_search`，取不到时退回 `sender.actual_width`。搜索框先以 620 宽创建，再按初始窗口宽度调用一次 `fit_search`（1200 − 420 = 780，被上限 620 限制）。
- **`fit_search`**：`max(160.0, min(620.0, width - 420.0))`。这是 **Gallery 外壳的示例写法**，用于给标题、汉堡按钮与系统按钮留出空间；库本身不会自动收缩标题栏内容。
- **`NavigationView`**：`pane_display_mode=Auto` 时宽窗口展开侧栏，变窄时先收为图标栏，再窄则进入最小形态；`compact_mode_threshold_width=600` 是 Gallery 略低于默认阈值（641）的选择——最小窗口为 640 DIP 时仍保留一列可点击的图标栏，而不是把导航完全藏起。这是页面显式设置的属性，不是库的自动行为。
- **汉堡按钮**：`NavigationView` 自己的窗格开关隐藏（`is_pane_toggle_button_visible=False`），由 `TitleBar` 的汉堡按钮切换 `is_pane_open`。
- **窗口配置**：`scrollable=False` 表示根元素直接铺满窗口，导航内容区不再需要自动外层滚动；`extends_content_into_title_bar=True` 让库找到 `TitleBar` 并交给系统；`window_min_size=(640, 500)` 与 `window_size=(1200, 760)` 都是 DIP。

想看自动关闭的冒烟运行，可以设置 `WITHUI3_SMOKE_EXIT_MS` 后再执行同一个脚本。

## 6. Gallery 外壳的推荐读法

Gallery 是本章内容最完整的真实用法。建议按下面的顺序读：

1. [Gallery README](../examples/Gallery/README.md)：先看外壳结构与验收方式。
2. [`gallery/app.py`](../examples/Gallery/gallery/app.py)：
   - `build_topbar()`：原生 `TitleBar`（标题 `WinUI 3 控件库`、搜索框、汉堡按钮）、`fit_search` 与 `on_size_changed`；
   - `build_navigation()`：`NavigationView` 的 `Auto` 显示模式、`compact_mode_threshold_width=600`、内容区 `ScrollViewer` 与 `StackPanel`；
   - `build_gallery()`：根 `Grid(rows=("Auto", "*"), background=CANVAS)` 与两行的摆放；
   - `run()`：`App(..., scrollable=False, extends_content_into_title_bar=True)`、`Backdrop.Mica`、初始尺寸与最小尺寸。
3. [`theme.py`](../examples/Gallery/gallery/theme.py)：`WINDOW_SIZE`、`MIN_WINDOW_SIZE`、`CANVAS` 与 `@` 主题资源画刷。
4. [`tests/smoke_library_window.py`](../tests/smoke_library_window.py)：用真窗口回读标题栏按钮颜色与最小尺寸的最小实现（`LIB3:` 标记）。

Gallery 当前的外壳参数：初始窗口 1460×840 DIP，最小窗口 640×500 DIP，窗口标题与标题栏标题都是
“WinUI 3 控件库”，根容器透明以透出 Mica，内容区由 `NavigationView` 内部的 `ScrollViewer`
自行滚动。

## 7. 常见坑

- **开启集成标题栏却没写 `TitleBar`**：启动报 `RuntimeError` 并以退出码 1 结束；记得在页面里放一个 `with TitleBar(...):`。
- **给 `TitleBar` 传位置参数**：`TitleBar` 没有位置参数，标题要写 `title="..."`。
- **搜索框没进标题栏**：只有写在 `with TitleBar(...):` 块里的元素才会成为它的 `content`；写到外面会挂到其它父元素上。
- **Mica 看不见**：先确认 `app.window_backdrop = Backdrop.Mica` 是在 `run()` 之前设置的，再检查根元素是不是不透明背景。
- **最小尺寸没生效**：`window_min_size` 要在 `app.run()` 之前设置；只支持 `Overlapped` 窗口；实际最小外框可能因系统边框与设定值略有出入。
- **标题栏颜色运行中不变**：配色按启动时的主题写入，不支持实时跟随主题切换；重新打开窗口即可。
- **`scrollable=True` 与固定外壳冲突**：`NavigationView` 这类自己带滚动区的布局请用 `scrollable=False`；否则 `content_padding` 与滚动条会作用在错误的一层。
- **把 `is_back_button_visible` 写成枚举**：`TitleBar` 的这个属性是布尔值；`NavigationView` 的 `is_back_button_visible` 才是 `NavigationViewBackButtonVisible` 枚举。
- **把 Gallery 的自适应公式当成库功能**：搜索框的 `fit_search` 和导航的 600 阈值都写在 Gallery 外壳里；库只提供 `TitleBar`、`NavigationView` 和原生属性/事件。

## 下一步

- [08 图片与资源](08-images-and-assets.md)：本地图片、`FlipView` 与资产目录。
- [09 测试与 Minimal](09-testing-and-minimal.md)：`smoke_library_window.py` 与完整测试流程。
- [03 布局与响应式](03-layout-and-repeaters.md)、[05 颜色、主题与样式](05-colors-theme-and-styles.md)
- [Gallery README](../examples/Gallery/README.md) 与 [`gallery/app.py`](../examples/Gallery/gallery/app.py)
- [agents/ARCHITECTURE.md](../agents/ARCHITECTURE.md)（内部实现：生命周期、标题栏 COM 写入）
- 回 [文档首页](README.md)
