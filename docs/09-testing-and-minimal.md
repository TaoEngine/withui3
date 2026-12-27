# 09 · 测试与 Minimal

## 本章目标

读完本章，你可以：

- 分清 `examples/Minimal`（Agent 的最小示例集）与 `examples/Gallery`（仿官方的完整样例）的用途；
- 会用冒烟环境变量与 `SMOKE:` / `LIB:` / `LIB2:` / `LIB3:` 标记判断结果；
- 知道 `tests/` 下每个脚本测什么、怎样运行；命令与耗时的最新索引是 [`tests/README.md`](../tests/README.md)；
- 按约定新增一个 Minimal 示例；
- 理解 Minimal 的 Python 文件为什么零注释、零 docstring；
- 知道与 Agent 协作时谁负责运行与验证。

> 先读：[01 入门](01-getting-started.md) 与 [07 窗口、标题栏与应用](07-windows-titlebar-and-app.md)。测试面向 Windows 桌面会话；所有命令都在项目根目录执行，环境需要 Python ≥3.13、uv 与 Windows App Runtime。

## 1. Minimal 与 Gallery 的分工

| | `examples/Minimal` | `examples/Gallery` |
|---|---|---|
| 定位 | Agent 用的最小示例集：冒烟测试、语法优化、窗口/组件/库特性的最小验证基线 | 仿微软官方 WinUI Gallery 的完整集成样例 |
| 代码风格 | 每个文件只演示一个主题，最小可运行；Python 文件**零注释、零 docstring**；可保留中文界面文案 | 中文界面 + 详细中文注释、清晰命名、主题资源、响应式布局 |
| 规模 | 17 个 Python 文件：`basic_input/` 14 个 + `collections/` 3 个；图片在 `examples/Minimal/assets` | 25 个官方控件页、77 张示例卡片，加上原生标题栏/导航/搜索外壳 |
| 入口 | [examples/Minimal/README.md](../examples/Minimal/README.md)、[tests/smoke_minimal.py](../tests/smoke_minimal.py) | [examples/Gallery/README.md](../examples/Gallery/README.md)、[tests/smoke_gallery.py](../tests/smoke_gallery.py) |
| 什么时候先用 | 改完库后先跑它：快，覆盖全部已导出控件的最简写法 | Minimal 通过后，做外壳、页面、主题的回归与真窗口目视检查 |

Minimal 是 Agent 写代码的参照：需要新控件示例、语法优化或代码生成时，先看 Minimal 里同类文件。
Gallery 要像官方 Gallery 那样完整、可读、可交互，不受 Minimal 的“零注释”规则约束。

## 2. Minimal 的约定

- **零注释、零 docstring**：`examples/Minimal` 下的 `.py` 不写任何 `#` 注释，也不写模块、函数或类的三引号文档串；说明写在 README 与 docs 里。
- **文件名 snake_case**，放在 `examples/Minimal/basic_input/` 或 `examples/Minimal/collections/` 下，例如 `check_box.py`、`drop_down_button.py`、`toggle_split_button.py`、`item_repeater.py`。
- **每个文件都可独立运行**：用 `def example_page() -> None:` 加 `with` 声明界面；末尾用 `if __name__ == "__main__":` 创建 `App(example_page)`，设置 `window_backdrop = Backdrop.Mica`、`window_title`、`window_size` 并 `app.run()`。
- 只使用 `withui3` 已导出的控件；不加调试代码或额外抽象。
- 图片放 `examples/Minimal/assets`，用 `Path(__file__).resolve().parents[1] / "assets"` 定位，再把 `str(...)` 传给 `Image`；不依赖当前工作目录（详见 [08 图片与资源](08-images-and-assets.md)）。

完整清单：14 个 `basic_input` 文件（`button.py`、`check_box.py`、`color_picker.py`、`combo_box.py`、`drop_down_button.py`、`hyperlink_button.py`、`radio_button.py`、`rating_control.py`、`repeat_button.py`、`slider.py`、`split_button.py`、`toggle_button.py`、`toggle_split_button.py`、`toggle_switch.py`）与 3 个 `collections` 文件（`flip_view.py`、`grid_view.py`、`item_repeater.py`）。见 [examples/Minimal/README.md](../examples/Minimal/README.md)。

## 3. 冒烟协议：环境变量与标记

