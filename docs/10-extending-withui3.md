# 10 · 扩展 withui3：新增一个控件

## 本章目标

读完本章，你可以把一个 **pywinrt 已提供、withui3 还没包装**的 WinUI 控件接进库，
并按照项目规范补上导出、文档、最简示例与测试。你不需要写 XAML，也不需要自己画控件。

> 先读：[架构与核心模型](../agents/ARCHITECTURE.md) 和
> [声明式语法](02-declarative-syntax.md)。本章假设你已经会写最小窗口。

## 1. 先确认原生控件可用

withui3 是薄包装，不是控件实现。新增控件前，先在虚拟环境里验证 pywinrt 有对应的
WinRT 类型，并看看原生属性/事件的名字：

```powershell
.venv\Scripts\python.exe -B -c "from winrt.microsoft.ui.xaml.controls import NumberBox; print(NumberBox, hasattr(NumberBox, 'add_value_changed'))"
```

本章用 **NumberBox** 做示范。它目前在原生层可用，但还没有被 withui3 包装。
这只是一个教学例子，不代表它已经导出。

## 2. 在 `controls.py` 声明一个薄包装

打开 [`src/withui3/controls.py`](../src/withui3/controls.py)。顶部按字母顺序导入原生类，
然后在一个合适的注释分区里加 Python 包装类：

```python
from winrt.microsoft.ui.xaml.controls import NumberBox as _NumberBox


class NumberBox(Element):
    _native_type = _NumberBox
    _object_props = frozenset({"header"})
```

这三行已经覆盖了大部分行为：

- `_native_type` 决定构造哪个原生控件；
- `_object_props` 告诉库：`header` 是原生 `object` 属性，传字符串时要装箱；
- 其余属性直接使用 pywinrt 的 snake_case 名称，例如 `value=3`、`minimum=0`；
- `on_value_changed=...` 会自动绑定到原生 `add_value_changed`，回调的第一个参数是
  withui3 包装对象（不是裸 WinRT 对象），第二个参数是原生事件参数。

### 元数据速查

这些字段来自 [`_core.py`](../src/withui3/_core.py) 的 `Element`：

| 元数据 | 作用 | 示例 |
|---|---|---|
| `_native_type` | 对应的 pywinrt 类 | `NumberBox as _NumberBox` |
| `_primary_attr` | 唯一位置参数写到哪里 | `"text"`、`"content"` |
| `_content_attr` | 单值内容/子元素属性 | `"content"`、`"child"` |
| `_children_attr` | 子元素集合属性 | `"children"`、`"items"` |
| `_icon_attr` | 图标属性 | `"icon"` |
| `_supports_flyout` / `_is_flyout` | 是否接受/表示 `MenuFlyout` | `Button` / `MenuFlyout` |
| `_object_props` | 需要 `box_string` 的字符串属性 | `{"header"}` |

如果控件的构造函数需要特别处理，覆盖 `_set_prop`、`_add_child` 或 `_create_native`；
现有的 `Image`、`FlipView`、`ItemsRepeater`、`NavigationViewItem` 都是例子。
**优先复用 `Element` 的通用逻辑，不要为了包装而重写一套属性系统。**

## 3. 导出控件

在 [`src/withui3/__init__.py`](../src/withui3/__init__.py) 中：

1. 从 `.controls` 导入 `NumberBox`；
2. 在 `__all__` 中按顺序加入 `"NumberBox"`；
3. 如果有新的枚举或布局声明，从 [`enums.py`](../src/withui3/enums.py) /
   [`layouts.py`](../src/withui3/layouts.py) 导出。

只导出真正可用的名字。不要修改 `App` 或核心模块来“顺便”加控件。

## 4. 立刻写一个最小示例

在 Minimal 中增加一个文件，例如
`examples/Minimal/basic_input/number_box.py`。Minimal 的约定是
**Python 文件零注释、零 docstring**，只保留可运行的最小写法：

> 下面的示例假定你已经按第 2、3 节把 `NumberBox` 加进库并导出；在完成包装之前
> 直接复制会因 `NumberBox` 尚未导出而失败。

```python
from withui3 import App, NumberBox, StackPanel, TextBlock
from withui3.enums import Backdrop, Orientation


def example_page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("输出：—")

        def value_changed(sender, args) -> None:
            output.text = f"输出：{sender.value}"

        NumberBox(
            header="数量",
            value=1,
            minimum=0,
            maximum=10,
            on_value_changed=value_changed,
        )


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "NumberBox"
    app.window_size = (420, 280)
    app.run()
```

注意：`output` 之所以在窗口里，是因为它在创建 `TextBlock(...)` 时正处在
`with StackPanel(...)` 上下文中。仅在 `with` 里写变量名不会加入控件树；
**判断标准是控件构造时是否处于 `with` 上下文中，而不是变量是否被赋值。**

Minimal 的新文件不需要登记到测试；[`tests/smoke_minimal.py`](../tests/smoke_minimal.py)
会递归发现它。记得同步 [`examples/Minimal/README.md`](../examples/Minimal/README.md)
里的文件清单。

## 5. 补文档与索引

每次新增公开 API，至少更新：

- [`docs/04-controls.md`](04-controls.md) 的控件清单与最小片段；
- 如涉及新枚举/样式/颜色，更新 [`docs/05-colors-theme-and-styles.md`](05-colors-theme-and-styles.md)；
- 根 [`AGENTS.md`](../AGENTS.md) 的 `src/withui3` 文件职责表（只有新增源文件时才需要）；
- [`examples/Minimal/README.md`](../examples/Minimal/README.md)；
- 如果加入 `src/withui3` 新文件，[`tests/check_conventions.py`](../tests/check_conventions.py)
  会检查它是否在 `AGENTS.md` 中被点名。

docs 是用户手册，用户会直接编辑它来确定个人写法；更新时保持原有结构，
不要无声地改写用户的表述或风格。

## 6. 验证流程

在项目根运行：

```powershell
$env:PYTHONDONTWRITEBYTECODE = "1"
uv run python tests\check_conventions.py
uv run python tests\smoke_minimal.py
uv run python tests\smoke_gallery.py
```

`smoke_minimal.py` 会自动带冒烟环境变量并逐个启动 Minimal 示例。
如果新增控件被 Gallery 用到，还要跑 Gallery 的 34 个目标；不要只看新示例通过。
细节见 [测试与 Minimal](09-testing-and-minimal.md) 和 [`tests/README`](../tests/README.md)。

## 7. 常见设计判断

- **继续用原生类型吗？** 优先 `_native_type` 直接映射；只有 pywinrt 缺少接口、
  需要组合面板时才写 Python 侧复合控件（`ItemsRepeater` 就是例子）。
- **加事件还是加属性？** pywinrt 已经有 `add_<event>` 的直接用 `on_*` 关键字，
  不要新增 `on_click=` 之类与原生不一致的命名。
- **复杂布局该放哪？** 通用面板扩展放 [`panels.py`](../src/withui3/panels.py)，
  `ItemsRepeater` 的布局声明放 [`layouts.py`](../src/withui3/layouts.py)。
- **控件专属逻辑放哪？** 放在 [`controls.py`](../src/withui3/controls.py) 的对应
  类里，避免把特例塞进 `_core.py`。
- **先写文档还是先写实现？** 实现和最小示例先跑通，再补 docs；docs 的示例必须
  使用真实导出名，不能承诺尚未实现的能力。

## 下一步

- [排错与已知限制](11-troubleshooting.md)
- [架构说明（内部）](../agents/ARCHITECTURE.md)
- [代码规范（内部）](../agents/CONVENTIONS.md)
- 回 [文档首页](README.md)
