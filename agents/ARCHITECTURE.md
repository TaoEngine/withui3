# 架构

WithUI3 只做一件事：把 pywinrt 的命令式控件树包装成声明式 Python 代码。所有控件、属性、事件仍然是 WinRT 投影本身，库不生成 XAML，也不维护自己的渲染层。源码在 `src/withui3/`，公共 API 由 [`__init__.py`](../src/withui3/__init__.py) 统一导出。

## 0. 项目组成与职责

| 位置 | 职责 |
| --- | --- |
| `src/withui3/` | 库本体（见下表）。公共导出包含 `App`、控件与布局容器、枚举门面、`ItemsRepeater` 布局声明、`ButtonStyle`、`Backdrop` 等；完整清单以 `__init__.py` 的 `__all__` 为准。除基础控件外，还封装了 `AutoSuggestBox`、`NavigationView` / `NavigationViewItem` / `NavigationViewItemHeader` / `NavigationViewItemSeparator`、`InfoBar`、`TitleBar`、`ProgressBar`、`ProgressRing`、`InfoBadge`、`Expander`、`ListView` / `ListViewItem`、`MenuFlyoutSeparator` 等。 |
| [`examples/Minimal/`](../examples/Minimal/README.md) | Agent 的最小可用示例集（`basic_input/` 14 个 + `collections/` 3 个，共 17 个 `.py`）：发烟、语法优化、窗口/组件/特性验证基准；Python 内零注释、零 docstring，资产在 `examples/Minimal/assets/`。 |
| [`examples/Gallery/`](../examples/Gallery/README.md) | 仿微软 WinUI Gallery 的中文集成样例：原生 `TitleBar`（搜索框在标题栏、汉堡按钮切换 `NavigationView`）+ `Backdrop.Mica` + 主题资源 + 响应式布局 + 640×500 DIP 最小窗口；当前 25 个官方控件条目、77 张示例卡片、7 个分类。 |
| [`docs/`](../docs/README.md) | 用户手册（`README.md` + `01`–`11` 章）。**docs 属于用户**：用户会编辑它来定义自己更喜欢的写法；开发时以 docs 现有风格为准，不擅自大改。 |
| `agents/` | 开发 Agent 的内部档案（本目录）：架构、规范、TODO、注意事项、关键取舍；不是用户教程。 |
| [`tests/`](../tests/README.md) | 仓库根目录的测试脚本与 `tests/README.md` 命令入口；真窗口冒烟。 |
| [`AGENTS.md`](../AGENTS.md) | 只做索引：阅读顺序、目录地图、`src/withui3` 文件表、快速命令。 |

### `src/withui3` 文件

| 文件 | 作用 |
| --- | --- |
| `__init__.py` | 公共导出：控件、枚举、布局、样式、`App`、`__version__`。 |
| `_app.py` | `App` 生命周期：引导 WinUI、建窗、页面容器、窗口尺寸/最小尺寸、Mica、`TitleBar` 集成、标题栏配色、冒烟协议（第 5、6 节）。 |
| `_core.py` | `Element` 基类：`with` 上下文、属性/事件映射、值转换、主题画刷、模板捕获。 |
| `_titlebar.py` | 用 `ctypes` 构造可空 `IReference<Color>`，写入系统标题栏按钮颜色（第 5 节）。 |
| `controls.py` | WinUI 控件包装与专属适配（`Image`、`FlipView`、`ItemsRepeater`、`NavigationView`、`TitleBar` 等）。 |
| `enums.py` | PascalCase 枚举门面与 `Backdrop`。 |
| `layouts.py` | `ItemsRepeater` 的布局声明与原生面板宿主。 |
| `panels.py` | `StackPanel`、`Grid`、`Border`、`ScrollViewer` 与 Grid 轨道/尺寸转换。 |
| `styles.py` | `ButtonStyle` 预置按钮样式。 |
| `py.typed` | PEP 561 类型标记（空文件）。 |

## 1. 元素模型

`withui3._core.Element` 是所有控件的基类。子类声明若干类元数据：

