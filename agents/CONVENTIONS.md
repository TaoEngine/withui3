# 开发规范

适用于 `src/withui3/`、`examples/Minimal/`、`examples/Gallery/`、`docs/`、`agents/`、`tests/` 与根目录文档。配合 [ARCHITECTURE.md](ARCHITECTURE.md) 阅读；用户手册与风格示例见 [docs/README.md](../docs/README.md)。

## 1. 库名与导入

- 库名 `withui3`，源码位于 `src/withui3/`；页面与示例从顶层公共 API 导入：
  ```python
  from withui3 import App, Button, Grid, ItemsRepeater, StackPanel, TextBlock
  from withui3.enums import Backdrop, HorizontalAlignment, Orientation, SelectionMode
  ```
- 枚举使用 `withui3.enums` 的 PascalCase 门面（`Orientation.Vertical`、`SelectionMode.Single`、`NavigationViewPaneDisplayMode.Auto`、`Backdrop.Mica` 等）；按钮样式用 `from withui3.styles import ButtonStyle`（顶层也导出）；布局用 `from withui3.layouts import StackLayout, UniformGridLayout, FlowLayout, VariedImageSizeLayout`（顶层也可导入）。
- 页面与示例只使用 `withui3` 的公共导出，不直接实例化未封装的 WinRT 控件。确需原生枚举/媒体类型（如 `Stretch`）时，沿用 Gallery 的局部 import 写法并说明原因；新增能力先改 `src/withui3/`，再由页面使用。

## 2. 目录与文件归属

| 目录/文件 | 约定 |
| --- | --- |
| `src/withui3/` | 库实现，只放库代码。**新增/改名/删除源文件必须同步根 [AGENTS.md](../AGENTS.md) 的 `src/withui3` 文件表**；公共 API/行为变更同步 `docs/` 与 `agents/`。 |
| `examples/Minimal/` | Agent 的最小可用示例集（发烟、语法优化、窗口/组件/特性验证基准）。只放最小可运行示例；**`.py` 内零 `#` 注释、零 docstring**（含模块/函数/类）；文件名 `snake_case`；资产放 `examples/Minimal/assets/`；图片等路径经 `Path(__file__).resolve()` 计算，不依赖 cwd。目录为 `basic_input/` 14 个 + `collections/` 3 个，说明见 [examples/Minimal/README.md](../examples/Minimal/README.md)（README 可写说明，不受零注释限制）。 |
| `examples/Gallery/` | 仿微软官方 WinUI Gallery：中文 UI、**详细中文注释与 docstring**、命名清晰；用 `gallery/theme.py` 的主题资源（`@ThemeBrushName`：`SURFACE`/`SURFACE_ALT`/`BORDER`/`TEXT_*`/`ACCENT`/`ACCENT_FILL`/`ACCENT_SOFT`/`TEXT_ON_ACCENT`，以及 `hero_background()`/`hero_image_opacity()`/`hero_overlay()`）；保持响应式布局与 640×500 DIP 最小窗口；页面通过 `ui.page_header` / `ui.example_card` / `PAGE_LOOKUP` 接入，新增或删除示例卡片后同步页面清单、示例数与 [examples/Gallery/README.md](../examples/Gallery/README.md)。 |
| `docs/` | 用户手册：简体中文、手把手、可运行代码；`README.md` + `01`–`11` 章。**docs 属于用户**：用户会编辑它来定义自己的写法；开发时以 docs 现有风格为准，不因“顺手”大改其风格或章节结构（任务明确要求除外）。 |
| `agents/` | 开发 Agent 内部档案（本目录）：架构/规范/TODO/踩坑/决策；简体中文、短小可检查；与源码不一致时以源码为准并修正档案。 |
| `tests/` | 所有测试脚本位于仓库根 `tests/`，不要放进 `examples/`。`tests/README.md` 是命令入口；测试/回归命令与时长以 [tests/README.md](../tests/README.md) 和 [docs/09-testing-and-minimal.md](../docs/09-testing-and-minimal.md) 为准。 |
| 根 [AGENTS.md](../AGENTS.md) | 只做索引（阅读顺序、目录、`src/withui3` 文件表、快速命令），不承载规范正文。 |

