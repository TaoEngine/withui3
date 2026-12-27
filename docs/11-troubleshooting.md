# 11 · 排错与已知限制

## 本章目标

遇到窗口不出现、示例秒退、标题栏颜色不对、图片显示空白、冒烟测试失败时，
先在症状里找到对应条目，再按“原因 / 处理”排查。每条都只针对当前实现。

## 1. 环境与启动

### `RuntimeError: withui3 只支持 Windows`

库依赖 pywinrt/WinUI 3，只在 Windows 上运行。请确认在 Windows 的 PowerShell
或终端中执行，并使用项目虚拟环境：

```powershell
uv sync
.venv\Scripts\python.exe -B -c "import withui3; print(withui3.__version__)"
```

要求 Python ≥ 3.13（见 [`pyproject.toml`](../pyproject.toml)）。

### 窗口一闪而过 / 没有停住

检查环境变量 `WITHUI3_SMOKE_EXIT_MS` 是否还在当前终端里：

```powershell
Remove-Item Env:\WITHUI3_SMOKE_EXIT_MS -ErrorAction SilentlyContinue
Remove-Item Env:\WITHUI3_SMOKE_INTERACT -ErrorAction SilentlyContinue
```

测试脚本会自动设置它们来定时关窗；手动看窗口时应清掉。

### 页面没有创建任何元素

`App(page)` 的 `page` 必须至少创建一个顶层控件。只定义函数、不构造控件会报错。
页面里用普通函数构建子树也没问题；函数本身不会自动成为父元素。

## 2. 页面、`with` 与事件

### 控件“写出来了”却没有挂到布局里

控件只有**构造时**处于 `with` 块中，或作为 `content` 子元素构造，才会进入元素树。
在 `with` 外先创建再引用变量并不会自动挂载。把构造语句放回 `with` 内，或使用
`children.append(...)`/重建内容。

### 回调没有执行，或 stderr 出现 Traceback

- `on_<事件名>` 只有在原生对象确实存在 `add_<事件名>` 时才会被当成事件；
  名字写错通常会被当成普通属性，或在设置属性时失败。先用原生类验证事件名。
- 回调里的异常会被 withui3 捕获并 `traceback.print_exc()`，**不会**传回 WinUI，
  以避免进程直接退出。因此界面可能正常而 stderr 有报错；冒烟测试把非空 stderr
  视为失败。先修复回调里的异常。
- 事件在初始关键字属性设置前绑定，所以 `is_checked=True` 之类的初始值也可能触发
  回调；初始化期间要避免写出不期望的 UI 更新。

### 在后台线程更新控件报错

UI 对象在 STA 线程上创建；pywinrt 对象不能随便跨线程访问。不要在线程/定时器里
直接改控件。当前 `App` 没有提供 Python 侧线程调度器；把更新放回 UI 线程是使用者的
责任。

## 3. 布局与滚动

### 内容没有铺满窗口 / 右侧或底部出现大片空白

检查根元素是否被固定宽高限制；固定尺寸会阻止自适应。让内容使用 `Stretch` / `*` 轨道，
并查看 [布局与响应式](03-layout-and-repeaters.md)。如果使用了 `App(scrollable=False)`，
滚动容器要由页面自己提供（Gallery 的做法）。

### `StackPanel` 带边框后 `padding` 的落点变了

WinUI 3 原生 `StackPanel` 支持 `padding`、`background`、边框与圆角；但 withui3 在传入
`border_brush` / `border_thickness` / `corner_radius` 时，仍会把原生根换成外层
`Border` + 内层 `StackPanel`，此时 `padding` 落在外层 `Border` 上，`orientation` /
`spacing` 作用在内层。只写 `background` / `padding` 时不包装，直接走原生 `StackPanel`。
若需要精确控制边框层，直接显式写 `with Border(...): with StackPanel(...):`，见
[颜色、主题与样式](05-colors-theme-and-styles.md)。

### `ItemsRepeater` 内容很多时变慢

当前 `ItemsRepeater` 是 Python 侧实现，刷新时会重建所有项，没有虚拟化。
数据量大时优先用 `ListView` / `GridView`；`ItemsRepeater` 适合小规模卡片网格。
模板函数里创建的元素应放进模板函数自己的 `with` 结构，刷新后需要重新获取元素引用。

### 窗口无法缩小到某个尺寸以下

这是 `App.window_min_size` 的预期行为；Gallery 设为 640×500 DIP。库通过
`OverlappedPresenter.PreferredMinimumWidth/Height` 设置，实际外框可能因系统边框
略小于该值。只能在 `app.run()` 之前设置 `window_min_size`。若不需要限制，设为 `None`。

## 4. 主题、Mica 与标题栏

### Mica 看不到

- Mica 需要支持的系统（Windows 11）；Windows 10 上库会静默忽略背景设置。
- 根元素必须透明或使用 `@ThemeBrushName` 主题资源画刷；不透明的白色/深色背景会
  盖住材质。使用 `App(page, scrollable=False, extends_content_into_title_bar=True)` +
  `Backdrop.Mica`，页面根 `Grid(background="transparent")`。
- Mica 设置要在 `app.run()` 前赋给 `app.window_backdrop`。