| 元数据 | 含义 | 例子 |
| --- | --- | --- |
| `_native_type` | 对应的 pywinrt 原生类 | `StackPanel` |
| `_primary_attr` | 位置参数写到哪 | `Button` → `content`，`TextBlock` → `text` |
| `_content_attr` | 单值内容属性 | `content`、`Border.child` |
| `_children_attr` | 子元素集合属性 | `children`、`items`、`menu_items` |
| `_icon_attr` | 图标属性 | `MenuFlyoutItem.icon`、`NavigationViewItem.icon` |
| `_supports_flyout` | 是否接受 `MenuFlyout` | `Button`、`SplitButton` |
| `_object_props` | 需要装箱成原生 `object` 的字符串属性 | `header`、`on_content`、`NavigationViewItem.tag` |
| `_is_flyout` / `_is_icon` / `_is_title_bar` | 标记浮出控件 / 图标 / 标题栏控件 | `MenuFlyout`、`FontIcon`、`TitleBar` |

`NavigationView` 覆写 `_add_child`：`NavigationViewItem` / `NavigationViewItemHeader` / `NavigationViewItemSeparator` 进入 `menu_items`，其它子元素成为其 `content`。`TitleBar` 也以 `content` 承接子元素（例如标题栏中的搜索框）。

构造顺序：

```
创建原生控件
  → 位置参数（content / text）
  → 绑事件（只有原生存在 add_<event> 才算事件）
  → 设关键字属性（items/style/对象属性/值转换等有专门处理，其余直接 setattr）
  → 挂到当前 with 父元素；没有父元素就记为顶层元素
```

事件先于属性绑定，是为了让 `is_checked=True`、`value=800` 这类初始值触发的事件也能进入用户回调（异常由包装层捕获）。

## 2. with 上下文

模块级 `_stack` 保存当前父元素。`Element.__enter__` 入栈、`__exit__` 出栈；元素构造时读取 `_stack[-1]` 并调用父元素的 `_add_child`。挂载规则按优先级：

1. `MenuFlyout`（`_is_flyout`）→ 父元素的 `flyout`（父元素须 `_supports_flyout`）；
2. `FontIcon`（`_is_icon`）→ 父元素有 `_icon_attr` 时写入 `icon`；父元素已有字符串 `content` 时，把图标和文字组合进一个横向 `StackPanel` 再作为内容；
3. 父元素有 `_children_attr` → 追加到集合（`Grid` / `StackPanel` / 模板宿主等用 `children`，`ComboBox` / `GridView` / `RadioButtons` 等用 `items`）；
4. 父元素有 `_content_attr` → 赋给内容属性；
5. 否则抛 `TypeError`。

`_live` 保存页面创建过的全部包装对象，防止 Python 侧被 GC 后事件回调丢失，同时用于 `selected_item` 反查包装元素与冒烟回读；`_roots` 收集顶层元素；`_capture_stack` 供 `ItemsRepeater` 模板捕获使用。`App._build_page()` 在页面函数结束后取 `_roots`：没有顶层元素会报错；**多个顶层元素会被自动包进一个纵向 `StackPanel`**，再放入页面容器。

模板函数执行期间 `capture_elements()` 会临时清空 `with` 栈，把模板创建的顶层元素收进 bucket（供 `ItemsRepeater.refresh()` 挂到布局面板），结束后恢复原来的栈。

## 3. 属性、装箱与值转换

- 属性名直接使用 pywinrt 的 snake_case；写错就是原生 `AttributeError`。`Element.__setattr__` 会把非下划线、非类属性的赋值经 `_set_prop` 转发到原生属性，所以 `preview.fill = brush`、`output.text = ...` 这类写法真的生效；原生没有该属性时退化为普通 Python 属性。
- 原生 `object` 属性（`content`、`header`、`on_content`、`tag` 等，列在类的 `_object_props`）收到 `str` 时用 `box_string()` 装箱；`items` 里的字符串同理。非 `content` 的对象属性直接收到包装元素时，会先解包成 `native` 再设置（如 `icon`、`header`）。
- 枚举属性只接受原生枚举成员。`withui3.enums` 用 PascalCase 门面暴露 `Orientation.Vertical`、`SelectionMode.Single`、`NavigationViewPaneDisplayMode.Auto`、`Backdrop.Mica` 等，值仍是原生成员。
- `style=ButtonStyle.Accent` 会用资源 key（`AccentButtonStyle` 等）到 `Application.current.resources` 查找并 `as_(Style)` 赋给控件。`navigate_uri` 字符串会转成原生 `Uri`。