`examples/` 顶层只保留 `Minimal` 与 `Gallery`。旧的示例目录名与旧冒烟脚本名已不再使用，文档、注释与链接中只引用 `examples/Minimal`、`tests/smoke_minimal.py` 等现行路径。

## 3. 代码风格（Python）

- Python 3.13+；文件顶部 `from __future__ import annotations`；4 空格缩进、双引号；导入顺序为标准库 / pywinrt / withui3 / 相对导入。
- 命名：模块、函数、变量 `snake_case`；控件类沿用 WinUI 的 PascalCase（`Button`、`ItemsRepeater`）；常量 `UPPER_SNAKE`。Gallery 页面构建函数为 `build_<name>_page(navigate=None)`，示例函数用清晰的动词短语；Minimal 示例可沿用 `example_page()`。
- 公共 API 写类型标注；源码与 Gallery 的中文 docstring 说明用途、参数与关键行为；Minimal 的 `.py` 是例外（零注释、零 docstring）。
- 注释用中文，解释“为什么/坑”，不复述代码。Gallery 保留详细注释；`src/withui3/` 在原生适配处写清原因（例如 `ItemsStackPanel` 崩溃、中文路径不编码）。
- 用户可见文案：Gallery 用简体中文，技术名/API 名/布局名（`StackLayout`、`NavigationView` 等）保留英文代码样式。被代码用作比较键或分支条件的字符串（如 `RadioButtons` 的选项）必须与显示文本同步修改。
- 颜色与主题：优先使用主题资源。`ACCENT` 只用于文字/前景强调，实心强调填充用 `ACCENT_FILL`；`ACCENT_FILL`/`ACCENT_SOFT` 上的文字用 `TEXT_ON_ACCENT`；浅色 pastel 背景要配显式深色文字（如 `#1B1B1B`、`#5F5F5F`），不要“固定浅底 + 主题白字”；源码块等固定深色区域自管前景。详见 [docs/05-colors-theme-and-styles.md](../docs/05-colors-theme-and-styles.md)。
- 尺寸与布局：`margin`/`padding`/`border_thickness` 可传数字或 1/2/4 元组（1 项四边一致，2 项为水平、垂直，4 项为左、上、右、下；其它长度报错）。WinUI 3 原生 `StackPanel` 支持 `padding`/`background`；但传 `border_brush`/`border_thickness`/`corner_radius` 会触发 withui3 的装饰型包装，此时 `padding` 落在外层 `Border`。普通内边距面板可直接用原生 `StackPanel`，需要精确边框层时显式写 `Border`。页面优先响应式（`Stretch`、`UniformGridLayout`/`FlowLayout` 自动换行），不写死窗口宽度；Gallery 参考 `fit_search`（160–620）、全 `Stretch` 内容区（`ScrollViewer` 右边距 0 + `content_host` 右 24）、`control_grid` 最小项宽 274 与 640×500 DIP 最小窗口。
- 事件回调签名 `(sender, args)`；`sender` 是包装元素（`sender.text`/`content`/`selected_item`/`tag` 是 Python 视图，原生对象用 `sender.native`）。回调内异常会被库捕获并打印 traceback，不应依赖它抛回原生层。
- 示例不联网下载、不引入新第三方依赖；使用仓库内资产。图片路径以 `Path(__file__)` 为基准解析，不依赖启动时的 cwd（具体资产归属按当前任务/Lead 约定，Minimal 资产在 `examples/Minimal/assets/`）。

## 4. 注释、文档与写作