设置 `WITHUI3_SMOKE_EXIT_MS`（毫秒，且大于 0）后，`App` 进入冒烟模式：

- 窗口 `activate()` 后打印 `SMOKE: launched` 与 `SMOKE: activated`；
- 定时器到点后关闭窗口，打印 `SMOKE: closed`，进程正常退出（退出码 0）；
- 变量无法解析为整数时视为 0（不进入冒烟模式）；不设置或用 `Remove-Item` 清掉时，窗口保持打开等用户关闭。

`WITHUI3_SMOKE_INTERACT=1`（任意非空值）额外启用“用代码触发交互”。它会在首帧后（延迟
`min(250, max(1, ms // 3))` 毫秒）尝试：

- 用 UI Automation peer 触发页面里第一个绑定了 Click 的 `Button` / `RepeatButton`（跳过 `HyperlinkButton`）；
- 对第一个绑定了对应事件的控件执行：`CheckBox` 勾选、`ToggleSwitch` 先开再关、`Slider` 设 `value=42`、
  `ComboBox` / `RadioButtons` 设 `selected_index=1`、`GridView` 设 `selected_index=0`、`RadioButton` 勾选；
- 打印 `SMOKE: interact click`、`SMOKE: interact checked/toggled/value_changed/selection_changed` 等；
  某一步失败会打印 `SMOKE: interact ... failed: ...`；
- 最后打印页面里所有 `TextBlock` 的文本（`SMOKE: text[i]='...'`），用于确认回调确实更新了界面。

**图片检查**：页面里只要有 `Image`，库会在关窗前 60% 时间点打印每张图的解码尺寸
`SMOKE: image[i] 宽x高`；`0x0` 表示 `ImageFailed`（解码失败）。`smoke_minimal.py` 与
`smoke_gallery.py` 都把出现 `SMOKE: image[...] 0x0` 判为失败。

**测试判定**（Minimal 与 Gallery 的总入口）：退出码为 0、stderr 为空、`SMOKE: launched` /
`SMOKE: activated` / `SMOKE: closed` 齐全，且没有图片 `0x0`。回调里抛出的异常会被 withui3
捕获并 `traceback.print_exc()`，因此非空 stderr 就足以让测试失败。

请记住：冒烟交互只挑**第一个**符合事件类型的控件，不代表每个控件、每个菜单项都被点到。
它适合无人值守的“能启动、能绑定、能触发、图片能解码”回归；真正操作菜单、拖动窗口和看布局，
仍需手动运行并在真窗口里检查。

### 手动给单个示例开冒烟

```powershell
$env:WITHUI3_SMOKE_EXIT_MS = "900"
$env:WITHUI3_SMOKE_INTERACT = "1"
uv run python examples\Minimal\basic_input\button.py
Remove-Item Env:\WITHUI3_SMOKE_EXIT_MS -ErrorAction SilentlyContinue
Remove-Item Env:\WITHUI3_SMOKE_INTERACT -ErrorAction SilentlyContinue
```

正常会看到 `SMOKE: launched` / `SMOKE: activated` / `SMOKE: closed`、若干 `SMOKE: interact ...` 与
`SMOKE: text[...]` 行，退出码 0、stderr 为空。

## 4. 测试脚本总览

命令、耗时的最新索引是 [`tests/README.md`](../tests/README.md)。当前 `tests/` 下的脚本：

