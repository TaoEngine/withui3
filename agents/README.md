# WithUI3 · Agent 工作入口

本目录（`agents/`）是**开发 Agent 的内部协作档案**：架构、规范、待办、技术坑与关键取舍。它面向开发者/Agent，不是用户教程；给用户的开发手册在 [`docs/`](../docs/README.md)。根 [`AGENTS.md`](../AGENTS.md) 只是索引，细节以本目录与各正文为准。

## 先读顺序

1. 根 [README.md](../README.md)：项目定位、安装与最短上手示例。
2. [ARCHITECTURE.md](ARCHITECTURE.md)：库的组成、元素模型、生命周期与职责边界。
3. [CONVENTIONS.md](CONVENTIONS.md)：目录、编码、注释、文档、测试与协作规范。
4. 与本次任务相关的用户手册章节（[docs/README.md](../docs/README.md)）：这些文档同时是本项目的**风格来源**，开发时先遵循。
5. 按需查阅：[TODO.md](TODO.md)、[NOTES.md](NOTES.md)、[DECISIONS.md](DECISIONS.md)。

## 项目结构与职责

| 位置 | 面向谁 | 职责 | 边界 |
| --- | --- | --- | --- |
| [`docs/`](../docs/README.md) | 用户 | 中文手把手教程（`README.md` + `01`–`11`），同时是代码/示例风格的来源。 | **docs 属于用户**：用户会直接编辑 docs 来定义自己更喜欢的写法。开发时以 docs 为准；没有明确任务要求，不要擅自大改用户 docs 的风格、章节结构或措辞。 |
| [`examples/Minimal/`](../examples/Minimal/README.md) | Agent（兼用户） | 最小可用示例集：冒烟、语法优化、窗口/组件/特性验证基准；`basic_input/` 14 个 + `collections/` 3 个脚本。 | 只放最小可运行示例；**Python 文件内不写 `#` 注释，也不写模块/函数/类 docstring**；文件名 `snake_case`；资产放 `examples/Minimal/assets/`；路径不依赖 cwd。 |
| [`examples/Gallery/`](../examples/Gallery/README.md) | 用户与评审 | 仿微软官方 WinUI Gallery 的中文控件库、真实集成样例（当前 25 个官方控件条目、77 张示例卡片）。 | Python 内保留详细中文注释与 docstring；中文 UI；主题资源、响应式布局、最小窗口；不要改成 Minimal 的无注释风格。 |
| [`src/withui3/`](../src/withui3/__init__.py) | 库 | 声明式 WinUI 3 薄封装（pywinrt 之上的库本体）。 | 示例/页面只用公共导出；新增源码文件必须同步根 [AGENTS.md](../AGENTS.md) 的 `src/withui3` 文件表。 |
| [`tests/`](../tests/README.md) | 开发/集成 | 根目录测试脚本与 [`tests/README.md`](../tests/README.md) 命令入口；真窗口冒烟协议。 | 测试不要放进 `examples/`；命令与时长以 `tests/README.md` 和 [docs/09-testing-and-minimal.md](../docs/09-testing-and-minimal.md) 为准。 |
| `agents/` | 开发 Agent | 本目录：架构、规范、TODO、注意事项、决策。 | 不重复用户教程正文；不虚构已完成项。 |
| 根 [`AGENTS.md`](../AGENTS.md) | Agent | 只做索引：先读什么、目录地图、源码文件清单、快速命令。 | 不承载长规范，细节写进 `agents/` 或 `docs/`。 |

当前结构约定：`examples/` 顶层只保留 `Minimal` 与 `Gallery`；`docs/` 是用户手册；`tests/` 在仓库根目录；旧的示例目录名与旧冒烟脚本名已不再使用，新文档、注释与链接只引用 `examples/Minimal` 与 `tests/smoke_minimal.py`。

## 一次任务的工作方式

1. **读任务与写作用域**：确认允许修改的目录/文件；先用 `read` 看相关源码与现有文档，再动手。
2. **实现**：只改写作用域内的文件；保留无关代码与已有改动；不顺手格式化、重命名或重构范围外文件。跨目录改动先与 Lead 确认。
3. **验证交给 Lead**：Subagent/队友**不执行** git、编译/构建、运行、测试、格式化或代码检查；由 Lead/集成者统一验证。需要跑的检查见 [tests/README.md](../tests/README.md) 与 [docs/09-testing-and-minimal.md](../docs/09-testing-and-minimal.md)。汇报时明确哪些已经验证、哪些仍是未验证风险。
4. **汇报**：说明改了哪些文件、关键取舍与未验证风险；任务完成后按团队任务流程更新状态。文档、索引或源码表（`AGENTS.md`）如有变化一并更新。
5. **共享工作目录**：所有 Agent 共用同一文件系统；并行时使用互不重叠的写作用域，先读后写，避免覆盖他人改动。

## 本目录文件

- [ARCHITECTURE.md](ARCHITECTURE.md)：架构与运行机制（改前先核对 `src/withui3/*.py`）。
- [CONVENTIONS.md](CONVENTIONS.md)：目录、代码、注释、文档、测试与提交前检查。
- [TODO.md](TODO.md)：当前真实待办（带优先级与触发条件）。
- [NOTES.md](NOTES.md)：技术坑与注意事项。
- [DECISIONS.md](DECISIONS.md)：关键取舍记录，保持短小。
