# WithUI3 用户手册

WithUI3 把 pywinrt 的 WinUI 3 控件包装成声明式 Python：用 `with` 搭元素树，用关键字参数写原生属性，不需要写 `.xaml`。本目录是它的用户手册——从安装第一个窗口，到布局、控件、主题、事件、窗口、图片、测试、扩展与排错，按由浅入深的顺序排列。

> **这份手册属于你。** `docs/` 既是教程，也是本仓库的写法来源：你可以直接编辑这里的 Markdown，把示例改成更顺手的写法、补充自己的约定，或删掉不需要的章节。修改时尽量保留“本章目标 / 常见坑 / 下一步”的结构与相对链接，让其他章节、示例与 [`tests/check_conventions.py`](../tests/check_conventions.py) 的链接检查继续通过。开发本项目时，代码与示例以你编辑后的 docs 为准。

## 阅读路线

推荐顺序是 **入门 → 语法 → 布局 → 控件 → 主题 → 事件 → 窗口 → 图片 → 测试 → 扩展 → 排错**：

1. [01 入门](01-getting-started.md)：安装环境、写出并运行第一个窗口，认识 Minimal 与 Gallery。
2. [02 声明式语法](02-declarative-syntax.md)：`with` 如何自动挂载、参数与属性、函数复用、多顶层元素与 `on_*` 事件。
3. [03 布局与响应式](03-layout-and-repeaters.md)：`StackPanel`、`Grid`、`Border`、`ScrollViewer`、`ItemsRepeater` 与自适应界面。
4. [04 控件](04-controls.md)：按类别认识库里的控件与常用属性。
5. [05 颜色、主题与样式](05-colors-theme-and-styles.md)：颜色简写、`@` 主题画刷、`ButtonStyle`，以及浅色/深色主题的可读性。
6. [06 事件与状态](06-events-and-state.md)：`on_*` 回调、`sender` 包装对象、界面状态更新。
7. [07 窗口、标题栏与应用](07-windows-titlebar-and-app.md)：`App` 的页面容器、尺寸、Mica、原生 `TitleBar` 与固定外壳。
8. [08 图片与资源](08-images-and-assets.md)：加载本地与网络图片、路径处理与资源文件。
9. [09 测试与 Minimal](09-testing-and-minimal.md)：冒烟模式、`tests/` 脚本与 Minimal 的定位。
10. [10 扩展 withui3](10-extending-withui3.md)：把一个还没包装的 pywinrt 控件接进库。
11. [11 排错与已知限制](11-troubleshooting.md)：按症状排查窗口、布局、主题、图片与测试问题。

> 入门阶段先读 01 → 02 → 03，再按需跳到其他章节；如果只是想先跑起来，读完 [01 入门](01-getting-started.md) 就可以直接看 [02 声明式语法](02-declarative-syntax.md)。

## 全部章节

| 章节 | 文件 | 读完后你会…… |
| --- | --- | --- |
| 文档首页 | [README.md](README.md) | 知道手册结构、阅读顺序与仓库里各类材料的分工 |
| 01 入门 | [01-getting-started.md](01-getting-started.md) | 配好环境，写出并运行“你好 WithUI3”，会跑 Minimal、Gallery 与冒烟模式 |
| 02 声明式语法 | [02-declarative-syntax.md](02-declarative-syntax.md) | 理解 `with` 挂载规则、位置/关键字参数、复合控件、辅助函数与 `on_*` 语法 |
| 03 布局与响应式 | [03-layout-and-repeaters.md](03-layout-and-repeaters.md) | 用 `StackPanel`、`Grid`、`Border`、`ScrollViewer` 组织布局，用 `ItemsRepeater` 生成列表与卡片网格 |
| 04 控件 | [04-controls.md](04-controls.md) | 知道有哪些控件、各自的位置参数/内容形式与常用属性 |
| 05 颜色、主题与样式 | [05-colors-theme-and-styles.md](05-colors-theme-and-styles.md) | 会用颜色简写与 `@` 主题画刷，理解 `ButtonStyle` 与深浅主题对比度 |
| 06 事件与状态 | [06-events-and-state.md](06-events-and-state.md) | 会绑定原生事件、使用 `sender` 包装对象、在回调里更新界面与组织状态 |
| 07 窗口、标题栏与应用 | [07-windows-titlebar-and-app.md](07-windows-titlebar-and-app.md) | 会设置页面容器、窗口尺寸/最小尺寸、Mica、原生 `TitleBar` 与固定外壳 |
| 08 图片与资源 | [08-images-and-assets.md](08-images-and-assets.md) | 会用 `Image` 加载本地/网络图片，正确处理路径与素材 |
| 09 测试与 Minimal | [09-testing-and-minimal.md](09-testing-and-minimal.md) | 会用冒烟环境变量、`tests/` 脚本，理解 Minimal 的约定 |
| 10 扩展 withui3 | [10-extending-withui3.md](10-extending-withui3.md) | 会为库新增一个控件并补齐导出、文档、示例与测试 |
| 11 排错与已知限制 | [11-troubleshooting.md](11-troubleshooting.md) | 遇到启动、布局、主题、图片、测试问题时能按症状定位 |