| 脚本 | 检查内容 | 自动关闭窗口 | 标记与典型耗时 |
|---|---|---|---|
| [`check_conventions.py`](../tests/check_conventions.py) | 不启动 UI：`examples/` 顶层只能是 `Minimal` 与 `Gallery`；Minimal 的 Python 文件没有注释和 docstring；入口文件存在；`src/withui3` 的每个 `.py` 都在 `AGENTS.md` 中被点名；Markdown 本地相对链接能解析到真实文件 | 不需要 | `CONVENTIONS:` 标记；数秒 |
| [`smoke_minimal.py`](../tests/smoke_minimal.py) | 递归启动 `examples/Minimal` 的全部 **17** 个示例；检查退出码、stderr、`SMOKE:` 标记与图片 `0x0` | 脚本内部为每个子进程设置 `WITHUI3_SMOKE_EXIT_MS=900`、`WITHUI3_SMOKE_INTERACT=1` | `PASS` / `FAIL` + `N/17 通过`；约 30–60 秒 |
| [`smoke_gallery.py`](../tests/smoke_gallery.py) | 先核对 `PAGE_SPECS` 与 catalog 的 25 个页面一致、每个构建函数都可导入；再逐个启动 `home`、`all`、7 个分类与 25 个控件页，共 **34** 个目标 | 脚本内部设置 `WITHUI3_SMOKE_EXIT_MS=2200`、`WITHUI3_SMOKE_INTERACT=1`、`WITHUI3_GALLERY_START_PAGE` | `PASS` / `FAIL` + `N/34 通过`；约 2–3 分钟 |
| [`smoke_library_features.py`](../tests/smoke_library_features.py) | 库基础能力：`Grid` 行列与附加属性、非滚动 `App`、装饰型 `StackPanel.children`、`NavigationView` / `AutoSuggestBox` / `InfoBar` | 需先手动设置 `WITHUI3_SMOKE_EXIT_MS=1800` | `LIB:` 标记；数秒 |
| [`smoke_library_controls.py`](../tests/smoke_library_controls.py) | 第二批库控件：`ProgressBar`、`ProgressRing`、`InfoBadge`、`Expander`、`ListView` / `ListViewItem`、`MenuFlyoutSeparator` | 需先手动设置 `WITHUI3_SMOKE_EXIT_MS=1800` | `LIB2:` 标记；数秒 |
| [`smoke_library_window.py`](../tests/smoke_library_window.py) | 原生 `TitleBar`、Mica、`@` 主题画刷、标题栏按钮配色与窗口最小尺寸 | 需先手动设置 `WITHUI3_SMOKE_EXIT_MS=1600` | `LIB3:` 标记；数秒 |

补充说明：

- **Minimal 与 Gallery 的总入口**：脚本为子进程设置冒烟变量，并检查退出码、stderr、`SMOKE:` 标记与图片 `0x0`；Gallery 还会在启动前检查页面注册表。它们只做程序化判定，不做截图比对。
- **`smoke_library_features.py`** 的 `LIB:` 标记包括 `LIB: grid rows=… cols=…`、`LIB: attached row=… column=…`、`LIB: thickness2=…`、`LIB: nav-selected=… wrapper=True`、`LIB: decorated-children=…`、`LIB: nav-items=…`、`LIB: auto-suggest-items=…`、`LIB: selected-is-wrapper=True`，分别确认 Grid 行列/附加属性、Thickness 二元组、`NavigationView` 选中项还原、装饰型 `StackPanel.children` 等行为。
- **`smoke_library_controls.py`** 的 `LIB2:` 标记包括 `LIB2: progress-bar …`、`LIB2: progress-ring …`、`LIB2: info-badge …`、`LIB2: expander …`、`LIB2: listview items=…`、`LIB2: menu items=…`、`LIB2: root children=…`、`LIB2: selected=Alpha`、`LIB2: selected-wrapper=True`。它会在页面构建后自己把 `ListView` 的第一项设为选中，用来验证 `selected_item` 返回包装元素与 `on_selection_changed` 回调，不需要 `WITHUI3_SMOKE_INTERACT`。
- **`smoke_library_window.py`** 的 `LIB3:` 标记：`LIB3: titlebar-built`、`LIB3: theme-brush-ok`、`LIB3: caption-colors-ok`、`LIB3: min-size-ok`，以及 `SMOKE:` 标记。它在首帧后（650 ms 定时器）回读标题栏按钮前景色、悬停背景色（要求 alpha 为 24）与 `OverlappedPresenter` 的最小宽高（要求大于 0）；失败时分别输出 `caption-colors-missing`、`min-size-missing`、`window-missing`。因此 `WITHUI3_SMOKE_EXIT_MS` 必须大于 650 ms（1600 或 1800 均可），并保持页面的 `extends_content_into_title_bar=True`。
- **`check_conventions.py`** 运行成功时逐项打印 `CONVENTIONS: examples-layout-ok`、`CONVENTIONS: minimal-no-comments-ok`、`CONVENTIONS: required-indexes-ok`、`CONVENTIONS: agents-src-index-ok`、`CONVENTIONS: markdown-links-ok`，最后打印 `CONVENTIONS: ok`；某项失败会打印 `… FAILED` 与失败详情，并以退出码 1 结束。它检查的入口文件包括根 `AGENTS.md`、`README.md`、`docs/README.md`、`agents/` 的入口文档、`examples/Minimal/README.md` 与 `tests/README.md`。