### 动态切换系统主题后界面没变

`@ThemeBrushName` 画刷和标题栏配色在控件构建/启动时解析并写入，运行期间切换主题
不保证已有控件和标题栏立即更新。重新打开窗口最稳妥。标题栏配色只在启动时按当前
主题设置。

### 标题栏没有出现 / `没有 TitleBar` 的 RuntimeError

开启 `extends_content_into_title_bar=True` 时，页面中必须有一个 `withui3.TitleBar`。
库会查找页面中的 `TitleBar` 并调用 `Window.SetTitleBar`。`TitleBar` 没有位置参数，
标题写成 `title="..."`；搜索框等用 `with TitleBar(...): AutoSuggestBox(...)` 放进它的
`content`。见 [窗口、标题栏与应用](07-windows-titlebar-and-app.md)。

### 标题栏按钮悬停仍是系统强调色 / 颜色没写入

这是旧版本的问题，目前库用 [`_titlebar.py`](../src/withui3/_titlebar.py) 的
`IReference<Color>` 写入按钮前景/悬停背景，并在 `SetTitleBar` 与 `activate()` 之后调用
`_apply_caption_theme`。启动后应回读为：

- 深色主题：前景白色、悬停背景 `RGBA(24, 255, 255, 255)`；
- 浅色主题：前景黑色、悬停背景 `RGBA(24, 0, 0, 0)`。

如果仍异常，先确认 `app.extends_content_into_title_bar = True`，并查看
`tests/smoke_library_window.py` 的 `LIB3: caption-colors-ok` 标记。不要绕过库直接改
标题栏颜色属性；pywinrt 对可空 `Color` 有装箱限制，内部已处理。

### `@` 主题资源找不到

`@ThemeBrushName` 在控件构造时通过 `Application.current.resources.lookup` 解析；
它必须在 WinUI 应用启动后的页面构建阶段使用，不能在模块导入阶段或没有
`Application` 的纯 Python 脚本里使用。键名要写主题资源的完整名称。

## 5. 图片与 FlipView

### `FileNotFoundError: 图片不存在`

`Image(source="相对路径")` 以**当前工作目录**解析本地路径，不是以 `.py` 文件所在目录
解析。测试/运行时请从项目根启动，或像 Gallery/Minimal 那样用
`Path(__file__).resolve()` 构造绝对路径。见 [图片与资源](08-images-and-assets.md)。

### 图片文件存在，但显示空白（冒烟输出 `0x0`）

本地路径会转成 `file:///` URI；库保留原始 Unicode，不做百分号编码。如果路径里含
中文，不要自己编码成 `%E5%AE%89...`，否则 Windows App SDK 会加载失败。冒烟脚本把
`SMOKE: image[i] 0x0` 判为失败。

### FlipView 垂直方向崩溃 / 大图不缩放

原生 `FlipView` 没有 `Orientation` 属性；库把 `items_panel` 换成普通 `StackPanel`
实现垂直方向，并设置项容器的内容对齐为 Stretch。不要为了让方向生效而把
`items_panel` 改成 `ItemsStackPanel`；实测会导致首帧崩溃。图片应按容器尺寸缩放。

## 6. 测试与 Minimal

### 只跑单个文件冒烟

手动设置：

```powershell
$env:WITHUI3_SMOKE_EXIT_MS = "900"
$env:WITHUI3_SMOKE_INTERACT = "1"
.venv\Scripts\python.exe -B "examples\Minimal\basic_input\button.py"
```

正常应看到 `SMOKE: launched/activated/closed`，退出码 0、stderr 为空。

### Minimal 与 Gallery 的职责分不清

- [`examples/Minimal`](../examples/Minimal/README.md)：Agent 发烟与语法基准；
  Python 文件不写注释、不写 docstring，保持最小。
- [`examples/Gallery`](../examples/Gallery/README.md)：仿微软 Gallery 的完整演示；
  中文界面、详细注释、主题资源、响应式布局。
- 修改库后先跑 Minimal，再跑 Gallery；命令和测试列表见
  [测试与 Minimal](09-testing-and-minimal.md) 与 [`tests/README.md`](../tests/README.md)。

### 约定检查失败

[`tests/check_conventions.py`](../tests/check_conventions.py) 会检查：
`examples` 顶层必须只有 `Minimal` 与 `Gallery`；Minimal 的 Python 文件不得有注释或
docstring；`src/withui3` 的每个 `.py` 文件都必须在根 `AGENTS.md` 中被点名。
不要绕过检查，按提示修正结构或索引。

## 7. 其它已知限制

- 库不生成 XAML、不维护渲染层；所有控件和属性最终都是 pywinrt/WinUI 原生对象。
- `ItemsRepeater` 无虚拟化/回收；`FlipView` 的项容器默认按内容布局。
- 窗口最小尺寸和标题栏按钮配色只支持 Overlapped 窗口/支持的 Windows 版本；
  不支持时相应设置会保守降级。
- 标题栏配色在启动时按当前主题写入，不承诺实时换色；`@` 主题画刷同样是构造时解析。

## 下一步

- 回到 [文档首页](README.md)
- [测试与 Minimal](09-testing-and-minimal.md)
- [内部注意事项](../agents/NOTES.md)