### 颜色、画刷与尺寸简写

- 颜色属性（`background`、`foreground`、`fill`、`stroke`、`border_brush`）接受 `#RGB` / `#RRGGBB` / `#AARRGGBB` 或常用颜色名，转成缓存的原生 `SolidColorBrush`。
- **`@ThemeBrushName`**（如 `@TextFillColorPrimaryBrush`、`@CardBackgroundFillColorDefaultBrush`）：`_brush` 经 `Application.current.resources.lookup(name)` 取出当前主题的原生 `Brush` 后直接赋给控件。它跟随构造时的系统主题，但**不是动态 ThemeResource**；运行中切换主题不保证已建控件立即换色。`@` 字符串不会触发下面的浅色自动主题逻辑。
- 普通浅色十六进制 `background`（亮度判定的浅色）：`_set_prop` 会把该元素的 `RequestedTheme` 设为 `Light`（子元素继承），避免浅色卡片上的默认文字在深色主题下变成白字。固定浅底上若显式写了主题文字画刷（如 `TEXT_PRIMARY`），深色主题下仍会浅底白字——要把浅色 pastel 块配显式深色文字（Gallery 的惯例），或改用主题化 `SURFACE`/`SURFACE_ALT`。
- `margin` / `padding` / `border_thickness`：单个数字表示四边一致；也接受 1、2、4 个数值的元组/列表（1 项四边一致；2 项按 XAML 语义为“水平,垂直”；4 项为左、上、右、下），其它长度抛 `ValueError`。`App(content_padding=...)` 采用同一规则且不接受字符串。`corner_radius` 数字简写为四角一致；`text_wrapping` 的 bool → `TextWrapping`。
- WinUI 3 原生 `StackPanel` 支持 `padding`、`background` 与边框/圆角属性；但 withui3 保留统一的“装饰型”包装规则：带 `border_brush` / `border_thickness` / `corner_radius` 时，`panels.StackPanel` 的原生根变成 `Border(child=内层 StackPanel)`，`orientation`/`spacing` 转发到内层，背景、padding、边框、圆角落在外层 `Border`，`children` 属性统一返回内层 children。只写 `background` / `padding` 时不触发包装，直接由原生 `StackPanel` 接收。
- `Grid` 的 `rows` / `columns` 在构造时弹出并转换为原生 `RowDefinition` / `ColumnDefinition`（`rows` 写 `height`，`columns` 写 `width`）；规格可为数字（像素）、`"*"` / `"2*"`（星号比例）、`"Auto"`、`None`（星号 1）、原生 `GridLength` 或单个值。轨道只在构造时读取，之后再改不会重建。子元素直接写 `grid_row`、`grid_column`、`grid_row_span`、`grid_column_span`，由 `_set_grid_attached` 调 `NativeGrid.set_row/set_column/set_row_span/set_column_span`。

### 图片与 FlipView

- `Image.source` 收到字符串时：带 scheme 的 URI（`http(s)://`、`ms-appx:`、`ms-appdata:`、`data:` 等）直接交给 `BitmapImage(Uri(value))`；本地路径按当前工作目录解析（相对路径 = `Path.cwd() / path`），`resolve()` 后必须存在（否则抛 `FileNotFoundError`），再转成 `file:///` URI。**保留原始 Unicode、不做百分号编码**：Windows App SDK 的 `BitmapImage` 读 `%E5%AE%89...` 形式的中文路径会 `ImageFailed`。示例中应用 `Path(__file__).resolve()` 生成绝对路径，避免依赖 cwd。
- 原生 `FlipView` 没有 `Orientation` 属性。`orientation=Orientation.Vertical` 时把 `items_panel` 换成只含纵向 `StackPanel` 的 `ItemsPanelTemplate`；`Horizontal` 不做操作；其它值抛 `TypeError`。不要换成 `ItemsStackPanel`——会让 FlipView 在首帧布局时原生崩溃（`-1073741189`）。
- FlipView 的 item 容器默认按内容自然尺寸布局，`FlipView.__init__` 会把 `HorizontalContentAlignment` / `VerticalContentAlignment` 设成 `Stretch`（未显式传入时），否则 3000px 的图片不会缩到视口里。