这些库测试（`smoke_library_*`）是直接在真窗口里运行的应用，不会自己设置关窗时间；不设置
`WITHUI3_SMOKE_EXIT_MS` 窗口会一直开着。Minimal 与 Gallery 的总入口会自动为子进程设置。
各脚本的命令与判定细节以 [`tests/README.md`](../tests/README.md) 为准。

## 5. 常用命令

在项目根目录执行。先做一次性准备（也可按需执行）：

```powershell
uv sync
```

日常组合（结构检查 + Minimal + Gallery；与 `tests/README.md` 一致）：

```powershell
$env:PYTHONDONTWRITEBYTECODE = "1"
uv run python tests\check_conventions.py
uv run python tests\smoke_minimal.py
uv run python tests\smoke_gallery.py
```

库特性测试（需要自己设置冒烟时间）：

```powershell
$env:WITHUI3_SMOKE_EXIT_MS = "1800"
uv run python tests\smoke_library_features.py
uv run python tests\smoke_library_controls.py
$env:WITHUI3_SMOKE_EXIT_MS = "1600"
uv run python tests\smoke_library_window.py
```

单个 Minimal 示例或 Gallery：

```powershell
uv run python examples\Minimal\basic_input\button.py
uv run "examples\Gallery\Gallery.py"
```

说明：

- `uv` 缓存被占用或 `uv run` 不可用时，可以直接用项目虚拟环境的解释器，例如
  `.venv\Scripts\python.exe -B tests\smoke_minimal.py`；细节与差异以
  [`tests/README.md`](../tests/README.md) 为准。
- Minimal 与 Gallery 的总入口会用“启动它的同一个 Python 解释器”（`sys.executable`）再启动每个
  子进程，并在子进程环境里设置冒烟变量；Gallery 的总入口还会传入 `WITHUI3_GALLERY_START_PAGE` 逐个指定页面。
  库测试脚本直接由你当前选择的解释器运行。
- PowerShell 的环境变量在当前会话持续有效。测试结束后想手动看窗口，记得清理：

  ```powershell
  Remove-Item Env:\WITHUI3_SMOKE_EXIT_MS -ErrorAction SilentlyContinue
  Remove-Item Env:\WITHUI3_SMOKE_INTERACT -ErrorAction SilentlyContinue
  ```

- 测试脚本失败时退出码为 1，并打印失败目标的 stdout / stderr 详情；`smoke_minimal.py` 与
  `smoke_gallery.py` 在非 Windows 平台会直接 `SKIP`（不是失败）。

## 6. 新增一个 Minimal 示例

假设你要为一个新控件或新特性补最简示例，步骤是：

1. **选位置与文件名**：控件示例放 `examples/Minimal/basic_input/`，集合/列表类放
   `examples/Minimal/collections/`；文件名用 snake_case（例如新控件 `NumberBox` 对应 `number_box.py`）。
2. **写最小可运行代码**：零注释、零 docstring；用 `withui3` 根导出；页面函数统一叫
   `example_page`；末尾加 `App` 启动块。一个不含任何注释与 docstring 的骨架如下（保存为
   `examples/Minimal/basic_input/demo_button.py` 只是示意，名字按你的控件取）：

   ```python
   from withui3 import App, Button, StackPanel, TextBlock
   from withui3.enums import Backdrop, Orientation


   def example_page() -> None:
       with StackPanel(orientation=Orientation.Vertical, spacing=8):
           output = TextBlock("尚未点击")

           def click(_sender, _args) -> None:
               output.text = "按钮已点击"

           Button("点我", on_click=click)


   if __name__ == "__main__":
       app = App(example_page)
       app.window_backdrop = Backdrop.Mica
       app.window_title = "按钮演示"
       app.window_size = (480, 320)
       app.run()
   ```

3. **需要图片时**：放到 `examples/Minimal/assets/`，用
   `Path(__file__).resolve().parents[1] / "assets"` 定位，再 `str(...)` 传给 `Image`；不要用
   `as_uri()` 或百分号编码（见 [08 图片与资源](08-images-and-assets.md)）。