- 文档统一简体中文、Markdown：标题层级清晰，代码块尽量可直接运行，不写不存在的 API 或路径。公共行为、命令或路径变化时，同步 `docs/`、根 `README.md`、`examples/*/README.md`、`agents/` 与 `AGENTS.md` 索引。
- docs 章节：`README.md`、`01-getting-started.md`、`02-declarative-syntax.md`、`03-layout-and-repeaters.md`、`04-controls.md`、`05-colors-theme-and-styles.md`、`06-events-and-state.md`、`07-windows-titlebar-and-app.md`、`08-images-and-assets.md`、`09-testing-and-minimal.md`、`10-extending-withui3.md`、`11-troubleshooting.md`。测试命令引用 `tests/README.md` 与 `docs/09-testing-and-minimal.md`，不要在多处复制会过期的命令表。
- 相对链接必须指向存在或已列入计划的路径；迁移文件名时全仓更新引用。新文档遵守 docs 的用户风格，不改写用户已有措辞（除任务要求）。
- `agents/` 的改动：架构/规范/踩坑变化时更新对应文件；`TODO.md` 只写真实待办，完成即删；`DECISIONS.md` 保持短小。

## 5. 测试与冒烟

- 根 `tests/` 放测试与辅助脚本（按职责命名）。当前包括：`smoke_minimal.py`（Minimal 示例逐个启动）、`smoke_gallery.py`（Gallery 全部目标）、`smoke_library_features.py`、`smoke_library_controls.py`、`smoke_library_window.py`（库能力/第二批控件/窗口与标题栏）；后续脚本与命令以 `tests/README.md` 为准。
- 冒烟协议：`WITHUI3_SMOKE_EXIT_MS` 开启并定时关窗；可选 `WITHUI3_SMOKE_INTERACT=1` 触发第一组交互。脚本检查退出码 0、stderr 为空、`SMOKE: launched/activated/closed`、库测试的 `LIB:`/`LIB2:`/`LIB3:` 标记，以及 `SMOKE: image[...] 0x0`（图片未解码判失败）。测试需要真实 Windows 桌面会话；**必须为子进程设置自动关窗时间**，否则窗口会停在屏幕上。
- 测试脚本自身可写说明 docstring；不要为了通过测试而修改被测行为。约定检查（如 Minimal 零注释）使用 `tests/check_conventions.py`，跑法见根 `AGENTS.md` 与 `tests/README.md`。

## 6. 协作、写作用域与提交前检查

- 只改任务写作用域内的文件；先读后写；不顺手改无关文件、不重命名或删除他人文件。共享目录并行时按文件/目录切分作用域。
- Subagent/队友**不执行 git 操作/编译/构建/运行/测试/格式化/代码检查**——这些由 Lead/集成者统一执行（见根 `AGENTS.md`）。如确需验证，在汇报中写明“待 Lead 验证”的项目与最小复现方式。
- 提交前检查（作者自查，Lead/集成者执行）：
  - [ ] 只改了写作用域内文件；没有调试代码、临时文件或无关格式化。
  - [ ] Python 语法有效、导入来自公共 API；Minimal `.py` 零注释零 docstring；Gallery 的中文界面/注释、主题资源与响应式正确。
  - [ ] 旧示例目录名与旧冒烟脚本名无残留（只出现 `examples/Minimal`、`tests/smoke_minimal.py`）。
  - [ ] 文档、索引与源码表已同步（`docs/`、`examples/*/README.md`、`agents/`、`AGENTS.md`）。
  - [ ] 按 `tests/README.md` / `docs/09-testing-and-minimal.md` 运行相关测试（由 Lead 执行），并在汇报中写入结果与未验证风险。
  - [ ] 新增/删除 `src/withui3` 文件已更新 `AGENTS.md`；新增控件或公共 API 已更新 docs 与 agents。
- 提交信息（由 Lead 执行）：简明说明改动范围与目的，不混入无关改动。