### ItemsRepeater 与布局

原生 `ItemsRepeater.ItemTemplate` 需要 `DataTemplate` / `IElementFactory`，而 pywinrt 没有 `IElementFactory` 投影，Python 模板无法直接挂上去。因此 `withui3.ItemsRepeater` 是 Python 侧实现（`controls.py` + `layouts.py`）：

- 原生根元素是一个 `Grid`；`layouts.make_host(layout)` 决定内部面板：`StackLayout` → `StackPanel`；`UniformGridLayout` → `VariableSizedWrapGrid`（`item_width/item_height = min_item_width/min_item_height`，并按 `min_column_spacing`/`min_row_spacing` 给每个子项追加 margin）；`FlowLayout` → `VariableSizedWrapGrid`（`ItemWidth/ItemHeight` 留 NaN，由第一个子元素尺寸决定格子大小；`min_item_spacing` 同样通过子项 margin 实现，`line_spacing`/`line_alignment` 仅保留参数）；`VariedImageSizeLayout` → 固定宽度列的 `Grid` + 每列一个 `StackPanel`（`spacing` 作间距）。`FlowLayout` / `VariedImageSizeLayout` 是 Python 侧近似实现（非虚拟化），不等同于官方 Gallery 的自定义虚拟化布局。
- 每个数据项在 `capture_elements()` 里调用 `template(item)`：临时清空 `with` 栈，把模板创建的顶层元素收进 bucket，再挂到布局面板；模板产生多个顶层元素时会被包进一个原生 `StackPanel`；模板没有创建元素则跳过该项。
- `refresh()` 清空面板后按 `items` 重建全部项目；修改 `items`、`layout` 或 `item_template` 后**必须调用 `refresh()`**，不会自动刷新。当前没有虚拟化/回收，所有项目一次性创建，数据量大时内存与启动时间线性增长。
- 四个布局声明（`StackLayout`、`UniformGridLayout`、`FlowLayout`、`VariedImageSizeLayout`）是 Python `dataclass`，不是原生 Layout 对象；`layouts.make_host` 把它们翻译成原生面板。

## 4. 事件适配

`on_<event>` 映射到原生 `add_<event>`（只有原生确实存在该方法时才当作事件，避免把 `on_content` 误判为事件）。订阅时包一层：

```python
def wrapper(_sender, args, _handler=handler, _self=self):
    try:
        _handler(_self, args)          # sender 是包装对象，不是裸 WinRT 对象
    except BaseException:
        traceback.print_exc()          # 绝不穿回原生层
```

- 包装对象提供 `content`、`text`、`selected_item`、`tag` 的 Python 值视图，其余属性通过 `__getattr__` 转发到 `self.native`；需要原生对象时用 `element.native`。
- `selected_item`：若选中项是字符串（已拆箱或可 `unbox_string` 的装箱字符串）返回 `str`；否则在 `_live` 中反查对应的包装元素并返回（如 `NavigationViewItem`、`ListViewItem`、`RadioButtons` 里的包装项）；都找不到则返回原生对象。`tag` 读取时 `unbox_string`，写入时经 `_set_prop`（字符串会装箱）。
- 回调异常一律捕获并打印 traceback，不会穿回原生层；代价是回调异常会污染 stderr（冒烟测试要求 stderr 为空，回调里须自行避免异常）。`sender` 是包装元素，`sender.content`/`text` 等是 Python 值。

## 5. 应用生命周期与窗口

`App` 构造只保存配置，不创建任何 XAML 对象：

