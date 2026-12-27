# WithUI3

用 Python 的 `with` 语法声明原生 WinUI 3 界面。WithUI3 是 pywinrt 的薄包装：
控件、属性、事件最终都是 WinRT 对象，不生成 XAML，也不维护自己的渲染层。

```python
from withui3 import App, Button, StackPanel, TextBlock
from withui3.enums import Backdrop, Orientation


def page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        TextBlock("你好，WithUI3")
        Button("点我")


app = App(page)
app.window_title = "WithUI3"
app.window_backdrop = Backdrop.Mica
app.run()
```

## 快速开始

要求 Windows、Python ≥ 3.13 和 [uv](https://docs.astral.sh/uv/)：

```powershell
uv sync
uv run "examples\Minimal\basic_input\button.py"
uv run "examples\Gallery\Gallery.py"
```

## 项目地图

| 位置 | 用途 |
|---|---|
| [`docs/`](docs/README.md) | **用户开发文档**：手把手入门、语法、控件、布局、主题、窗口、图片、测试、扩展与排错。用户可以按自己的喜好直接编辑。 |
| [`examples/Minimal/`](examples/Minimal/README.md) | Agent 用的最小示例集：发烟测试、语法优化、组件/窗口/特性验证；Python 文件不写注释。 |
| [`examples/Gallery/`](examples/Gallery/README.md) | 仿微软官方 WinUI Gallery 的中文控件库：完整、可交互、带详细注释与自适应布局。 |
| [`tests/`](tests/README.md) | 根级测试脚本：Minimal 冒烟、Gallery 冒烟、库功能/控件/窗口测试、结构约定检查。 |
| [`agents/`](agents/README.md) | Agent 的开发档案：架构、协作入口、规范、TODO、注意事项与取舍记录。 |
| [`src/withui3/`](src/withui3/__init__.py) | 库源码。 |
| [`AGENTS.md`](AGENTS.md) | Agent 索引：链接到上述目录，并简述每个源码文件的职责。 |

## 文档怎么读

从 [docs/README.md](docs/README.md) 开始，按顺序读：
[入门](docs/01-getting-started.md) →
[声明式语法](docs/02-declarative-syntax.md) →
[布局与列表](docs/03-layout-and-repeaters.md) →
[控件](docs/04-controls.md) →
[颜色与主题](docs/05-colors-theme-and-styles.md) →
[事件与状态](docs/06-events-and-state.md) →
[窗口与标题栏](docs/07-windows-titlebar-and-app.md) →
[图片与资源](docs/08-images-and-assets.md) →
[测试与 Minimal](docs/09-testing-and-minimal.md) →
[扩展 withui3](docs/10-extending-withui3.md) →
[排错与限制](docs/11-troubleshooting.md)。

## 当前状态

- Gallery 覆盖 7 个分类、25 个官方控件条目、77 张示例卡片；全量冒烟 **34/34** 通过。
- Minimal 覆盖 17 个控件示例；库功能、控件与窗口测试位于 `tests/`。
- 标题栏支持原生 `TitleBar` 集成、Mica、跟随当前主题的按钮配色、窗口最小尺寸与
  响应式 `NavigationView` 收起。

开发规范、架构与待办请看 [agents/README.md](agents/README.md)。
