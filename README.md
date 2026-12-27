# WithUI3

用声明式方式在 Python 中编写 WinUI 3 界面。

WithUI3 是 [pywinrt](https://pywinrt.readthedocs.io/) 的一层薄封装：控件仍然是原生
WinUI 3 控件，属性名、枚举值和事件都直接沿用 WinRT 投影，只是把“建对象 → 设属性
→ 挂到父节点”这三个动作压缩成了 `with` 块和关键字参数。

```python
from withui3 import App, Button, StackPanel, TextBlock
from withui3.enums import Backdrop, Orientation


def page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        TextBlock("你好，WithUI3")
        Button("点我")


app = App(page)
app.window_title = "你好 WithUI3"
app.window_size = (480, 320)
app.window_backdrop = Backdrop.Mica
app.run()
```

## 环境

- Windows 10 1809+ / Windows 11
- Python 3.13+
- [uv](https://docs.astral.sh/uv/)
- WinUI 3 运行时由 `winrt-Microsoft.WindowsAppRuntime.Bootstrap` 自动引导；
  机器上需要安装 Windows App Runtime（`initialize(ON_NO_MATCH_SHOW_UI)` 会在缺失时提示）

```powershell
uv sync
uv run "examples\Controls\Basic Input\Button\Button.py"
```

## 写法

### 元素树用 `with` 搭

元素在构造时会自动挂到当前 `with` 块的父元素上，挂到哪里由父元素决定：

```python
with StackPanel(spacing=8):          # 子元素 → children
    Button("普通按钮")                # 字符串 → content
    with Button():                   # 控件 → content
        TextBlock("按钮里的文字")

with DropDownButton("菜单"):
    FontIcon(glyph="\ue715")         # 已有文字时，图标和文字自动并排
    with MenuFlyout(placement=Placement.Bottom):
        MenuFlyoutItem("选项 1")      # → MenuFlyout.items
        with MenuFlyoutItem("选项 2"):
            FontIcon(glyph="\ue715")  # 图标 → MenuFlyoutItem.icon
```

顶层元素会自动成为窗口内容；如果有多个顶层元素，`App` 会用纵向 `StackPanel`
把它们包起来，再放进一个可滚动的 `ScrollViewer`（默认 16 DIP 内边距）。

### 固定外壳与 `App` 选项

`App` 的 `scrollable`、`content_padding` 和 `extends_content_into_title_bar`
都是关键字参数：

```python
App(page)                                  # 默认：自动包一层 ScrollViewer，padding=16
App(page, content_padding=(20, 12))        # 水平 20、垂直 12
App(shell_page, scrollable=False)          # 固定外壳：根元素直接铺满窗口，由页面自己滚动
```

- `scrollable=True`（默认）保持旧行为：把页面包进 `ScrollViewer`，并加上
  `content_padding`（默认 16 DIP）
- `scrollable=False` 时不自动包滚动容器，适合 `NavigationView` 这类铺满窗口的
  固定外壳；内容区是否需要滚动由页面自己决定（Gallery 就是这样做的）
- `content_padding` 和 Thickness 一样接受数字或 1/2/4 元组，只作用于自动添加的
  `ScrollViewer`
- `extends_content_into_title_bar=True` 让页面里的原生 `TitleBar` 成为窗口
  标题栏，详见下文“标题栏与 Mica”
- `app.window_min_size = (640, 500)` 设置窗口最小尺寸（DIP），默认 `None` 不
  限制；在窗口 `activate()` 之后通过 `OverlappedPresenter.PreferredMinimumWidth` /
  `PreferredMinimumHeight` 按 DPI 换算写入，实际最小尺寸由系统与窗口边框决定

### 标题栏与 Mica

`App` 还可以传入 `extends_content_into_title_bar=True`，配合页面里的原生
`TitleBar` 使用集成标题栏。开启后，`App` 会自动在页面中查找 `TitleBar`
并调用原生 `Window.SetTitleBar`；页面里没有 `TitleBar` 时启动会报错：

```python
from withui3 import App, AutoSuggestBox, Grid, StackPanel, TextBlock, TitleBar
from withui3.enums import Backdrop, Orientation


def page() -> None:
    with Grid(rows=("Auto", "*"), background="transparent"):
        with TitleBar(
            title="我的应用",
            is_pane_toggle_button_visible=True,
            is_back_button_visible=False,
            on_pane_toggle_requested=lambda sender, _args: print("切换导航窗格"),
        ):
            AutoSuggestBox(placeholder_text="搜索...", width=320)

        with StackPanel(
            orientation=Orientation.Vertical,
            spacing=12,
            grid_row=1,
            margin=24,
        ):
            TextBlock(
                "正文内容",
                font_size=24,
                foreground="@TextFillColorPrimaryBrush",
            )


app = App(page, scrollable=False, extends_content_into_title_bar=True)
app.window_backdrop = Backdrop.Mica
app.run()
```

- `TitleBar` 没有位置参数，`title=` 等属性都写成关键字；`with` 块里的子元素
  （例如 `AutoSuggestBox`）进入它的 `content`，可用来把搜索框嵌入标题栏
- `App(..., scrollable=False, extends_content_into_title_bar=True)` 通常与固定
  外壳一起使用；`TitleBar` 放在页面根 `Grid` 的第 0 行（`rows=("Auto", "*")`）
- Mica 只有在根内容透明或使用主题资源画刷时才会透出；完全不透明的根背景
  （例如 `background="#FFFFFF"`）会遮住材质。Gallery 的 `CANVAS = "transparent"`，
  导航、正文与标题栏均使用主题资源画刷，并跟随系统深浅主题（系统为深色时
  呈现深色 Mica）
- `TitleBar` 的汉堡按钮通过 `is_pane_toggle_button_visible=True` 显示，
  `on_pane_toggle_requested` 可用来折叠/展开 `NavigationView`（Gallery 中切换
  `NavigationView.is_pane_open`）
- 开启集成标题栏时，`App` 会把系统标题栏设为高标题栏
  （`PreferredHeightOption = TALL`），并按当前深浅主题设置最小化/最大化/关闭按钮
  的配色：深色主题下按钮前景与悬停前景为白色，悬停背景为
  `RGBA(24, 255, 255, 255)`（24/255 不透明度的白色）；浅色主题下按钮前景与悬停
  前景为黑色，悬停背景为 `RGBA(24, 0, 0, 0)`（24/255 不透明度的黑色）。它不是
  系统默认的强调色（紫蓝）悬停底，三个按钮仍由系统原生绘制
- 这些颜色由 `_titlebar.set_button_colors` 真正写入可空的
  `IReference<Color>`，并在 `SetTitleBar` 与窗口 `activate()` 之后调用
  `_apply_caption_theme`，避免配色被系统重置。pywinrt 目前不能把 `Color` 自动装箱
  成 `IReference<Color>`，因此库内用 `ctypes` 实现了最小的 COM 引用对象
  （`src/withui3/_titlebar.py`，调用稳定的 vtable 槽位）；该写入已做真实读回验证
- 标题栏配色在启动时按当前主题设置，运行中切换系统主题不保证已有按钮立即换色
- Mica 是 Windows 11 的窗口材质；在不支持的系统上背景设置会被忽略

### 属性就是原生属性名

关键字参数直接映射到 pywinrt 的 snake_case 属性；没有别名、没有转换表：

```python
Button("强调色按钮", style=ButtonStyle.Accent)
Button("填满宽度", horizontal_alignment=HorizontalAlignment.Stretch)
Button("限制尺寸", max_width=240, max_height=240)
Slider(minimum=500, maximum=1000, step_frequency=10, value=800)
```

`content`、`header` 这类原生 `Object` 属性会自动装箱；`items=[...]` 里的字符串
也会自动装箱，列表项可以是字符串或 WithUI3 元素。

### 颜色与尺寸简写

```python
TextBlock("标题", foreground="white", padding=10)
Button("强调", background="#0078D4", foreground="white")
Rectangle(fill="#FF4500", stroke="black", stroke_thickness=1)
Border(
    background="#F3F3F3",
    border_brush="#CCCCCC",
    border_thickness=1,
    corner_radius=4,
    padding=(16, 12, 16, 8),        # 左、上、右、下
)
```

使用 `@` 前缀可以直接引用 WinUI 主题资源画刷：

```python
TextBlock("标题", foreground="@TextFillColorPrimaryBrush")
Border(
    background="@CardBackgroundFillColorDefaultBrush",
    border_brush="@CardStrokeColorDefaultBrush",
    border_thickness=1,
)
```

- `background` / `foreground` / `fill` / `stroke` / `border_brush` 接受
  `#RGB`、`#RRGGBB`、`#AARRGGBB` 或 `white` / `black` / `red` 等颜色名
- 以 `@` 开头的画刷值（例如 `@TextFillColorPrimaryBrush`）会通过
  `Application.current.resources.lookup` 解析为原生 `Brush`，跟随 WinUI 主题资源
  自动切换；常用键包括 `@TextFillColorPrimaryBrush`、
  `@TextFillColorSecondaryBrush`、`@TextFillColorTertiaryBrush`、
  `@CardBackgroundFillColorDefaultBrush`、`@LayerFillColorDefaultBrush`、
  `@AccentFillColorDefaultBrush`、`@CardStrokeColorDefaultBrush`、
  `@DividerStrokeColorDefaultBrush` 等
- `margin` / `padding` / `border_thickness` 支持 Thickness 简写：数字 → 四边一致；
  一元组同数字；二元组 `(水平, 垂直)`；四元组 `(左, 上, 右, 下)`（列表同样可用）
- `corner_radius` 传数字表示四角一致
- `text_wrapping=True` / `False` 直接控制换行
- 浅色 `background`（非 `@` 主题画刷）会自动把该元素设为 Light 主题，避免深色
  主题下默认白字落在浅色卡片上看不见；`@` 画刷不会触发这项强制切换

### 带边框的 StackPanel

`StackPanel` 原生没有边框属性；传入 `border_brush`、`border_thickness` 或
`corner_radius` 时，库会自动在外面套一层 `Border`，`orientation` / `spacing`
设到内层 `StackPanel`，其余属性（如 `padding`、`background`）留在外层。

```python
with StackPanel(
    spacing=6,
    border_brush="#DDDDDD",
    border_thickness=1,
    corner_radius=6,
    padding=(10, 8, 10, 8),
) as card:
    TextBlock("装饰型 StackPanel")
    TextBlock("children 始终指向真正存放子元素的集合")

len(card.children)   # 2
```

无论是否带边框，`children` 都指向真正存放子元素的集合（带边框时是内层
`StackPanel`），所以可以用 `card.children` 统一检查和操作子元素。

### 事件用 `on_*`

事件名去掉 `on_` 就是原生事件名（`on_click` → `add_click`）：

```python
def on_click(sender, args) -> None:
    sender.content = "点过了"

Button("点我", on_click=on_click)
```

回调里的 `sender` 是 WithUI3 包装对象，而不是裸 WinRT 对象。这样
`sender.content`、`sender.text` 拿到的是 Python 值（字符串已拆箱），
`sender.is_checked`、`sender.value` 等仍直接转发到原生属性；`sender.tag`
也会把字符串自动拆箱。`sender.selected_item` 在选中项是 WithUI3 元素
（例如 `NavigationViewItem`，或用 `with` 放进 `ComboBox` 的包装元素）时返回
对应的包装元素，选中项是字符串时照旧拆箱为 `str`，其他原生对象则原样返回。
回调异常会被捕获并打印 traceback，不会穿回原生层。

### 枚举

示例按 WinUI Gallery 的 PascalCase 写，库在 `withui3.enums` 里做了门面：

```python
Orientation.Vertical / Horizontal
HorizontalAlignment.Stretch
Placement.Bottom
ColorSpectrumShape.Box
SliderSnapsTo.StepValues
TickPlacement.Outside
SelectionMode.Single / Multiple / Extended
NavigationViewPaneDisplayMode.Auto / Left / Top / LeftCompact / LeftMinimal
NavigationViewBackButtonVisible.Auto / Visible / Collapsed
InfoBarSeverity.Informational / Success / Warning / Error
Backdrop.Mica / Acrylic / Default
```

### 按钮风格

```python
from withui3.styles import ButtonStyle

Button("默认")
Button("强调", style=ButtonStyle.Accent)
Button("低调", style=ButtonStyle.Subtle)
```

`ButtonStyle` 的值就是 WinUI 资源字典里的 key（`AccentButtonStyle` 等）。

### Grid 与附加属性

`Grid` 的 `rows` / `columns` 接受轨道尺寸简写：数字表示像素（DIP），`"*"` /
`"2*"` 表示比例，`"Auto"` 表示自适应内容；也可以传单个尺寸。子元素在声明时
直接写附加属性 `grid_row`、`grid_column`、`grid_row_span`、
`grid_column_span`（行列索引都从 0 开始）：

```python
with Grid(
    rows=("Auto", "*"),
    columns=(240, "*"),
    row_spacing=8,
    column_spacing=12,
    background="#F3F3F3",
):
    TextBlock(
        "WinUI 3 Gallery",
        font_size=20,
        margin=(16, 10, 16, 4),      # 左、上、右、下
        grid_row=0,
        grid_column=0,
        grid_column_span=2,
    )
    with StackPanel(
        spacing=4,
        margin=(16, 0, 0, 16),
        grid_row=1,
        grid_column=0,
    ):
        TextBlock("Home")
        TextBlock("All controls")
    with Border(
        background="#FFFFFF",
        border_brush="#E1E1E1",
        border_thickness=1,
        corner_radius=8,
        padding=(20, 16),
        margin=(0, 0, 16, 16),
        grid_row=1,
        grid_column=1,
    ):
        TextBlock("Content area", font_size=18)
```

`rows` / `columns` 只在构造时读取并转换成 `RowDefinitions` /
`ColumnDefinitions`。Gallery 的外壳也用 `rows=("Auto", "*")` 放顶部栏和
`NavigationView`，并通过 `App(..., scrollable=False)` 固定窗口。

### ItemsRepeater 与布局

```python
from withui3.layouts import FlowLayout, StackLayout, UniformGridLayout

ItemsRepeater(
    items=items,
    item_template=card_template,   # def card_template(item): with Border(...): ...
    layout=UniformGridLayout(
        min_item_width=108,
        min_item_height=108,
        min_row_spacing=12,
        min_column_spacing=12,
    ),
)
```

- `item_template` 是普通 Python 函数；函数里用 `with` 搭出来的顶层元素就是该数据项
- `withui3.layouts` 提供 `StackLayout`、`UniformGridLayout`、`FlowLayout`、
  `VariedImageSizeLayout`
- `StackLayout` / `UniformGridLayout` 用原生面板排列；`FlowLayout` /
  `VariedImageSizeLayout` 是 Python 侧近似实现（分别用 `VariableSizedWrapGrid`
  和两列 `StackPanel`），行为接近但**不是** WinUI Gallery 里的自定义虚拟化布局
- 修改 `items` / `layout` / `item_template` 后调用 `repeater.refresh()` 重建；
  直接给 `items` 赋值不会自动刷新
- 当前实现会一次性创建全部项目元素，没有做原生 ItemsRepeater 的虚拟化与回收；
  500 条的 Gallery 示例可以跑，但不是 O(1) 内存

## 控件

当前实现包含以下控件（都从 `withui3` 顶层导出）：

`TextBlock`、`StackPanel`、`Grid`、`Border`、`ScrollViewer`、`Button`、
`RepeatButton`、`HyperlinkButton`、`DropDownButton`、`SplitButton`、
`ToggleSplitButton`、`ToggleButton`、`CheckBox`、`RadioButton`、`RadioButtons`、
`ComboBox`、`Slider`、`ToggleSwitch`、`RatingControl`、`ColorPicker`、`TextBox`、
`AutoSuggestBox`、`Expander`、`FlipView`、`GridView`、`InfoBadge`、`ItemsRepeater`、
`Image`、`ListView`、`ListViewItem`、`Rectangle`、`Ellipse`、`MenuFlyout`、
`MenuFlyoutItem`、`MenuFlyoutSeparator`、`NavigationView`、`NavigationViewItem`、
`NavigationViewItemHeader`、`NavigationViewItemSeparator`、`InfoBar`、`ProgressBar`、
`ProgressRing`、`TitleBar`、`FontIcon`。

新增控件通常只需要在 `src/withui3/controls.py` 里声明三件事：原生类型、
位置参数挂到哪个属性、子元素挂到哪个集合。

### 导航、搜索与提示

`NavigationView`、`AutoSuggestBox` 和 `InfoBar` 都是原生 WinUI 控件：
`NavigationViewItem` / `NavigationViewItemHeader` / `NavigationViewItemSeparator`
放进 `NavigationView` 的 `menu_items`，其他子元素成为它的 `content`。
`NavigationViewItem` 的位置参数是文字，`tag` 用来存页面键；`with` 块里的
`FontIcon` 成为图标，嵌套的 `NavigationViewItem` 进入下一级菜单。

```python
from withui3 import (
    AutoSuggestBox,
    FontIcon,
    InfoBar,
    NavigationView,
    NavigationViewItem,
    NavigationViewItemHeader,
    NavigationViewItemSeparator,
    StackPanel,
)
from withui3.enums import (
    InfoBarSeverity,
    NavigationViewBackButtonVisible,
    NavigationViewPaneDisplayMode,
)


def selection_changed(sender, _args) -> None:
    item = sender.selected_item
    if isinstance(item, NavigationViewItem):
        print(f"Selected: {item.tag}")


with NavigationView(
    pane_display_mode=NavigationViewPaneDisplayMode.Left,
    is_back_button_visible=NavigationViewBackButtonVisible.Collapsed,
    is_settings_visible=False,
    on_selection_changed=selection_changed,
):
    NavigationViewItemHeader("CONTROLS")
    with NavigationViewItem("Home", tag="home"):
        FontIcon(glyph="\ue80f")
        NavigationViewItem("Nested", tag="nested")   # 子项 → menu_items
    NavigationViewItemSeparator()

    # 非菜单元素成为 NavigationView 的内容区
    with StackPanel(spacing=10, margin=(16, 16, 16, 16)):
        AutoSuggestBox(
            placeholder_text="Search controls",
            items=["Button", "Slider", "GridView"],
        )
        InfoBar(
            title="Ready",
            message="NavigationView, AutoSuggestBox and InfoBar are live.",
            severity=InfoBarSeverity.Informational,
            is_open=True,
        )
```

- `AutoSuggestBox` 用 `items=[...]` 提供建议；`on_text_changed`、
  `on_suggestion_chosen`、`on_query_submitted` 分别对应 TextChanged、
  SuggestionChosen、QuerySubmitted 事件
- `InfoBar` 用 `title`、`message`、`severity` 声明；`is_open` 控制显示，
  `is_closable` 控制是否显示关闭按钮
- `NavigationView` 的 `on_selection_changed` 里，`sender.selected_item` 返回
  被选中的 `NavigationViewItem` 包装对象，`item.tag` 直接是 `str`
  （这就是 Gallery 分发页面的方式）

### 进度与徽标

`ProgressBar` 用 `value` / `minimum` / `maximum` 显示确定进度，
`is_indeterminate=True` 进入不确定模式，`show_error=True` / `show_paused=True`
切换错误和暂停外观：

```python
with StackPanel(spacing=10):
    ProgressBar(value=65, minimum=0, maximum=100, width=240)
    ProgressBar(is_indeterminate=True, width=240)
    ProgressBar(value=40, show_error=True, width=240)
    ProgressBar(value=40, show_paused=True, width=240)
```

`ProgressRing` 用 `is_active` 启停动画，`is_indeterminate` 切换确定/不确定模式；
确定模式下还可以声明 `value` / `minimum` / `maximum`：

```python
with StackPanel(orientation=Orientation.Horizontal, spacing=12):
    ProgressRing(is_active=True, width=36, height=36)
    ProgressRing(is_active=True, is_indeterminate=False, value=65, width=36, height=36)
```

`InfoBadge` 用 `value=` 显示数字；图标通过原生 `icon_source=` 传入 `IconSource`
（如 `FontIconSource` / `SymbolIconSource` 的实例），库不额外包装图标源：

```python
with StackPanel(orientation=Orientation.Horizontal, spacing=12):
    InfoBadge(value=5)
    InfoBadge(value=99)
```

### 展开、列表与菜单分隔线

`Expander` 的 `header` 是原生 `Object` 属性，字符串会自动装箱；`with` 块里的
元素成为展开后的 `content`。`is_expanded` 控制初始状态，`on_expanding` /
`on_collapsed` 绑定原生 `Expanding` / `Collapsed` 事件：

```python
with Expander(
    header="Advanced options",
    is_expanded=True,
    on_expanding=lambda sender, _args: print("expanding"),
    on_collapsed=lambda sender, _args: print("collapsed"),
):
    TextBlock("Content shown when the expander is open.")
```

`ListView` 用 `with` 声明 `items`，`ListViewItem` 的位置参数是列表项内容；
`selection_mode` 使用已有的 `SelectionMode`，`on_selection_changed` 里的
`sender.selected_item` 返回被选中的 `ListViewItem` 包装元素（无选中时为 `None`）：

```python
with ListView(
    selection_mode=SelectionMode.Single,
    on_selection_changed=lambda sender, _args: print(
        getattr(sender.selected_item, "content", None)
    ),
):
    ListViewItem("First item")
    ListViewItem("Second item")
```

`MenuFlyoutSeparator` 可以放进 `MenuFlyout` 的 `items`，在菜单项之间画分隔线：

```python
with Button("More actions"):
    with MenuFlyout(placement=Placement.Bottom):
        MenuFlyoutItem("Copy")
        MenuFlyoutSeparator()
        MenuFlyoutItem("Delete")
```

### 图片与 FlipView

```python
with FlipView(max_width=400, height=270, orientation=Orientation.Vertical):
    Image(source="examples/static/安徽交通广播.jpg")
```

- `Image.source` 接受相对路径、绝对路径和 `http(s)://` 等带 scheme 的 URI；
  相对路径按当前工作目录解析。
- 本地图片会转成 `file:///` URI。**不做百分号编码**：Windows App SDK 的
  `BitmapImage` 读不了编码后的中文路径，会静默触发 `ImageFailed`。
- `FlipView` 原生没有 `Orientation` 属性；`orientation=Orientation.Vertical`
  会替换成纵向的 `ItemsPanel`，选中项/滚动仍然可用。

## 示例与验证

`examples/Gallery` 是库的真实集成样例：原生 `NavigationView` 侧栏、
`AutoSuggestBox` 搜索、原生 `TitleBar`（搜索框嵌入标题栏，汉堡按钮折叠导航）
和 25 个官方控件条目，仍为中文界面。外壳使用
`App(..., scrollable=False, extends_content_into_title_bar=True)`，设置
`Backdrop.Mica` 并用主题资源画刷让导航、正文和标题栏融入 Mica，跟随系统
深浅主题（深色系统主题下呈现深色 Mica）。界面、示例标题与说明均为简体中文；
官方英文元数据保留为内部来源与搜索别名。直接运行：

```powershell
uv run "examples\Gallery\Gallery.py"
```

布局上，内容区的 `ScrollViewer` 与内部 `StackPanel` 均采用 `Stretch` 对齐并随窗口
伸缩：`ScrollViewer` 右外边距为 0，滚动条贴窗口右缘，正文 `StackPanel` 右侧留出
24 DIP。窗口最小尺寸为 640×500 DIP，可自由缩放。标题栏搜索框监听 `TitleBar` 的
`on_size_changed`，宽度在 160–620 DIP 之间随窗口收缩；`NavigationView` 使用
`Auto` 显示模式且 `compact_mode_threshold_width=600`：宽窗口展开侧栏，变窄时收为
可点击的图标栏（最小窗口也保留图标栏），标题栏汉堡按钮可折叠/展开侧栏；侧栏
折叠或展开时，内容区自动填满剩余空间。首页 Hero 改用官方分层：底层
`hero_background()`（深色为 `#020B20`，浅色为 `#CED8E4` → `#D5DBE3` 纵向渐变），
头图以 `Stretch.UNIFORM_TO_FILL` 铺满并设置 0.8（深色）/ 0.9（浅色）不透明度，
`hero_overlay()` 改为纵向渐隐到底层背景色（不再是左侧横向色块），避免透明 PNG
直接叠在 Mica 上产生撕裂。分类、全部控件和搜索结果的卡片网格用 `ItemsRepeater` +
`UniformGridLayout` 随可用宽度自动重排。

也可以指定启动页（`home` / `all` / 分类 id / 控件 id）：

```powershell
$env:WITHUI3_GALLERY_START_PAGE = "Button"
uv run "examples\Gallery\Gallery.py"
```

`examples/Controls` 下每个 `.py` 都是一个可以单独运行的小应用：

```powershell
uv run "examples\Controls\Basic Input\CheckBox.py"
```

看不到窗口的环境（CI、远程会话）可以打开冒烟模式：

```powershell
$env:WITHUI3_SMOKE_EXIT_MS = "900"     # 启动后自动关窗
$env:WITHUI3_SMOKE_INTERACT = "1"      # 用代码触发第一个可交互控件
uv run "examples\Controls\Basic Input\CheckBox.py"
```

仓库自带一键冒烟脚本，会启动全部示例、检查退出码、stderr、`SMOKE:` 标记，
以及图片是否真的解码成功：

```powershell
uv run python tests\smoke_examples.py
```

新库能力（`Grid` 行列与附加属性、非滚动 `App`、装饰型 `StackPanel.children`、
`NavigationView` / `AutoSuggestBox` / `InfoBar`）用一个直接启动的真窗口脚本验证。
设置 `WITHUI3_SMOKE_EXIT_MS` 后窗口会自动关闭，stdout 应包含 `LIB:` 开头的检查
结果，并且退出码为 0、stderr 为空：

```powershell
$env:WITHUI3_SMOKE_EXIT_MS = "1800"
uv run python tests\smoke_library_features.py
```

第二批库控件（`ProgressBar`、`ProgressRing`、`InfoBadge`、`Expander`、
`ListView` / `ListViewItem`、`MenuFlyoutSeparator`）由另一个直接启动的真窗口
脚本验证。设置 `WITHUI3_SMOKE_EXIT_MS=1800` 后窗口会自动关闭，stdout 应出现
`SMOKE: launched` / `SMOKE: activated` / `SMOKE: closed` 和 `LIB2:` 开头的
检查结果（`progress-bar`、`progress-ring`、`info-badge`、`expander`、
`listview`、`menu`、`selected=Alpha`、`selected-wrapper=True` 等），退出码为 0、
stderr 为空。脚本会在构建完成后用代码选中 `ListView` 第一项，以验证
`on_selection_changed` 回调和 `selected_item` 返回包装元素，不需要
`WITHUI3_SMOKE_INTERACT`：

```powershell
$env:WITHUI3_SMOKE_EXIT_MS = "1800"
uv run python tests\smoke_library_controls.py
```

原生 `TitleBar`、Mica 背景、主题资源画刷、标题栏按钮配色与最小窗口尺寸由另一个
真窗口脚本验证。脚本设置 `app.window_min_size = (720, 520)`，在首帧后检查标题栏
按钮颜色与最小尺寸已生效。设置 `WITHUI3_SMOKE_EXIT_MS=1600`（或 `1800`）后窗口
会自动关闭，stdout 应出现 `LIB3: titlebar-built`、`LIB3: theme-brush-ok`、
`LIB3: caption-colors-ok`、`LIB3: min-size-ok` 以及
`SMOKE: launched` / `SMOKE: activated` / `SMOKE: closed`，退出码为 0、stderr 为空：

```powershell
$env:WITHUI3_SMOKE_EXIT_MS = "1600"
uv run python tests\smoke_library_window.py
```

Gallery 的全部页面（首页、全部控件、分类页与 25 个控件页）另有冒烟脚本，
会逐个通过 `WITHUI3_GALLERY_START_PAGE` 启动，验证页面注册表与 catalog 一致、
退出码、stderr、`SMOKE:` 标记和图片解码：

```powershell
uv run python tests\smoke_gallery.py
```

## 目录

```
src/withui3/
  _core.py      # 元素基类、with 上下文栈、属性/事件/内容挂载、Grid 附加属性、@ 主题画刷
  _app.py       # Bootstrap → Application → Window → 页面，滚动外壳/标题栏配色/Mica/窗口尺寸与最小尺寸/冒烟
  _titlebar.py  # 标题栏按钮颜色的可空 IReference<Color> COM 辅助
  controls.py   # 控件声明（含 NavigationView、TitleBar、AutoSuggestBox、InfoBar 等）
  panels.py     # StackPanel / Grid / Border / ScrollViewer
  enums.py      # 枚举门面
  styles.py     # 按钮风格
  layouts.py    # ItemsRepeater 布局
examples/
  Controls/     # 每个控件一个可独立运行的小示例
  Gallery/      # 真实集成样例：NavigationView 外壳 + 25 个官方控件页
    Gallery.py  # 入口：uv run "examples\Gallery\Gallery.py"
    gallery/    # app.py（外壳/导航/搜索）、catalog.py、pages/、ui.py、theme.py、views.py
tests/
  smoke_examples.py         # Controls 示例逐个启动
  smoke_gallery.py          # Gallery 全部页面逐个启动
  smoke_library_features.py # Grid/App/导航等新库能力冒烟
  smoke_library_controls.py # 第二批控件（进度/徽标/展开/列表/菜单分隔线）冒烟
  smoke_library_window.py   # TitleBar/Mica/主题画刷冒烟
```

## 限制

- 只支持 Windows；`App.run()` 会阻塞在 WinUI 消息循环里。
- 不写 `.xaml` 文件，全部界面由 Python 构建。
- 控件构造必须在 `App.run()` 触发的页面函数里（Windows App SDK Bootstrap 之后），
  模块导入阶段只能 import，不能实例化控件。
- `sender` 是包装对象；如果需要原生对象，用 `sender.native`。
- `_live` 会保留本次页面构建中创建的包装元素，供事件保引用和
  `selected_item` / `tag` 还原；局部清空并重建大量内容时目前不会自动回收旧包装，
  长生命周期、高频重建页面的应用需要留意内存增长。