```python
App(
    page,                              # 页面构建函数（无参、用 with 声明 UI）
    *,
    scrollable=True,                   # True 自动包 ScrollViewer；False 根元素直接铺满
    content_padding=16,                # 仅 scrollable=True 时使用；数字或 1/2/4 元组
    extends_content_into_title_bar=False,  # 开启原生 TitleBar 集成
)
```

另有实例属性：`window_title`（默认 `"WithUI3"`）、`window_size`（DIP，默认 `(800, 600)`）、`window_min_size`（DIP，默认 `None` 不限制）、`window_backdrop`（`Backdrop.Mica` / `Acrylic` / `Default`）。`run()` 的顺序：

```
SetProcessDpiAwarenessContext(-4)
initialize(ON_NO_MATCH_SHOW_UI)
Application.start(...)                 # 阻塞
  _on_launched → _launch:
    合并 XamlControlsResources
    Window() → title → _apply_backdrop（Mica/Acrylic；失败静默跳过）
    extends_content_into_title_bar=True 时设 Window.extends_content_into_title_bar
    构建页面（page 函数）→ 合并多顶层元素 → 按 scrollable 套容器或直接作为 win.content
    extends_content_into_title_bar=True 时：在 live_elements 中找 TitleBar
        （找不到抛 RuntimeError）→ win.set_title_bar(title_bar.native)
    win.add_closed(...) → win.activate()
    extends_content_into_title_bar=True 时 _apply_caption_theme(win)
    _apply_window_min_size(win, window_min_size)
    _apply_window_size(win, window_size)
    冒烟定时器（若 WITHUI3_SMOKE_EXIT_MS > 0）
  窗口关闭 → _on_closed → SMOKE: closed（冒烟模式）→ Application.current.exit()
finally: shutdown()
若启动/构建失败（_failed）：退出码 1
```

`_WithUIApplication` 同时实现 `IXamlMetadataProvider`（三个方法转发给 `XamlControlsXamlMetaDataProvider`），否则控件模板/资源解析不可用。`Application` 实例必须保引用（放在 `run()` 的 `holder` 列表里）。

### 页面容器（scrollable 两种分支）

- `scrollable=True`（默认）：页面根元素外面自动套一层 `ScrollViewer`，`padding=content_padding`（DIP，数字或 1/2/4 元组，默认 16），垂直滚动条 `AUTO`、水平 `DISABLED`。`win.content` 是这个 ScrollViewer，页面元素是它的 content。
- `scrollable=False`：根元素直接作为 `win.content` 铺满窗口客户区，由页面自己负责滚动区域。Gallery 使用 `scrollable=False`，在 `NavigationView` 内容区里自建 `ScrollViewer`（全 `Stretch`、无固定宽高、`margin=(20, 8, 0, 8)`，配合 `content_host` 的 `margin=(0, 0, 24, 0)` 让滚动条贴右缘并保留正文右留白）。
- 多个顶层元素：`_build_page()` 会先把它们包进一个纵向 `StackPanel`，再按上面的规则套容器。

### 窗口尺寸与最小尺寸

- `Window.bounds` 在首次 `activate()` 时会被 WinUI 重置为默认大小，activate 之前的 `SetWindowPos` 会被覆盖。因此尺寸在 activate 之后设置。查找 HWND 时按“当前进程 + `WinUIDesktopWin32WindowClass` + 窗口标题”枚举窗口，避免误抓同类的其它 WinUI 窗口。
- `_apply_window_size`：`window_size` 按 DIP 传入，用 `GetDpiForWindow()` 换算成物理像素（`int(width * dpi / 96)`）后 `SetWindowPos`（不改位置、不改 Z 序、不激活）。
- `_apply_window_min_size`：`window_min_size`（DIP）经 `GetDpiForWindow()` 缩放成物理像素，取 `win.app_window.presenter` 并显式 `as_(OverlappedPresenter)` 后设置 `preferred_minimum_width` / `preferred_minimum_height`。`presenter` 属性虽然可能 `isinstance` 为真，但不向下转换拿不到 `PreferredMinimum*`。不是 Overlapped 窗口、找不到 HWND 或旧系统不支持时静默忽略（返回 `False`）；实际最小尺寸由系统/窗口边框决定。
- Gallery 使用 `WINDOW_SIZE=(1460, 840)` 与 `MIN_WINDOW_SIZE=(640, 500)`（DIP）；窗口可自由缩放但不会明显小于最小尺寸。

