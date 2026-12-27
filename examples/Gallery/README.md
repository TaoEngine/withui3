# WithUI3 Gallery

微软 [WinUI Gallery](https://github.com/microsoft/WinUI-Gallery) 的声明式 Python 版本，也是 [`withui3`](../../README.md) 库的真实集成样例。它用纯 Python 的 `with` 语法重建了 WinUI 3 控件库的浏览体验：原生 `TitleBar` 标题栏（内嵌 `AutoSuggestBox` 搜索框）、原生 `NavigationView` 侧栏、中文首页、实时交互的示例卡片，以及可展开查看的“源代码”折叠栏；窗口使用 `Backdrop.Mica` 与主题资源，跟随系统深浅主题。

- **声明式**：页面元素树全部由 `with` 块和关键字参数声明，不写 `.xaml` 文件。
- **原生控件**：标题栏、导航、搜索、按钮、列表、图片等都是原生 WinUI 3 控件，只是由 withui3 做了薄封装。
- **官方对齐**：分类、结构、文档链接、控件图标和首页主视觉来自 `microsoft/WinUI-Gallery` 的官方素材与元数据；**界面与示例说明为简体中文**，官方英文元数据仅作为内部来源与搜索别名，代码注释与文档使用中文。
- **原生标题栏与 Mica**：窗口标题栏使用原生 `TitleBar`（标题 `WinUI 3 控件库`、居中的搜索框、折叠/展开导航的汉堡按钮），配合 `App(..., scrollable=False, extends_content_into_title_bar=True)` 与 `Backdrop.Mica`；根容器 `CANVAS="transparent"` 让 Mica 从标题栏到正文透出。
- **跟随系统深浅主题**：`theme.py` 的界面颜色从固定浅色改为 `@ThemeBrushName` 主题资源（`SURFACE`、`BORDER`、`TEXT_*`、`ACCENT`、`ACCENT_FILL` 等），不再强制浅色主题；首页 Hero 的底色 `hero_background()`、图片透明度 `hero_image_opacity()` 与底部纵向渐隐 `hero_overlay()` 都按当前主题切换。
- **自适应布局**：窗口可自由调整大小（最小 640×500 DIP）；标题栏搜索框按宽度在 160–620 之间自适应居中，导航随宽度在展开侧栏/图标栏/最小形态间切换，内容区全 `Stretch` 填满 `NavigationView` 剩余空间（滚动条贴住窗口右缘、正文保留右留白），首页 Hero 分层铺满宽度，控件卡片网格与快捷入口随可用宽度自动改变列数。
- **可交互的真实示例**：每个示例都是实际运行的 Python 代码，点击预览卡底部的 `源代码 ▾` 折叠栏即可查看该示例函数的源码。

## 快速开始

环境要求：

- Windows 10 1809+ / Windows 11（Mica 需要支持它的 Windows 版本，如 Windows 11）
- Python 3.13+（见根目录 `pyproject.toml`）
- [uv](https://docs.astral.sh/uv/)
- Windows App Runtime（withui3 通过 `winrt-Microsoft.WindowsAppRuntime.Bootstrap` 自动引导，缺失时会弹出安装提示）

在工作区根目录执行：

```powershell
uv sync
uv run "examples\Gallery\Gallery.py"
```

窗口标题为 `WinUI 3 控件库`：标题栏由原生 `TitleBar` 集成到系统标题栏中（标题、搜索框与汉堡按钮都在标题栏里），窗口背景使用 `Backdrop.Mica`，默认打开首页（启动键 `home`）。初始窗口为 1460×840，最小窗口为 `MIN_WINDOW_SIZE = (640, 500)` DIP，可自由缩放；搜索框、导航、内容区、Hero 与卡片网格会随窗口宽度自适应。

### 预览单个页面

环境变量 `WITHUI3_GALLERY_START_PAGE` 决定启动时打开的页面；无法识别的值会回退到首页。启动键与 UniqueId 保持英文代码样式，界面中显示的是对应的中文标题。

| 取值 | 打开的内容 | 示例 |
| --- | --- | --- |
| `home` | 首页（默认） | `"home"` |
| `all` | 全部控件页 | `"all"` |
| 分类 UniqueId | 对应分类页 | `"Collections"`（集合）、`"BasicInput"`（基本输入） |
| 页面 UniqueId | 对应控件页 | `"Button"`（按钮）、`"ItemsRepeater"`（项重复器） |

分类 UniqueId 共 7 个：`BasicInput`（基本输入）、`Collections`（集合）、`Layout`（布局）、`Media`（媒体）、`MenusAndToolbars`（菜单和工具栏）、`Scrolling`（滚动）、`Text`（文本）。

```powershell
$env:WITHUI3_GALLERY_START_PAGE = "Button"
uv run "examples\Gallery\Gallery.py"
```

不需要时清除环境变量：

```powershell
Remove-Item Env:WITHUI3_GALLERY_START_PAGE
```

### 冒烟测试

四个脚本都需要能够创建窗口的 Windows 桌面会话，都在工作区根目录运行。前三个是 withui3 库层面的测试（不是 Gallery 页面），第四个针对 Gallery 本身：

```powershell
# 两批库能力/控件测试都需要先设置自动关窗时间，否则窗口会一直开着
$env:WITHUI3_SMOKE_EXIT_MS = "1800"

# 第一批库能力：Grid 行列与附加属性、非滚动 App、装饰型 StackPanel.children、NavigationView / AutoSuggestBox / InfoBar
uv run python tests\smoke_library_features.py

# 第二批库控件：ProgressBar、ProgressRing、InfoBadge、Expander、ListView / ListViewItem、MenuFlyoutSeparator
uv run python tests\smoke_library_controls.py

Remove-Item Env:WITHUI3_SMOKE_EXIT_MS

# 窗口与主题测试：原生 TitleBar、Mica、@ThemeBrushName 主题画刷、标题栏配色与最小窗口
$env:WITHUI3_SMOKE_EXIT_MS = "1600"
uv run python tests\smoke_library_window.py
Remove-Item Env:WITHUI3_SMOKE_EXIT_MS

# Gallery 冒烟：脚本内部会为子进程设置好冒烟环境变量
uv run python tests\smoke_gallery.py
```

- [`tests\smoke_library_features.py`](../../tests/smoke_library_features.py)（第一批库能力）：在真实窗口中验证 withui3 的新库能力——`Grid` 行列与附加属性、非滚动 `App`、装饰型 `StackPanel.children`、`NavigationView`、`AutoSuggestBox` 与 `InfoBar`。正常时 stdout 输出若干 `LIB:` 开头的检查结果、退出码为 0、stderr 为空。**必须设置 `WITHUI3_SMOKE_EXIT_MS`（例如 `"1800"`），窗口才会自动关闭。**
- [`tests\smoke_library_controls.py`](../../tests/smoke_library_controls.py)（第二批库控件）：在真实窗口中验证第二批库控件——`ProgressBar`、`ProgressRing`、`InfoBadge`、`Expander`、`ListView` / `ListViewItem` 与 `MenuFlyoutSeparator`。正常时 stdout 同时出现 `LIB2:` 开头的检查结果（`progress-bar`、`progress-ring`、`info-badge`、`expander`、`listview`、`menu`、`selected=Alpha`、`selected-wrapper=True` 等）和 `SMOKE: launched/activated/closed` 标记，退出码为 0、stderr 为空。脚本在页面构建完成后会用代码选中 `ListView` 第一项，以验证 `on_selection_changed` 回调和 `selected_item` 返回包装元素，**不需要** `WITHUI3_SMOKE_INTERACT`；同样需要先设置 `WITHUI3_SMOKE_EXIT_MS=1800` 才会自动关窗。
- [`tests\smoke_library_window.py`](../../tests/smoke_library_window.py)（窗口、Mica、主题画刷、标题栏配色与最小窗口）：在真实窗口中验证原生 `TitleBar`、`Backdrop.Mica`、`@ThemeBrushName` 主题资源画刷、标题栏按钮配色与最小窗口——页面用 `App(..., scrollable=False, extends_content_into_title_bar=True)` 启动，根 `Grid(rows=("Auto", "*"), background="transparent")` 第 0 行放 `TitleBar(title="WithUI3 标题栏")` 并在其中内嵌 `AutoSuggestBox`，正文使用 `@TextFillColorPrimaryBrush`、`@TextFillColorSecondaryBrush`、`@CardBackgroundFillColorDefaultBrush`、`@CardStrokeColorDefaultBrush` 等主题画刷；测试窗口设置 `app.window_min_size = (720, 520)`。正常时 stdout 出现 `LIB3: titlebar-built`、`LIB3: theme-brush-ok`、`LIB3: caption-colors-ok`、`LIB3: min-size-ok` 以及 `SMOKE: launched/activated/closed`，退出码为 0、stderr 为空（失败时会打印 `LIB3: caption-colors-missing`、`LIB3: min-size-missing` 或 `LIB3: window-missing`）。脚本在首帧后（650 ms 定时器）回读 `button_foreground_color`、`button_hover_background_color`（要求 alpha 为 24）以及 `OverlappedPresenter.preferred_minimum_width/height`（要求大于 0）来判定这两个新标记。**必须先把 `WITHUI3_SMOKE_EXIT_MS` 设为 `"1600"`（或其它毫秒数），窗口才会自动关闭。**
- [`tests\smoke_gallery.py`](../../tests/smoke_gallery.py)：先核对 `PAGE_SPECS` 与 catalog 的 25 个页面一一对应、每个构建函数都能导入，再逐个启动 `home`、`all`、7 个分类和 25 个控件页（共 34 个目标）。脚本为每个子进程设置 `WITHUI3_SMOKE_EXIT_MS=2200`、`WITHUI3_SMOKE_INTERACT=1` 和 `WITHUI3_GALLERY_START_PAGE`，并检查退出码、stderr 是否为空、`SMOKE: launched/activated/closed` 标记是否齐全，以及是否出现 `SMOKE: image[...] 0x0`（图片未解码即失败）。非 Windows 平台直接 `SKIP`。Gallery 冒烟不固定主题，直接按当前系统主题启动：当前系统为深色主题，这 34 次启动已在深色 Mica 下覆盖标题栏、导航、卡片与源码块（系统切到浅色时，同一脚本即覆盖浅色主题）。
- 需要手动冒烟单个页面时，可以自行设置 `WITHUI3_SMOKE_EXIT_MS`（自动关窗时间，毫秒）与 `WITHUI3_SMOKE_INTERACT=1`（用代码触发第一批交互控件），再配合 `WITHUI3_GALLERY_START_PAGE` 启动。

三个库测试只验证 withui3 库本身、新增控件与窗口/主题能力，**不会改变 Gallery 的页面清单**：Gallery 仍然是 25 个官方控件条目、77 张示例卡片。第一批中的 `Grid` 行列与附加属性、非滚动 `App`、`NavigationView`、`AutoSuggestBox`、`InfoBar` 已用于 Gallery 外壳和“网格”示例页；`smoke_library_window.py` 验证的 `TitleBar`、`Backdrop.Mica` 与 `@ThemeBrushName` 画刷已用于 Gallery 外壳（原生标题栏与 Mica 材质）和 `theme.py` 主题资源；第二批库控件（`ProgressBar`、`ProgressRing`、`InfoBadge`、`Expander`、`ListView` / `ListViewItem`、`MenuFlyoutSeparator`）尚未加入 Gallery，侧栏、分类页、“全部控件”页和搜索里都不会出现它们。冒烟脚本以初始 1460×840 窗口启动；窗口缩放、侧栏 Pane 折叠/展开以及窄/宽窗口下的自适应布局另行实机验证。

## 功能

- **原生 `TitleBar` 标题栏**：`build_topbar()` 保留原函数名，但实际构建的是原生 `TitleBar`（不再有独立顶部栏）：标题 `WinUI 3 控件库`；左侧汉堡按钮通过 `TitleBar` 的 `on_pane_toggle_requested` 切换 `NavigationView.is_pane_open`，用来折叠/展开侧栏；`AutoSuggestBox` 作为 `TitleBar` 的 `with` 子元素居中嵌在标题栏中（占位 `搜索控件和示例...`）。标题栏通过 `on_size_changed`（原生 `SizeChanged` 事件）监听宽度，按 `width = clamp(width - 420, 160, 620)` 把搜索框宽度限制在 160–620 并保持居中：宽窗口最多 620，窄窗口自动收缩，不再盖住汉堡按钮；标题过长时由原生 `TitleBar` 自行隐藏标题文字。窗口开启 `extends_content_into_title_bar=True`，withui3 会自动把页面里的 `TitleBar` 交给 `Window.SetTitleBar`。旧的自定义顶部栏（品牌图标、搜索框、`Python · withui3` 徽标）已移除。
- **原生 `NavigationView` 分类导航**：根网格第 1 行放置原生 `NavigationView`，使用 `pane_display_mode=NavigationViewPaneDisplayMode.Auto` 与 `compact_mode_threshold_width=600`——宽窗口展开为左侧栏，变窄时先收为图标栏，再窄时收为最小形态；官方默认阈值 641 会让 640 DIP 的最小窗口把导航完全藏起来，降到 600 后最小窗口仍保留一列可点击的图标栏（与官方窄窗口截图一致）。`NavigationView` 自身的面板切换按钮隐藏，由标题栏汉堡按钮切换 `is_pane_open`。它包含 `首页`、`全部控件`、`分类` 分组标题，以及 7 个中文分类项（基本输入、集合、布局、媒体、菜单和工具栏、滚动、文本）；每个分类项内嵌该分类已移植的控件页（显示中文标题）。`首页`、`全部控件` 与分类项带有 `FontIcon` 图标。选择导航项后，在同一窗口内重建内容区，不新开窗口。
- **`AutoSuggestBox` 搜索与建议**：标题栏中的搜索框提示为 `搜索控件和示例...`。输入时，在已移植的 25 个页面中按中文标题、中文简介/说明、UniqueId、中文分类名和标签做大小写不敏感的包含匹配；[`gallery/catalog.py`](gallery/catalog.py) 还把官方英文标题与英文副标题追加进 `tags` 作为搜索别名，所以输入 `Button`、`Slider`、`GridView`、`TextBox` 等英文名也能命中。最多显示 8 条建议（文字为页面中文标题），同时把内容区切换为“搜索结果”页。选中建议会打开对应控件页；按回车提交时优先精确匹配标题，否则打开第一个匹配项；清空输入会回到搜索前的页面；导航到其它页面时会清空搜索框与建议。
- **自适应布局**：窗口可自由调整大小（最小 640×500 DIP），侧栏折叠/展开或窗口变宽/变窄时界面自动重排（窗口缩放、Pane 折叠/展开与窄/宽窗口布局均已实机验证）。内容区的 `ScrollViewer` 使用 `horizontal_alignment=Stretch`、`vertical_alignment=Stretch` 与 `margin=(20, 8, 0, 8)`，没有固定宽高；右边距为 0 是为了让垂直滚动条（`AUTO`）贴住窗口右缘，内部 `content_host` 横向 `Stretch` 并设 `margin=(0, 0, 24, 0)` 保留正文右侧留白；侧栏形态变化或窗口缩放时，内容区都会自动填满 `NavigationView` 的剩余空间。首页 Hero 的 `Grid` 横向 `Stretch`、`height=300`、底色 `hero_background()`，图片以 `hero_image_opacity()`（深色 0.8、浅色 0.9）的透明度用 `Stretch.UNIFORM_TO_FILL` 铺满整个 Hero，其上叠放通栏 `Stretch` 的纵向渐隐 `hero_overlay()`，再上方是 `max_width=700`、左对齐的标题区；文字随可用宽度换行。`ui.control_grid` 默认 `min_item_width=274`、`min_item_height=150`，`ItemsRepeater` + `UniformGridLayout` 会随可用宽度自动改变列数（宽窗口约 4 列、窄窗口约 2 列、更窄时 1 列）；首页快捷入口 `min_item_width=265`，四张卡片随可用宽度自动换行（变窄时变 2 列等）。
- **首页**：Hero 主视觉（`Grid` 横向 `Stretch`、`height=300`、底色 `background=hero_background()`——深色主题纯色 `#020B20`，浅色主题 `#CED8E4`→`#D5DBE3` 纵向渐变；`assets/GalleryHeaderImage.png` 以 `Stretch.UNIFORM_TO_FILL` 铺满整个 Hero，`opacity=hero_image_opacity()`（深色 0.8、浅色 0.9）；图片上方、文字下方叠放通栏 `Stretch` 的 `hero_overlay()`：`start=(0.5, 0)`、`end=(0.5, 1)` 的纵向渐隐，0 到 0.72 透明、1.0 渐隐为底层背景色，由此消除透明 PNG 直接叠在 Mica 上时的撕裂色块；再上方是 `max_width=700`、左对齐的标题区，标题 `WinUI 3 控件库`、副标题“用 Python 声明式编写原生 WinUI 控件的交互式画廊。”与 `浏览控件` 按钮随可用宽度换行，点击按钮打开全部控件页；不再固定 1108 宽与图片 640 宽，窄/宽窗口都铺满）、4 个中文快捷入口（全部控件、基本输入、集合、布局；`min_item_width=265`，四张卡片随可用宽度自动换行）、`探索控件库` 分区、`最近访问`（本次会话访问过的控件页，最近的排在前面，最多 6 个；没有访问记录时不显示）、`最近添加或更新`（固定推荐：按钮、颜色选择器、项重复器、开关、网格视图、菜单浮出控件）以及页尾的原生 `InfoBar` 提示条（标题“官方结构，Python 实现”）。
- **分类页 / 全部控件 / 搜索结果**：分类页用中文分类标题与 `catalog.CATEGORY_DESCRIPTIONS` 中的中文说明作页头（`eyebrow` 为 `分类`），显示 `此分类有 N 个控件可在 Python 控件库中使用` 计数徽标和该分类的控件卡片网格；`全部控件` 页的标题为 `全部控件`（`eyebrow` 为 `控件库`），徽标为 `已移植 25 / 127 个官方条目到 withui3`，底部有原生 `InfoBar` 提示条（标题“逐步移植、原生控件、声明式编写”）；`搜索结果` 页标题为 `搜索结果`（`eyebrow` 为 `搜索`），说明为 `找到 N 个与“query”相关的结果`，命中时列出控件卡片，没有结果时显示“没有找到匹配的 Python 示例”空状态。计数徽标使用 `ACCENT_SOFT` 背景、`BORDER` 边框与 `TEXT_ON_ACCENT` 文字，随主题切换。三个页面的控件卡片都通过 `ui.control_grid` 渲染：默认 `min_item_width=274`、`min_item_height=150`，`ItemsRepeater` + `UniformGridLayout` 会随可用宽度自动改变列数（宽窗口约 4 列、窄窗口约 2 列、更窄时 1 列），Pane 折叠/展开或窗口缩放后自动重排。
- **控件页**：每页页头使用 `PAGE_LOOKUP[UniqueId]` 中的中文元数据：`eyebrow` 为中文分组标题，下面是中文标题、中文说明，以及官方 Docs 的第一条链接（按钮文字固定为 `Microsoft Learn 文档`）。正文是 2–4 张 `ExampleCard`，示例卡片的标题、说明与交互文字也全部为中文。
- **官方风格 `ExampleCard`**：示例标题与说明放在卡片上方；下面是主题预览卡（`SURFACE` 背景、`BORDER` 细边框、圆角——浅色主题下为浅色卡片，深色主题下为深色卡片），示例函数直接在其内部用 `with` 声明控件，预览内容可真实交互；预览卡底部是通栏的 `源代码 ▾` 折叠栏（`Subtle` 按钮，横向铺满、文字左对齐），点击后文案变为 `源代码 ▴` 并展开深色源码面板（固定 `CODE_BACKGROUND`/`CODE_TEXT`，Consolas、可选中复制，两种主题下都保持深底浅字），再次点击收起；源码由 `inspect.getsource` 从示例函数提取并去掉公共缩进，初始为折叠状态。
- **原生 `InfoBar` 提示条**：`ui.callout(title, description)` 直接创建原生 `InfoBar`（`severity=InfoBarSeverity.Informational`、`is_closable=False`、`is_open=True`、横向拉伸），不再是手写的 `StackPanel` 卡片。首页底部提示条标题为“官方结构，Python 实现”，说明导航、分类、控件元数据与图标素材来自微软 WinUI Gallery、示例用 Python 与 withui3 的声明式语法编写；“全部控件”页底部提示条标题为“逐步移植、原生控件、声明式编写”，说明示例都是普通 Python 的 `with` 声明式代码，并会随更多 WinUI 控件完成封装而扩充。
- **声明式 `Grid` API**：`网格` 示例页的三个示例（`行与列` / `跨列` / `跨行`）使用 withui3 的新 `Grid(rows=..., columns=..., row_spacing=..., column_spacing=...)` 声明行/列，并在子元素上直接写 `grid_row`、`grid_column`、`grid_row_span`、`grid_column_span` 附加属性；`rows`/`columns` 支持像素数字、`"*"`/`"2*"` 比例与 `"Auto"`，只在构造时转换为原生 `RowDefinitions`/`ColumnDefinitions`。Gallery 外壳也用同一套 API：`Grid(rows=("Auto", "*"), background=CANVAS)` 把 `TitleBar` 与 `NavigationView` 放入两行，没有手写原生行列定义的绕行。
- **每页多个示例**：25 个控件页每页 2–4 个示例，共 77 张示例卡片。

## 界面、Mica 与主题

### 原生标题栏与 Mica

- `run()` 用 `App(lambda: build_gallery(key), scrollable=False, extends_content_into_title_bar=True)` 启动，并设置 `app.window_backdrop = Backdrop.Mica`、`app.window_title = "WinUI 3 控件库"`、`app.window_size = WINDOW_SIZE`（初始窗口 1460×840，窗口可自由缩放）与 `app.window_min_size = MIN_WINDOW_SIZE`（最小窗口 640×500 DIP）。
- withui3 的 `_app.py` 会设置 `Window.extends_content_into_title_bar = True`；构建完页面后在页面元素里找到带 `_is_title_bar` 标记的 `TitleBar`，调用 `Window.SetTitleBar(...)` 把它集成为系统标题栏。开启该开关却没有 `TitleBar` 会抛出 `RuntimeError`。
- 标题栏按钮配色：`_apply_caption_theme(win)` 在 `Window.SetTitleBar` 与 `window.activate()` **之后**调用（系统会在设置标题栏和激活窗口时重置按钮颜色，过早设置会退回默认强调色）。它把系统标题栏高度选项设为 `TitleBarHeightOption.TALL`，并按当前深浅主题设置系统标题栏按钮的颜色——深色主题：白色前景 + `RGBA(24, 255, 255, 255)` 悬停背景；浅色主题：黑色前景 + `RGBA(24, 0, 0, 0)` 悬停背景（悬停前景与前景同色），两种主题的悬停背景 alpha 都是 24；系统不支持自定义标题栏按钮时保留默认外观。该配色在启动时按当前主题应用，运行中不保证自动换色。
- pywinrt 目前不能把 Python 的 `Color` 自动装箱为 `Windows.Foundation.IReference<Color>`，而标题栏按钮颜色只接受这个类型；withui3 因此在 `src/withui3/_titlebar.py` 中用 `ctypes` 构造最小的 `IReference<Color>` COM 引用，并直接调用 `IAppWindowTitleBar` 的稳定 vtable 槽位（前景 11、悬停背景 13、悬停前景 15）把颜色真实写入（`set_button_colors`），不只是改包装属性；写入结果已在 `tests/smoke_library_window.py` 中回读验证（`LIB3: caption-colors-ok`）。
- 最小窗口：`theme.py` 的 `MIN_WINDOW_SIZE = (640, 500)` 以 DIP 为单位；withui3 的 `_apply_window_min_size` 通过 `OverlappedPresenter.PreferredMinimumWidth` / `PreferredMinimumHeight` 设置，并按 `GetDpiForWindow` 的 DPI 缩放把 DIP 换算成物理像素（`int(DIP × dpi / 96)`），在 `window.activate()` 之后生效。实际拖到最小时窗口外框可能因系统边框略小，但窗口无法再缩小到约 640×500 DIP 以下；`App.window_min_size` 默认为 `None`（不限制）。
- 根元素 `Grid(rows=("Auto", "*"), background=CANVAS)` 的第 0 行是 `TitleBar`（标题 `WinUI 3 控件库`、居中 `AutoSuggestBox`、汉堡按钮），第 1 行是 `NavigationView`。汉堡按钮把 `NavigationView.is_pane_open` 取反，用于折叠/展开侧栏。
- 侧栏随窗口宽度自适应：`NavigationView` 使用 `pane_display_mode=NavigationViewPaneDisplayMode.Auto` 与 `compact_mode_threshold_width=600`——宽窗口展开为左侧栏，变窄时收为图标栏，再窄时收为最小形态；官方默认阈值 641 会让 640 DIP 的最小窗口把导航完全藏起来，降到 600 后最小窗口仍保留一列可点击的图标栏（与官方窄窗口截图一致）。
- 标题栏响应宽度变化：`build_topbar()` 给 `TitleBar` 绑定 `on_size_changed`（原生 `SizeChanged` 事件），`fit_search(width)` 把搜索框宽度设为 `max(160.0, min(620.0, width - 420.0))` 并保持 `horizontal_alignment=Center`（构造时先用初始窗口宽度 1460 算出 620）。宽窗口下搜索框最多 620，窄窗口下收缩到最小 160，为汉堡按钮、标题文字与右侧系统按钮留出空间，不再用固定 620 宽覆盖汉堡按钮；空间不足时原生 `TitleBar` 会自行隐藏标题文字。
- `CANVAS = "transparent"` 让根 Grid 保持透明，不会盖住 Mica（首页 Hero 不再用透明底板，而是由 `hero_background()` 绘制自己的底色）；Mica 与窗口一起跟随系统深浅主题（深色系统主题下为深色 Mica）。`Backdrop.Mica` 需要支持 Mica 的 Windows 版本（如 Windows 11）；在 Windows 10 等不支持的环境下，withui3 的 `_apply_backdrop` 会静默跳过背景材质，窗口与主题资源照常工作。
- 标题栏与 `NavigationView` 使用 WinUI 原生主题样式，正文卡片使用 `theme.py` 的主题资源（见下文）；因此深色 Mica 下标题栏与导航栏是深色主题外观、文字为浅色，正文卡片是深色半透明层。

### 主题资源（theme.py）

`gallery/theme.py` 已从固定的浅色十六进制配色改为 WinUI 主题资源名称：以 `@` 开头的字符串由 withui3 解析为当前主题的原生画刷（`Application.current.resources.lookup("ThemeBrushName")`），不会触发 withui3 对浅色十六进制背景的“强制浅色子主题”逻辑。Gallery 不再强制浅色主题，而是跟随系统深浅主题。

| 常量 | 主题资源 / 值 | 用途 |
| --- | --- | --- |
| `CANVAS` | `"transparent"` | 根 Grid（承载标题栏与 NavigationView）的底色，透出 Mica；首页 Hero 改用 `hero_background()` |
| `SURFACE` | `@CardBackgroundFillColorDefaultBrush` | 示例预览卡、快捷入口卡片、控件卡片等主卡片背景 |
| `SURFACE_ALT` | `@LayerFillColorDefaultBrush` | 次级卡片与层级底色（FlowLayout 卡片、GridView 名称卡、图像页演示框等） |
| `SIDEBAR_BACKGROUND` | `@LayerFillColorDefaultBrush` | 侧栏层背景常量（当前侧栏由 `NavigationView` 原生主题样式绘制，保留备用） |
| `BORDER` | `@CardStrokeColorDefaultBrush` | 卡片、按钮式卡片与计数徽标边框 |
| `DIVIDER` | `@DividerStrokeColorDefaultBrush` | 分隔线颜色常量（保留备用） |
| `TEXT_PRIMARY` / `TEXT_SECONDARY` / `TEXT_TERTIARY` | `@TextFillColorPrimaryBrush` / `@TextFillColorSecondaryBrush` / `@TextFillColorTertiaryBrush` | 标题与正文、说明文字、弱提示文字 |
| `ACCENT` | `@AccentTextFillColorPrimaryBrush` | 强调**文字**的前景色（页头 eyebrow、说明中的强调文字等；当前不用于大面积填充） |
| `ACCENT_FILL` | `@AccentFillColorDefaultBrush` | 实心强调色填充（条形、同心圆内圈、颜色预览块、网格表头等） |
| `ACCENT_SOFT` | `@AccentFillColorTertiaryBrush` | 淡强调背景（Hero 眉题胶囊、计数徽标、边框页淡强调块；其上的文字用 `TEXT_ON_ACCENT`） |
| `ACCENT_HOVER` | `@AccentFillColorSecondaryBrush` | 强调悬停色（保留备用） |
| `TEXT_ON_ACCENT` | `@TextOnAccentFillColorPrimaryBrush` | 放在 `ACCENT_FILL` / `ACCENT_SOFT` 等强调填充上的高对比文字 |
| `CODE_BACKGROUND` / `CODE_TEXT` | `#1F1F1F` / `#F2F2F2` | 源代码面板的固定深色配色（两种主题下都保持深底浅字） |

约定：**`ACCENT` 只用于文本/强调，实心强调色填充一律用 `ACCENT_FILL`**；在 `ACCENT_FILL` 或 `ACCENT_SOFT` 上放文字时使用主题资源 `@TextOnAccentFillColorPrimaryBrush`（`theme.py` 中导出为 `TEXT_ON_ACCENT`），保证浅色/深色主题下都是高对比文字。`ACCENT_SOFT` 只作淡强调背景（如计数徽标与 Hero 眉题胶囊）。

除颜色外，`theme.py` 只保留 `WINDOW_SIZE = (1460, 840)`（初始窗口尺寸，窗口可缩放）、`MIN_WINDOW_SIZE = (640, 500)`（最小窗口，DIP）与 `TOP_BAR_HEIGHT = 52` 等少量尺寸常量；原先用于固定布局的 `CONTENT_WIDTH`、`CONTENT_INNER_WIDTH`、`CONTENT_HEIGHT`、`CONTENT_GAP`、`ROOT_WIDTH`、`SIDEBAR_WIDTH` 已随自适应布局修复移除。

`hero_background()`、`hero_image_opacity()` 与 `hero_overlay()` 共同组成首页头图，均根据 `Application.current.requested_theme` 切换。`hero_background()` 返回 Hero Grid 的底色：深色主题纯色 `#020B20`，浅色主题 `#CED8E4`→`#D5DBE3` 的纵向渐变。`hero_image_opacity()` 给出头图图片的透明度：深色主题 `0.8`、浅色主题 `0.9`。`hero_overlay()` 是放在图片上方、文字下方的纵向渐隐（`start=(0.5, 0.0)`、`end=(0.5, 1.0)`）：0 到 0.72 透明，1.0 处渐隐为底层背景色（深色 `#020B20`、浅色 `#D5DBE3`）。这样头图不再以透明像素直接叠在 Mica 上，而是“底色 → 半透明图片 → 底部渐隐 → 文字”的分层，消除了透明 PNG 直接叠 Mica 时的撕裂色块；旧的“左侧横向淡蓝/深蓝渐变遮罩”已删除。Hero 的标题与文案继续使用 `TEXT_PRIMARY` / `TEXT_SECONDARY` / `ACCENT`，随主题变化；`gradient(stops, start, end)` 仍是通用的线性渐变工厂。

### 深色 Mica 下的可读性

- TitleBar、NavigationView、InfoBar、Button、Slider、RadioButtons 等原生控件使用 WinUI 自带主题样式，深浅主题下自动切换前景/背景。
- 正文卡片（`ui.example_card` 预览卡、首页快捷入口、`control_grid` 控件卡片、`empty_state` 等）使用 `SURFACE` / `SURFACE_ALT` 背景、`BORDER` 边框与 `TEXT_PRIMARY` / `TEXT_SECONDARY` 文字——深色主题下是深色半透明卡片 + 浅色文字，浅色主题下是浅色卡片 + 深色文字。
- 首页 Hero 采用“底色 → 半透明头图 → 纵向渐隐 → 文字”的分层：深色主题底色 `#020B20`、图片透明度 0.8，浅色主题底色 `#CED8E4`→`#D5DBE3` 纵向渐变、图片透明度 0.9；`hero_overlay()` 的底部渐隐融进底色，避免透明 PNG 直接叠 Mica 的撕裂色块。
- 源代码面板固定使用 `#1F1F1F` 背景与 `#F2F2F2` 文字（Consolas、可选中复制），在两种主题下都可读。
- 强调色：项重复器的条形与同心圆、颜色预览块已改用 `ACCENT_FILL`；网格页表头、边框页色块等实心强调色块也改用 `ACCENT_FILL`，其上的文字使用 `@TextOnAccentFillColorPrimaryBrush`；计数徽标与 Hero 眉题胶囊则用 `ACCENT_SOFT` 背景 + `TEXT_ON_ACCENT` 文字。
- 浅色 pastel 示例块（边框页的圆角卡片、网格页的单元格、堆栈面板页的小块、滚动视图页的彩色行等）保留浅色背景，但显式使用深色文字（`PASTEL_TEXT = "#1B1B1B"`，次要文字 `#5F5F5F`），不会出现“浅底白字”；这些浅色十六进制背景仍会被 withui3 自动设为 `Light` 子主题，块内的原生控件也随之保持浅色主题外观。图像页原先的固定浅色演示框已改用 `SURFACE_ALT` 主题资源。
- 集合页的条形/圆环轨道保留固定浅灰 `#E6E6E6`（无文字）；颜色色块按钮保留固定 `#RRGGBB` 色值与显式白字；FlipView 代码切换页保留固定深蓝背景与白字（20 px 大号文字）。
- Gallery 不再使用固定浅色画布：除上述刻意保留的 pastel 块、固定颜色按钮、源码面板等局部外，界面整体跟随系统浅色/深色主题。

## 当前覆盖范围

官方 `ControlInfoData.json` 共 19 个分组、127 个条目。Gallery 只展示其中已由 withui3 实现并写出 Python 示例的 **25 个**（`25 / 127`）。这 25 个条目分布在 7 个官方分组中，所以侧栏只显示这 7 个分类；其余 12 个分组和 102 个未移植条目不会出现在导航、分类页、全部控件页或搜索中。

**中文文案与元数据**：`assets/data/ControlInfoData.json` 保留官方英文原文；[`gallery/catalog.py`](gallery/catalog.py) 中的 `CATEGORY_TITLES_ZH`、`CATEGORY_DESCRIPTIONS` 为 7 个分类提供中文名称与说明，`PAGE_TEXT_ZH` 为已移植的 25 个条目提供（中文标题、一句话简介、控件页说明）。因此 `PAGE_LOOKUP[id].title`、`.subtitle`、`.description` 与 `.group_title` 都是中文，页头的文档按钮文字统一为 `Microsoft Learn 文档`；官方英文标题与英文副标题被追加进 `tags` 作为搜索别名。未在 `PAGE_TEXT_ZH` 中登记的其他官方条目会回退到 JSON 中的英文原文，但它们不会出现在 Gallery 中。

下表按侧栏顺序，用中文标题列出全部 25 个页面（反引号内为 UniqueId，括号内为该页的示例卡片数）：

| 分类（中文名 / UniqueId） | 已移植页面（中文标题 `UniqueId`（示例卡片数）） | 页数 | 卡片数 |
| --- | --- | ---: | ---: |
| 基本输入（`BasicInput`） | 按钮 `Button`（4）、下拉按钮 `DropDownButton`（3）、超链接按钮 `HyperlinkButton`（3）、重复按钮 `RepeatButton`（2）、切换按钮 `ToggleButton`（3）、拆分按钮 `SplitButton`（2）、切换拆分按钮 `ToggleSplitButton`（2）、复选框 `CheckBox`（3）、颜色选择器 `ColorPicker`（3）、下拉框 `ComboBox`（3）、单选按钮 `RadioButton`（3）、评分控件 `RatingControl`（3）、滑块 `Slider`（4）、开关 `ToggleSwitch`（3） | 14 | 41 |
| 集合（`Collections`） | 轮播视图 `FlipView`（3）、网格视图 `GridView`（3）、项重复器 `ItemsRepeater`（3） | 3 | 9 |
| 布局（`Layout`） | 边框 `Border`（3）、网格 `Grid`（3）、堆栈面板 `StackPanel`（4） | 3 | 10 |
| 媒体（`Media`） | 图像 `Image`（3） | 1 | 3 |
| 菜单和工具栏（`MenusAndToolbars`） | 菜单浮出控件 `MenuFlyout`（3） | 1 | 3 |
| 滚动（`Scrolling`） | 滚动视图 `ScrollViewer`（3） | 1 | 3 |
| 文本（`Text`） | 文本块 `TextBlock`（4）、文本框 `TextBox`（4） | 2 | 8 |
| **合计** | **25 个页面** | **25** | **77** |

说明：页面清单与顺序来自 [`gallery/catalog.py`](gallery/catalog.py) 的 `IMPLEMENTED_IDS`，中文标题、简介与说明来自 `PAGE_TEXT_ZH`；示例卡片数按各页面源码中 `ui.example_card(...)` 的实际调用统计，仍是每页 2–4 个、共 77 个。每个示例都可以直接在预览区里操作，点击预览卡底部的 `源代码 ▾` 即可展开对应源码。

## 架构

### 目录结构

```text
examples/Gallery/
├─ Gallery.py                         # 可执行入口
├─ README.md
├─ assets/
│  ├─ data/ControlInfoData.json       # 官方 Gallery 元数据（19 个分组、127 个条目，英文原文）
│  ├─ control_images/*.png            # 官方控件图标（25 张，对应 25 个已移植页面）
│  ├─ GalleryHeaderImage.png          # 首页 Hero 主视觉
│  └─ LICENSE-WinUI-Gallery.txt       # 官方素材的 MIT 许可
└─ gallery/
   ├─ __init__.py                     # 导出 run
   ├─ app.py                          # 原生 TitleBar（标题+自适应搜索框+汉堡按钮）、NavigationView、状态、页面分发与 run()
   ├─ catalog.py                      # 官方元数据 + PAGE_TEXT_ZH/中文分类文案、页面/分类清单与搜索
   ├─ theme.py                        # 主题资源与尺寸常量（含 MIN_WINDOW_SIZE）、Hero 底色/透明度/纵向渐隐与渐变工厂
   ├─ ui.py                           # page_header、example_card（源代码折叠栏）、InfoBar callout、control_grid（自适应）等
   ├─ views.py                        # 分类页、全部控件、搜索结果、占位页
   └─ pages/
      ├─ __init__.py                  # PAGE_SPECS 注册表与懒加载 get_page_builder()
      ├─ home.py                      # 中文首页（Hero 分层铺满、标题随宽度换行）
      ├─ basic_input/                 # 14 个基本输入控件页
      ├─ collections/                 # flip_view.py、grid_view.py、items_repeater.py
      ├─ layout/                      # border.py、grid.py、stack_panel.py
      ├─ media/                       # image.py
      ├─ menus/                       # menu_flyout.py
      ├─ scrolling/                   # scroll_viewer.py
      └─ text/                        # text_block.py、text_box.py
```

配套的 withui3 库源码（仓库 `src/withui3/`）：

```text
src/withui3/
├─ _app.py       # 窗口生命周期、Mica、TitleBar 集成、标题栏配色与最小窗口（OverlappedPresenter）
└─ _titlebar.py  # 用 ctypes 写 IReference<Color>，直接调用 IAppWindowTitleBar vtable 槽位设置标题栏按钮颜色
```

相关测试（位于仓库 `tests/`）：`tests/smoke_gallery.py`、`tests/smoke_library_features.py`（第一批库能力）、`tests/smoke_library_controls.py`（第二批库控件）、`tests/smoke_library_window.py`（TitleBar / Mica / 主题画刷 / 标题栏配色 / 最小窗口）。示例用到的三张本地电台图位于 Gallery 自己的 `assets/radio/`。

### 启动与渲染流程

1. [`Gallery.py`](Gallery.py) 把仓库根目录插入 `sys.path`，再调用 `examples.Gallery.gallery.run()`。
2. [`gallery/app.py`](gallery/app.py) 的 `run()` 读取 `WITHUI3_GALLERY_START_PAGE`（默认 `home`），创建 `App(lambda: build_gallery(key), scrollable=False, extends_content_into_title_bar=True)`，设置 `Backdrop.Mica`、窗口标题 `WinUI 3 控件库`、初始窗口尺寸 `WINDOW_SIZE = (1460, 840)` 与最小窗口 `MIN_WINDOW_SIZE = (640, 500)`（DIP；窗口可自由缩放，但不会小于最小尺寸）。withui3 会开启 `Window.extends_content_into_title_bar`，并在页面构建后自动查找 `TitleBar`、调用 `Window.SetTitleBar`，随后在 `window.activate()` 之后应用标题栏配色与最小窗口；Gallery 自己管理内容区的 `ScrollViewer`（全 `Stretch`、无固定宽高），所以关闭了 withui3 默认的外层滚动容器。
3. `build_gallery()` 建立 `GalleryState` 和 `Grid(rows=("Auto", "*"), background=CANVAS)`：第 0 行是由 `build_topbar()` 构建的原生 `TitleBar`（标题 `WinUI 3 控件库` + 居中 `AutoSuggestBox` 搜索框 + 汉堡按钮；搜索框宽度随标题栏宽度在 160–620 间自适应），`NavigationView` 通过 `grid_row=1` 放在第 1 行（`pane_display_mode=Auto`、`compact_mode_threshold_width=600`，宽窗口展开侧栏，变窄时依次收为图标栏与最小形态）。`NavigationView` 承载 `首页`、`全部控件`、`分类` 分组标题、7 个中文分类项（每个分类项内嵌其控件页），以及作为内容区的 `ScrollViewer`（`horizontal_alignment=Stretch`、`vertical_alignment=Stretch`、`margin=(20, 8, 0, 8)`，无固定宽高；右边距为 0 让垂直滚动条贴住窗口右缘）→ `StackPanel`（`content_host`，横向 `Stretch`，`spacing=22`，`margin=(0, 0, 24, 0)` 保留正文右留白）。侧栏折叠/展开或窗口变宽/变窄时，内容区自动填满 `NavigationView` 的剩余空间。
4. `state.start()` 校验初始 key、选中对应导航项，随后 `render()` 清空 `content_host` 并重建当前页面：`home` → `build_home`；`all` → `views.build_all_controls_page`；分类 → `views.build_category_page`；控件页 → `get_page_builder(key)(self.navigate)`；已登记但模块缺失时显示占位页（“这个页面还在移植中”）。每次渲染后内容区滚动位置归零。
5. 每个控件页的构建函数先取 `page = PAGE_LOOKUP["<UniqueId>"]`（此时 `page.title`、`page.description`、`page.group_title` 已是中文），再用 `ui.page_header(page.title, page.description, eyebrow=page.group_title, docs=page.docs)` 和若干 `ui.example_card(...)` 组装页面。示例函数被调用时直接在当前 `with` 上下文（卡片预览区）里声明控件，运行的就是页面模块里的 Python 源码。

### 模块职责

| 文件 | 职责 |
| --- | --- |
| `Gallery.py` | 可执行入口：准备 `sys.path` 并调用 `gallery.run()`。 |
| `gallery/__init__.py` | 只导出 `run`。 |
| `gallery/app.py` | `GalleryState`（当前 key、搜索词、最近访问、导航项、同步标志）；`build_topbar()` 实际构建原生 `TitleBar`（标题 `WinUI 3 控件库`、汉堡按钮切换 `NavigationView.is_pane_open`、内嵌居中 `AutoSuggestBox` 占位 `搜索控件和示例...`，并通过 `on_size_changed` 把搜索框宽度限制在 160–620）；`NavigationView`（`pane_display_mode=Auto`、`compact_mode_threshold_width=600`；`首页`、`全部控件`、`分类` 与中文分类/页面项）；内容区（`ScrollViewer` 全 `Stretch`、`margin=(20, 8, 0, 8)`，让滚动条贴右；`content_host` 横向 `Stretch`、`margin=(0, 0, 24, 0)`，自动填满剩余空间）；页面分发 `_build_current()`；`run()`（`App(..., scrollable=False, extends_content_into_title_bar=True)`、`Backdrop.Mica`、窗口标题 `WinUI 3 控件库`、初始窗口 1460×840、最小窗口 640×500 DIP）。 |
| `gallery/catalog.py` | 解析保留英文原文的 `ControlInfoData.json`；用 `PAGE_TEXT_ZH`、`CATEGORY_TITLES_ZH`、`CATEGORY_DESCRIPTIONS` 提供中文展示文案；定义 `DocLink`、`PageInfo`、`CategoryInfo`；维护 `SIDEBAR_CATEGORY_IDS`、`IMPLEMENTED_IDS`、`CATEGORY_GLYPHS`、`CATEGORY_ICONS`；把官方英文标题与英文副标题追加进 `tags` 作为搜索别名；导出 `ALL_PAGES`、`PAGE_LOOKUP`、`CATEGORIES`、`CATEGORY_LOOKUP`、`OFFICIAL_ITEM_COUNT`；提供 `find_pages()` 搜索。 |
| `gallery/theme.py` | 路径常量（`GALLERY_ROOT`、`ASSETS_DIR`、`CONTROL_IMAGES_DIR`、`HERO_IMAGE`）、尺寸常量（`WINDOW_SIZE=(1460, 840)`、`MIN_WINDOW_SIZE=(640, 500)`、`TOP_BAR_HEIGHT`；原先固定内容布局用的 `CONTENT_*`、`ROOT_WIDTH`、`SIDEBAR_WIDTH` 已随自适应布局移除）、`@ThemeBrushName` 主题资源常量（`CANVAS="transparent"`、`SURFACE`、`SURFACE_ALT`、`BORDER`、`TEXT_*`、`ACCENT` / `ACCENT_FILL` / `ACCENT_SOFT` / `TEXT_ON_ACCENT` 等）、固定深色的代码块配色（`CODE_BACKGROUND` / `CODE_TEXT`），以及 `gradient()` 与按 `Application.current.requested_theme` 切换的 `hero_background()`、`hero_image_opacity()`、纵向渐隐 `hero_overlay()`。 |
| `gallery/ui.py` | 复用界面组件：`page_header`（含 `Microsoft Learn 文档` 链接）、`section_header`、`example_card`（标题/说明在预览卡上方，主题预览卡底部是通栏 `源代码 ▾/▴` 折叠栏，源码面板固定深色）、`callout`（原生 `InfoBar`，`InfoBarSeverity.Informational`）、`empty_state`、`control_grid`（`ItemsRepeater` + `UniformGridLayout`，默认 `min_item_width=274`、`min_item_height=150`，列数随可用宽度自动变化；卡片带图标、中文标题、中文简介）；颜色均取自 `theme.py` 主题资源。 |
| `gallery/views.py` | 中文分类页、全部控件页（`已移植 25 / 127 个官方条目到 withui3` 徽标 + `InfoBar` 提示条）、搜索结果页（`搜索结果` 标题、空状态“没有找到匹配的 Python 示例”）和占位页；计数徽标用 `ACCENT_SOFT` 背景 + `BORDER` 边框 + `TEXT_ON_ACCENT` 文字。 |
| `gallery/pages/__init__.py` | `PAGE_SPECS`：控件 UniqueId →（相对模块路径，构建函数名）；`get_page_builder()` 按需懒加载页面模块，模块缺失时返回 `None`。 |
| `gallery/pages/home.py` | 中文首页：Hero（`Grid` 横向 `Stretch`、高 300、底色 `hero_background()`，图片 `Stretch.UNIFORM_TO_FILL` 铺满且 `opacity=hero_image_opacity()`（深色 0.8 / 浅色 0.9），其上通栏 `Stretch` 的纵向渐隐 `hero_overlay()`，标题区 `max_width=700` 左对齐，`WinUI 3 控件库`、`浏览控件`）、4 个中文快捷入口（`min_item_width=265` 自动换行；`SURFACE`/`BORDER`）、`探索控件库` / `最近访问` / `最近添加或更新` 分区与 `ui.callout`（原生 `InfoBar`）提示条。 |
| `gallery/pages/<分类>/*.py` | 25 个控件页（中文标题与中文说明）。每个模块由若干顶层示例函数（函数内用 `with` 声明 UI，界面文案与卡片说明为中文）和一个 `build_xxx_page(navigate=None)` 构建函数组成；示例颜色使用 `theme.py` 主题资源，或按“浅色 pastel 配显式深色文字 / 强调色块用 `ACCENT_FILL`”的规则保证深浅主题下的对比度。 |

### 新增一个官方控件页

1. 先确认 withui3 已经封装该控件及其用到的布局/枚举（在 `src/withui3` 中实现），页面里只使用 withui3 导出的对象，不直接实例化裸 WinRT 控件。
2. 在 `gallery/pages/<分类包>/` 下新建模块（例如 `gallery/pages/basic_input/button.py`）：写若干顶层示例函数（每个函数内用 `with` 声明 UI；函数 docstring 与注释中文，**界面文案、卡片标题和卡片说明也写中文**），再写 `build_<name>_page(navigate=None)`，用 `PAGE_LOOKUP["<UniqueId>"]` 的中文元数据调用 `ui.page_header`，并用 `ui.example_card` 展示 2–4 个真实可交互的示例。
3. 在 [`gallery/catalog.py`](gallery/catalog.py) 的 `PAGE_TEXT_ZH` 中为该 UniqueId 增加 `(中文标题, 一句话简介, 控件页说明)`；`_load()` 会用它填充 `PageInfo.title`、`subtitle`、`description`，`group_title` 则由 `CATEGORY_TITLES_ZH` 提供。缺省时会回退到 `ControlInfoData.json` 的官方英文，但中文控件库应当补上这三段中文。
4. 如果新增的是新分类，还要把该分类的 UniqueId 加入 `SIDEBAR_CATEGORY_IDS`（否则不会出现在侧栏和分类页中），并补 `CATEGORY_TITLES_ZH`（中文分类名）与 `CATEGORY_DESCRIPTIONS`（中文分类说明）；`CATEGORY_GLYPHS`（`FontIcon` 字形）与 `CATEGORY_ICONS`（字符图标）缺省有回退值，但建议一并补齐。
5. 在 [`gallery/catalog.py`](gallery/catalog.py) 的 `IMPLEMENTED_IDS` 中追加该 UniqueId，`ALL_PAGES`、`PAGE_LOOKUP`、`CATEGORIES`、`CATEGORY_LOOKUP` 都会自动更新（`OFFICIAL_ITEM_COUNT` 始终是官方 JSON 的总条目数 127）。前提是 `assets/data/ControlInfoData.json` 中已有该官方条目（含标签、Docs、`ImagePath` 等），且 `assets/control_images/` 下存在对应图标文件——`PageInfo.image_file` 直接按 `ImagePath` 的文件名拼接，缺图会在渲染控件卡片时出错。官方英文标题与副标题会自动追加进 `tags`，无需另外维护英文搜索别名。
6. 在 [`gallery/pages/__init__.py`](gallery/pages/__init__.py) 的 `PAGE_SPECS` 中登记 `"<UniqueId>": (".<分类包>.<模块名>", "build_<name>_page")`。之后侧栏导航项（中文标题）、分类页、全部控件页、搜索建议与搜索结果、各处计数徽标都会自动包含这个页面（分类顺序由 `SIDEBAR_CATEGORY_IDS` 决定）。
7. 如需调整首页展示位，再改 `gallery/pages/home.py` 中的 `QUICK_LINKS`、`FEATURED_IDS`（它们是硬编码的推荐位，标题与说明文案也在 `QUICK_LINKS` 里，需要写成中文）。
8. 用 `uv run python tests\smoke_gallery.py` 验证：它会检查 `PAGE_SPECS` 与 catalog 是否一致、构建函数是否可导入，并逐个启动全部页面。

**配色提示**：示例中的颜色优先用 `theme.py` 的主题资源——正文用 `TEXT_PRIMARY` / `TEXT_SECONDARY`，卡片用 `SURFACE` / `SURFACE_ALT` 配 `BORDER`；`ACCENT` 只用于文字/强调，**实心强调色块用 `ACCENT_FILL`**，其上的文字以及 `ACCENT_SOFT` 等强调填充上的文字都用 `theme.py` 导出的 `TEXT_ON_ACCENT`（`@TextOnAccentFillColorPrimaryBrush`）；浅色 pastel 背景必须配显式深色文字（如 `#1B1B1B`），避免深色主题下出现浅底白字。

## 资产与许可

- **官方素材（MIT）**：`assets/` 下的 `assets/data/ControlInfoData.json`、`assets/control_images/*.png` 和 `assets/GalleryHeaderImage.png` 来自 [microsoft/WinUI-Gallery](https://github.com/microsoft/WinUI-Gallery)，采用 MIT License（Copyright (c) Microsoft Corporation）。许可全文已随素材放在 [`assets/LICENSE-WinUI-Gallery.txt`](assets/LICENSE-WinUI-Gallery.txt)。
  - `ControlInfoData.json`：官方导航与控件元数据（19 个分组、127 个条目，保留英文原文）。Gallery 读取其中的标签、Docs、`ImagePath` 与分组结构；展示用的中文标题、简介与说明在 `catalog.py` 的 `PAGE_TEXT_ZH` / `CATEGORY_TITLES_ZH` / `CATEGORY_DESCRIPTIONS` 中维护，不改动官方 JSON，并且只展示 `IMPLEMENTED_IDS` 中的 25 个。
  - `control_images/*.png`：25 张官方控件图标，与 25 个已移植页面一一对应（其中项重复器 `ItemsRepeater` 的官方 `ImagePath` 是 `ListView.png`）。它们用于首页快捷入口、首页推荐位，以及分类页、全部控件页、搜索结果页的控件卡片。
  - `GalleryHeaderImage.png`：首页 Hero 的主视觉图。
- **`assets/radio/` 三张电台图**：`安徽交通广播.jpg`、`安徽生活广播.jpg`、`安徽音乐广播.jpg` 沿用仓库既有素材，不是本次从官方 Gallery 拷贝的内容。FlipView、GridView、Image 等页面通过 `Path(__file__).resolve().parents[3] / "assets" / "radio"` 在本地读取它们，**不联网下载**。图片随 Gallery 自身保存；Minimal 的 `flip_view.py` / `grid_view.py` 也各自带一份 `assets/` 副本，两个示例都能独立运行。Gallery 的示例图片全部来自本地文件；只有手动点击页头 `Microsoft Learn 文档` 链接时，才会交给系统浏览器打开官方文档。

## 已知限制

- **未移植的官方页面不显示**：只有加入 `IMPLEMENTED_IDS` 且登记到 `PAGE_SPECS` 的 25 个条目会出现在导航、分类页、全部控件页与搜索中；其余 102 个官方条目（以及 12 个没有任何已移植页面的官方分组）完全不可见。`views.build_missing_page` 的占位页只用于“已登记但模块缺失/无法导入”的开发中情形。第二批库控件（`ProgressBar`、`ProgressRing`、`InfoBadge`、`Expander`、`ListView` / `ListViewItem`、`MenuFlyoutSeparator`）目前只在 `tests/smoke_library_controls.py` 与库文档中覆盖，尚未加入 Gallery 的导航或页面清单——Gallery 仍是 25 个官方控件条目、77 张示例卡片。
- **需要 Windows 与 withui3 环境**：依赖 Windows 10 1809+ / Windows 11、Python 3.13+、uv 与 Windows App Runtime；非 Windows 平台无法运行，`smoke_gallery.py` 会直接 `SKIP`。`Backdrop.Mica` 只在支持 Mica 的系统（如 Windows 11）上呈现；Windows 10 等不支持的环境里 withui3 会静默跳过背景材质，控件与主题资源照常工作。与 withui3 的其它用法一样，控件必须在 `App.run()` 触发的页面回调里创建，模块导入阶段只能 import。
- **主题画刷与头图的解析时机**：`theme.py` 的 `@ThemeBrushName` 画刷在控件构造时由 withui3 通过 `Application.current.resources.lookup(...)` 解析为当前主题的原生画刷；`hero_background()`、`hero_image_opacity()`、`hero_overlay()` 在页面构建时读取 `Application.current.requested_theme`，标题栏按钮配色（`_apply_caption_theme`）在启动时按当前主题写入。因此 Gallery 启动时会跟随系统当时的深浅主题；**运行期间实时切换系统主题，不保证已经创建的控件（包括首页头图与标题栏按钮）会立即换色**（重新打开 Gallery 最稳妥）。另外，显式浅色十六进制 `background` 的块仍会被 withui3 自动切到 `Light` 子主题（`@` 主题资源不触发这一逻辑），这是保证浅色 pastel 块内控件可读的既定行为。
- **搜索只覆盖已移植条目**：`find_pages()` 只在 25 个 `PageInfo` 的中文标题、中文简介、中文说明、UniqueId、中文分类名和标签上做大小写不敏感的包含匹配；标签中额外包含官方英文标题与英文副标题，因此英文控件名也能命中。它不搜索 127 个官方全量条目，也不搜索示例源码；建议列表最多 8 条，建议文字为页面中文标题。
- **代码示例来自 Python 函数源码**：`example_card` 通过 `inspect.getsource(example_function)` 提取源码（含函数内部嵌套的函数与数据），因此代码面板里**不包含**模块顶部的 `import`、模块级常量和辅助函数；需要完整上下文时请直接查看对应页面模块。若运行环境没有保留 `.py` 源文件，代码面板会显示中文占位提示。
- **与 withui3 当前能力相关的限制**：`ItemsRepeater` 是 Python 侧实现，不会虚拟化/回收项目，修改 `items`、`layout` 或 `item_template` 后需要调用 `refresh()` 重建全部项目；`FlowLayout`、`VariedImageSizeLayout` 是 Python 侧近似实现，不等同于官方 Gallery 的自定义虚拟化布局。示例因此用较小的数据量演示自动换行等行为。
- **会话状态**：`最近访问` 只记录本次窗口会话中访问过的控件页（最多 6 个，不含分类），关闭窗口后清空；首页的 `最近添加或更新` 是固定推荐列表。
- **冒烟测试需要真实桌面会话**：`tests/smoke_gallery.py` 会启动 34 个真实窗口，耗时取决于机器；`tests/smoke_library_features.py`、`tests/smoke_library_controls.py` 与 `tests/smoke_library_window.py` 都需要手动设置 `WITHUI3_SMOKE_EXIT_MS`（分别建议 `"1800"`、`"1800"`、`"1600"`）才会自动关窗。
