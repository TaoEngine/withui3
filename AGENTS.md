# WithUI3 · Agent 索引

WithUI3 把 pywinrt / WinUI 3 包装成声明式 Python `with` 语法。先读本页，再按任务进入
对应目录；这里是索引，不是规范正文。

## 开始之前

- Agent 工作入口：[agents/README.md](agents/README.md)
- 架构与主体：[agents/ARCHITECTURE.md](agents/ARCHITECTURE.md)
- 代码、注释、文档与测试规范：[agents/CONVENTIONS.md](agents/CONVENTIONS.md)
- 当前待办：[agents/TODO.md](agents/TODO.md)
- 技术坑与注意事项：[agents/NOTES.md](agents/NOTES.md)
- 关键取舍记录：[agents/DECISIONS.md](agents/DECISIONS.md)

## 目录

- **用户手册**：[docs/README.md](docs/README.md)。docs/ 是用户的开发教程，
  用户会直接编辑它来定义自己更喜欢的写法；开发时先遵循 docs 的现有风格。
  - [01 入门](docs/01-getting-started.md) ·
    [02 声明式语法](docs/02-declarative-syntax.md) ·
    [03 布局与列表](docs/03-layout-and-repeaters.md) ·
    [04 控件](docs/04-controls.md) ·
    [05 颜色、主题与样式](docs/05-colors-theme-and-styles.md) ·
    [06 事件与状态](docs/06-events-and-state.md)
  - [07 窗口与标题栏](docs/07-windows-titlebar-and-app.md) ·
    [08 图片与资源](docs/08-images-and-assets.md) ·
    [09 测试与 Minimal](docs/09-testing-and-minimal.md) ·
    [10 扩展 withui3](docs/10-extending-withui3.md) ·
    [11 排错与限制](docs/11-troubleshooting.md)
- **最小示例**：[examples/Minimal/README.md](examples/Minimal/README.md)。Agent 的发烟、
  语法优化与窗口/组件/特性验证基准；Python 文件内**不写注释、不写 docstring**。
- **完整示例**：[examples/Gallery/README.md](examples/Gallery/README.md)。仿微软官方
  WinUI Gallery 的中文控件库，代码要有详细注释、命名清晰、布局响应式。
- **测试**：[tests/README.md](tests/README.md)。所有测试脚本都在根目录 `tests/`。
- **源码**：`src/withui3/`（见下表）。

## `src/withui3` 文件

| 文件 | 作用 |
|---|---|
| [`__init__.py`](src/withui3/__init__.py) | 公共导出：控件、枚举、布局、样式、`App` 与版本号。 |
| [`_app.py`](src/withui3/_app.py) | `App` 生命周期：引导 WinUI、建窗、页面容器、窗口尺寸/最小尺寸、Mica、`TitleBar` 集成、标题栏配色与冒烟协议。 |
| [`_core.py`](src/withui3/_core.py) | `Element` 基类：`with` 上下文挂载、属性/事件映射、值转换、主题画刷、模板捕获。 |
| [`_titlebar.py`](src/withui3/_titlebar.py) | 用 `ctypes` 构造可空 `IReference<Color>`，写入系统标题栏按钮颜色。 |
| [`controls.py`](src/withui3/controls.py) | WinUI 控件包装；包含 `Image`、`FlipView`、`ItemsRepeater`、`NavigationView` 等专属适配。 |
| [`enums.py`](src/withui3/enums.py) | PascalCase 枚举门面（对齐、方向、导航显示模式等）与 `Backdrop`。 |
| [`layouts.py`](src/withui3/layouts.py) | `ItemsRepeater` 的布局声明与原生面板宿主。 |
| [`panels.py`](src/withui3/panels.py) | 布局容器 `StackPanel`、`Grid`、`Border`、`ScrollViewer` 及 Grid 尺寸/附加属性支持。 |
| [`styles.py`](src/withui3/styles.py) | 按钮预置样式 `ButtonStyle`。 |
| [`py.typed`](src/withui3/py.typed) | PEP 561 类型标记（非代码文件，无内容）。 |

## 快速命令

```powershell
uv sync
uv run "examples\Gallery\Gallery.py"
uv run python tests\check_conventions.py
```

具体工作规则先看 [agents/README.md](agents/README.md)；不要在没有读规范时新增
注释、目录或文档。