### 标题栏、Mica 与主题

- **TitleBar 集成**：`TitleBar` 是页面内的控件（`_is_title_bar=True`，`_content_attr="content"`，子元素如 `AutoSuggestBox` 进入标题栏）。`App(..., extends_content_into_title_bar=True)` 时，`_launch` 构建页面后在 `live_elements()` 中找第一个 `_is_title_bar` 标记的元素；没有则抛 `RuntimeError`，有则 `win.set_title_bar(title_bar.native)` 集成为系统标题栏。`TitleBar` 的 `PaneToggleRequested`（`on_pane_toggle_requested`）可用来切换 `NavigationView.is_pane_open`。
- **标题栏按钮配色（`_titlebar.py`）**：`_apply_caption_theme(win)` 在 `win.set_title_bar(...)` 与 `win.activate()` **之后**调用（系统会在设置标题栏和激活窗口时重置按钮颜色，过早设置会退回默认强调色悬停底）。它把 `title_bar.preferred_height_option` 设为 `TitleBarHeightOption.TALL`，并在 `Application.current.requested_theme == ApplicationTheme.DARK` 时选择深/浅两套按钮颜色，交给 `_titlebar.set_button_colors(title_bar, dark)`：
  - 深色：按钮前景与悬停前景 `RGBA(255, 255, 255, 255)`，悬停背景 `RGBA(24, 255, 255, 255)`；
  - 浅色：按钮前景与悬停前景 `RGBA(255, 0, 0, 0)`，悬停背景 `RGBA(24, 0, 0, 0)`。
  - `AppWindowTitleBar` 的颜色属性类型是可空 `Windows.Foundation.IReference<Color>`，pywinrt 目前不能把 Python `Color` 自动装箱成它。`_titlebar.py` 用 `ctypes` 构造最小的只读 `IReference<Color>` COM 对象（实现 QI/AddRef/Release/GetIids/GetClassName/GetTrustLevel/GetValue，并用模块级列表保活对象/回调/虚表），再直接调用 `IAppWindowTitleBar` 的稳定 vtable 槽位：**11 = 前景、13 = 悬停背景、15 = 悬停前景**。任一 HRESULT 为负会抛 `OSError`，外层 `_apply_caption_theme` 捕获后保留默认外观；系统不支持自定义标题栏按钮时同样静默降级。`tests/smoke_library_window.py` 会在首帧后回读 `button_foreground_color` 与 `button_hover_background_color`（alpha==24）验证写入生效。
  - 配色是启动时按当前主题写入一次；不承诺运行中切换主题实时更新。
- **Mica / Acrylic**：`_apply_backdrop` 把 `Backdrop.Mica` 映射为 `MicaBackdrop()`、`Backdrop.Acrylic` 映射为 `DesktopAcrylicBackdrop()`、`Default`/`none` 不设置；整个调用在 try/except 中，Windows 10 等不支持的环境静默跳过（无背景材质，窗口与主题资源仍正常）。Mica 只有在根/内容表面透明或使用主题资源时才能透出：Gallery 根 Grid 使用 `CANVAS="transparent"`，卡片/导航使用 `@ThemeBrushName`。
- **主题资源在构造/构建时解析**：`@ThemeBrushName` 在控件构造时经 `Application.current.resources.lookup` 解析为当前主题的 Brush；Gallery 的 `hero_background()` / `hero_image_opacity()` / `hero_overlay()` 在页面构建时读取 `Application.current.requested_theme`；标题栏配色在启动时读取。运行中实时切换系统主题，不保证已建控件（含头图与标题栏按钮）立即换色；重开应用最稳妥。Gallery 的 `theme.py` 把界面色集中为 `@` 主题资源与 `WINDOW_SIZE`/`MIN_WINDOW_SIZE` 等常量（原先的固定内容宽度常量已随自适应布局移除），并约定 `ACCENT` 只作前景强调、实心填充用 `ACCENT_FILL`、强调填充上的文字用 `TEXT_ON_ACCENT`、浅色 pastel 用显式深色文字。
- `Window` 与所有 XAML 对象必须在 `Application.start` 回调里（Bootstrap 之后）创建；UI 线程是 STA，跨线程访问控件会 `RPC_E_WRONG_THREAD`，库不做线程调度。