4. **单独运行它**：`uv run python examples\Minimal\basic_input\demo_button.py`（换成你的路径），确认窗口行为与冒烟标记正常。
5. **跑全部 Minimal**：`uv run python tests\smoke_minimal.py`。脚本会自动发现
   `examples/Minimal` 下所有 `.py` 文件，不需要登记；通过数会随之变化（当前为 17）。
6. **同步说明**：更新 [examples/Minimal/README.md](../examples/Minimal/README.md) 的文件清单；
   如果这是新公开控件的示例，按 [10 扩展 withui3](10-extending-withui3.md) 同步 `docs/04-controls.md`；
   最后跑 `uv run python tests\check_conventions.py` 确认结构、索引与 Markdown 链接。

不要把示例放进 `examples/` 顶层，也不要把测试脚本放进 `examples/`：`tests/check_conventions.py`
会检查 `examples/` 顶层只保留 `Minimal` 与 `Gallery`，测试统一在根目录 `tests/`。

## 7. 为什么 Minimal 不写注释

Minimal 不只是“示例”，也是 Agent 的**语法基准**：

- 去掉注释与文档串后，文件里只剩可运行的声明式写法，Agent 可以把它当成最干净、最一致的代码样本，用来对照、生成和优化语法。
- 说明性内容放在 `docs/`（用户手册，用户会直接编辑成自己喜欢的写法）、Minimal/Gallery 的 README 与 `tests/README.md` 中；不在两处重复维护。
- `tests/check_conventions.py` 会实际检查 `examples/Minimal` 下的 `.py` 没有 `#` 注释（tokenize）也没有模块/类/函数 docstring（AST），不要绕过。

## 8. 与 Agent 协作时的注意

- 根 [AGENTS.md](../AGENTS.md) 只是索引；具体工作入口见
  [agents/README.md](../agents/README.md)，代码与文档规范见
  [agents/CONVENTIONS.md](../agents/CONVENTIONS.md)。
- **Subagent / 队友不改测试、不运行命令**：Git 操作、编译、构建、运行、测试、格式化与代码检查由
  Leader / 集成者统一执行。队友只修改自己任务 write scope 内的文件；需要验证时在汇报里写明
  “待 Lead 验证”以及最小复现命令。
- 不要为了让测试变绿而改测试、删示例或绕过约定。如果你认为测试期望或断言本身不对，先报告给
  Lead，由测试的维护者调整。
- Minimal 示例是全体 Agent 共用的基准，增删改要克制：只改与任务相关的文件，并同步 README 与相关
  docs。
- 共享文件（例如 Gallery 的 `catalog.py`、`app.py`、`ui.py`、`theme.py`）不要顺手改；确需变更时走
  Lead 协调。
- `docs/` 是用户手册，用户会直接编辑它来定义个人写法；实现变更应让文档与源码一致，但不要无声
  改写用户定好的风格。

## 9. 推荐工作流

1. 小步修改库（一次只动一个控件、一个特性或一个窗口能力）。
2. 同步对应的 Minimal 示例（新增或调整），并让冒烟自动发现它。
3. 先跑结构检查与 Minimal 冒烟（快，17 个目标）：
   `uv run python tests\check_conventions.py`、`uv run python tests\smoke_minimal.py`；
   库改动按需补跑 `smoke_library_features.py`、`smoke_library_controls.py`、`smoke_library_window.py`
   （记得设置 `WITHUI3_SMOKE_EXIT_MS`）。
4. 涉及 Gallery 外壳、公共组件或页面时，再跑 `uv run python tests\smoke_gallery.py`（34 个目标），
   并手动打开 Gallery 做真窗口检查：窗口缩放、导航折叠、主题、标题栏与搜索框。
5. 在汇报里写清：改了哪些文件、跑了哪些测试、结果如何，以及哪些视觉/交互项“待 Lead 验证”。

## 下一步

- [10 扩展 withui3](10-extending-withui3.md)：给库新增控件或特性时如何同时补 Minimal 示例与导出。
- [11 排错与已知限制](11-troubleshooting.md)：测试失败、窗口标题栏与图片问题的排查。
- [tests/README.md](../tests/README.md)、[examples/Minimal/README.md](../examples/Minimal/README.md)、[examples/Gallery/README.md](../examples/Gallery/README.md)
- 回 [文档首页](README.md)