## 仓库里的几类材料

| 位置 | 面向谁 | 内容与风格 |
| --- | --- | --- |
| [`docs/`](README.md) | 你（用户） | 这份手把手手册。中文、由浅入深；属于用户，可以直接改它来定义自己的写法。 |
| [`examples/Minimal/`](../examples/Minimal/README.md) | Agent，也适合你速查 | 最小可运行示例：Agent 的发烟（smoke）、语法优化与特性验证基准。Python 文件**不写注释、不写 docstring**，每个脚本尽量短。 |
| [`examples/Gallery/`](../examples/Gallery/README.md) | 你与评审 | 仿微软 WinUI Gallery 的中文控件库，也是库的真实集成样例：25 个控件页、示例实时预览、可展开的源码、Mica 与深浅主题、响应式布局。代码带详细中文注释，适合当完整参考。 |
| [`agents/`](../agents/README.md) | 开发 Agent | 内部协作档案：架构、规范、待办、技术坑与取舍。不是用户教程；想了解实现细节可看 [架构说明](../agents/ARCHITECTURE.md)。 |
| [`tests/`](../tests/README.md) | 开发与集成 | 冒烟脚本与约定检查：`smoke_minimal.py`、`smoke_gallery.py`、`check_conventions.py` 等。命令与判定标准以 [`tests/README.md`](../tests/README.md) 为准。 |
| [`src/withui3/`](../src/withui3/__init__.py) | 库本体的源码 | 薄封装实现；示例只使用公共导出。需要扩展库时读 [10 扩展 withui3](10-extending-withui3.md)。 |
| 根 [`README.md`](../README.md) | 入口 | 项目定位、安装与最短上手示例的短入口；详细教程以本目录为准。 |

一句话记法：**Minimal 求最小、Gallery 求完整、docs 讲清楚、agents 记内部、tests 做验证。**

## 常用命令

以下命令都在仓库根目录的 PowerShell 中执行（环境准备见 [01 入门](01-getting-started.md)）：

```powershell
uv sync
uv run "examples\Minimal\basic_input\button.py"
uv run "examples\Gallery\Gallery.py"
uv run python tests\smoke_minimal.py
uv run python tests\smoke_gallery.py
```

- 前两条用于运行示例；`tests/smoke_minimal.py` 会递归启动全部 Minimal 示例，`tests/smoke_gallery.py` 会逐个启动 Gallery 页面。脚本内部会设置自动关窗的冒烟环境变量，判定标准见 [09 测试与 Minimal](09-testing-and-minimal.md) 与 [`tests/README.md`](../tests/README.md)。
- 不想让窗口自己关，记得清掉 `WITHUI3_SMOKE_EXIT_MS` 与 `WITHUI3_SMOKE_INTERACT`。

## 读手册时的约定

- 除非特别注明，代码块都是**完整可运行脚本**：在仓库根新建一个 `.py` 文件（例如 `hello.py`，不属于仓库内容）、粘贴、用 `uv run 文件名.py` 运行。标为“片段”的代码用于放进已有 `with` 结构中理解。
- 命令使用 PowerShell 写法；环境变量用 `$env:NAME = "值"` 设置，用 `Remove-Item Env:\NAME` 清除。
- 控件名、文件名、属性名用行内代码标出：`Button`、`foreground`、`horizontal_alignment`。属性名一律是 pywinrt 的 snake_case 原生命名。
- 颜色/尺寸简写、枚举、事件、主题资源的完整参考分别在 04、05、06 章；各章只讲会用到的部分并给出链接。

## 下一步

- 从 [01 入门](01-getting-started.md) 开始。
- 直接查章节：[02 声明式语法](02-declarative-syntax.md) · [03 布局与响应式](03-layout-and-repeaters.md) · [09 测试与 Minimal](09-testing-and-minimal.md) · [11 排错与已知限制](11-troubleshooting.md)

## 相关文档

- [01 入门](01-getting-started.md) · [02 声明式语法](02-declarative-syntax.md) · [03 布局与响应式](03-layout-and-repeaters.md)
- [Minimal README](../examples/Minimal/README.md) · [Gallery README](../examples/Gallery/README.md) · [tests README](../tests/README.md)
- [agents 入口（内部）](../agents/README.md) · [架构说明（内部）](../agents/ARCHITECTURE.md) · [根 README](../README.md)