## 6. 冒烟协议

- `WITHUI3_SMOKE_EXIT_MS`（毫秒）打开冒烟模式：启动后打印 `SMOKE: launched`、`SMOKE: activated`，定时器到点关窗并打印 `SMOKE: closed`。
- 可选 `WITHUI3_SMOKE_INTERACT=1`：首帧后（`min(250, max(1, ms // 3))` ms 的定时器）用代码触发第一组可交互控件——第一个带 click 事件的 Button（RepeatButton 用 `RepeatButtonAutomationPeer`，其它用 `ButtonAutomationPeer`）、CheckBox 勾选、ToggleSwitch 开关（先开再关）、Slider 赋值 42、ComboBox / RadioButtons 选 `selected_index=1`、GridView 选 `selected_index=0`、RadioButton 勾选；每个动作打印 `SMOKE: interact <label>`（失败打印 `... failed`），最后打印全部 TextBlock 文本（`SMOKE: text[i]=...`）。
- 有 `Image` 时还会在关窗前的 60% 时间点打印 `SMOKE: image[i] WxH`；`0x0` 表示 `ImageFailed`，测试会判为失败。
- 冒烟脚本（`tests/smoke_minimal.py`、`tests/smoke_gallery.py`、`tests/smoke_library_features.py`、`tests/smoke_library_controls.py`、`tests/smoke_library_window.py` 及后续脚本）都以子进程启动真实窗口，由脚本为子进程设置 `WITHUI3_SMOKE_EXIT_MS`（必要时还有 `WITHUI3_SMOKE_INTERACT`），并检查退出码 0、stderr 为空、必需标记齐全与图片解码。各脚本的期望标记（库测试为 `LIB:` / `LIB2:` / `LIB3:`）与时长以 [tests/README.md](../tests/README.md) 和 [docs/09-testing-and-minimal.md](../docs/09-testing-and-minimal.md) 为准；测试须在真实 Windows 桌面会话运行。

## 7. 已知取舍与限制

- **页面构建必须在 `Application.start` 的回调里**；提前实例化控件会 `OSError -2147221164`（没有注册类）。`App` 构造阶段只能配置。
- **UI 线程是 STA**；跨线程访问控件会 `RPC_E_WRONG_THREAD`，库不做调度。
- **回调异常一律捕获并打印 traceback**（异常穿回原生层会让进程直接退出）；冒烟测试以空 stderr 为通过条件，回调需自行无异常。
- **可空 `IReference<Color>` 用 ctypes COM workaround**：见第 5 节；属库内实现细节，不应在页面中复制。
- **主题只在构造/启动时解析**：`@` 画刷、Gallery Hero 配色、标题栏按钮配色都不保证运行中实时跟随系统主题切换。
- **无虚拟化**：`ItemsRepeater` 一次性创建全部项目，`refresh()` 全量重建；`FlowLayout`、`VariedImageSizeLayout` 为 Python 近似实现。
- **Windows 10 无 Mica**：`_apply_backdrop` 静默跳过；主题资源与控件仍可用。`window_min_size` 依赖 `OverlappedPresenter`，不支持时被忽略。
- **库的覆盖面大于 Minimal 与 Gallery 的清单**：Minimal 是最小示例集（17 个脚本），Gallery 是 25 个官方控件条目（77 张卡片）；库还封装了第二批控件与窗口/标题栏/主题能力，由 `tests/smoke_library_*.py` 与相应 docs/agents 文档覆盖。不要把“未出现在 Gallery”误认为“库未实现”。
- 新增控件的最小成本通常是：在 `controls.py` 声明原生类型与内容挂载语义（必要时加专属适配）、在 `__init__.py` 导出、在 `AGENTS.md` 更新索引、补 `tests/` 验证并在 `docs/` 记录；不要生成 XAML，也不引入新的渲染层。
