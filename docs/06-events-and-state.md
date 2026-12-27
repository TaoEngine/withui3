# 06 · 事件与状态

## 本章目标

读完本章，你可以：

- 把原生事件绑定成 `on_*` 回调，并知道 `sender` 与 `args` 各是什么；
- 理解“事件先绑定、初始属性后设置”的顺序会带来什么影响；
- 在回调里安全地修改标签、按钮、颜色和列表，并用闭包维护界面状态；
- 一步步写出完整的“待办清单”：输入、勾选、添加、清空、重建列表；
- 知道动态增删子元素的正确做法，以及 UI 线程与生命周期的限制。

> 先读：[02 声明式语法](02-declarative-syntax.md)（`with` 与挂载规则）和
> [04 控件总览与用法](04-controls.md)（常用控件的属性与事件名）。颜色与主题画刷见
> [05 颜色、主题与样式](05-colors-theme-and-styles.md)。

> 本章 §1、§5.1 与 §6 第 3 步的代码块是完整可运行脚本；其余代码块都是**片段**，
> 默认已经导入用到的控件/枚举，或处于 `page()` 的 `with` 结构中。

## 1. 事件怎么绑定：`on_*` → `add_*`

在控件构造时写 `on_<事件名>=回调`。去掉 `on_` 后剩下的名字，就是原生事件的
`add_<事件名>` 方法：

```python
from withui3 import App, Button, StackPanel, TextBlock
from withui3.enums import Backdrop, HorizontalAlignment, Orientation


def page() -> None:
    with StackPanel(
        orientation=Orientation.Vertical,
        spacing=8,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        output = TextBlock("还没点击。", foreground="@TextFillColorSecondaryBrush")

        def on_click(sender, _args) -> None:
            output.text = f"你点击了：{sender.content}"

        Button("点我", on_click=on_click)


app = App(page)
app.window_title = "事件示例"
app.window_size = (420, 240)
app.window_backdrop = Backdrop.Mica
app.run()
```

这段代码里 `Button(..., on_click=on_click)` 会去找原生 `Button.add_click` 并订阅它。
按钮被点击时，库调用你的 `on_click(sender, args)`。

常用事件对照：

| 控件 | 事件写法 |
|---|---|
| `Button` / `RepeatButton` / `SplitButton` / `ToggleSplitButton` / `MenuFlyoutItem` | `on_click` |
| `CheckBox` / `RadioButton` / `ToggleButton` | `on_checked`、`on_unchecked`（三态还有 `on_indeterminate`）、`on_click` |
| `ToggleSwitch` | `on_toggled` |
| `Slider`、`RatingControl` | `on_value_changed` |
| `TextBox` | `on_text_changed` |
| `ComboBox`、`RadioButtons`、`GridView`、`ListView`、`NavigationView` | `on_selection_changed`（可编辑的 `ComboBox` 还有 `on_text_submitted`） |
| `AutoSuggestBox` | `on_text_changed`、`on_suggestion_chosen`、`on_query_submitted` |
| `Expander` | `on_expanding`、`on_collapsed` |
| `TitleBar` | `on_pane_toggle_requested`、`on_size_changed` 等 |

这不是全部事件。库没有自己的事件表，任何原生事件都遵循同一规则：**只要原生对象有
`add_<名字>` 方法，就可以写 `on_<名字>`**。想知道某个控件有哪些事件，可以查看
pywinrt 的投影或官方 WinUI 文档；也可以在虚拟环境里用 Python 自省（下面的命令只是
查询原生类，不会启动窗口）：

```powershell
uv run python -c "from winrt.microsoft.ui.xaml.controls import Button as B; print([n for n in dir(B) if n.startswith('add_')])"
```

如果 `on_<名字>` 在原生对象上没有对应的 `add_<名字>`，它会被当成普通关键字属性去
设置，通常会因为原生对象没有这个属性而在**构造控件时**抛 `AttributeError`。

## 2. `sender` 与 `args`

回调固定收到两个参数：

- `sender`：**withui3 包装对象**（不是裸 WinRT 对象），也就是触发事件的那个控件；
- `args`：**原生事件参数**对象；不需要时命名为 `_args` 即可。

`sender` 提供几个常用的 Python 值视图：

| 想拿到的值 | 写法 | 说明 |
|---|---|---|
| 内容控件的文字 | `sender.content` | 内容是字符串时是 `str`；内容被设成包装元素时是该包装对象 |
| 原生文本 | `sender.text` | `TextBox`、`TextBlock`、`MenuFlyoutItem`、`AutoSuggestBox` 等 |
| 选中项 | `sender.selected_item` | `None`、`str`（字符串选项）、包装元素（由包装元素构成选项）或原生对象 |
| 标签 | `sender.tag` | `NavigationViewItem` 等；字符串自动拆箱 |
| 其它原生属性 | `sender.value`、`sender.is_checked`、`sender.is_on`、`sender.selected_index`、`sender.is_enabled` … | 通过 `__getattr__` 直接转发到原生对象 |
| 原生对象 | `sender.native` | 需要原生专属 API 时使用 |

`args` 是原生参数对象，不同事件各不相同。例如 Gallery 里就用到了：

```python
def on_suggestion_chosen(_sender, args) -> None:
    print(f"选择了：{args.selected_item}")   # AutoSuggestBoxSuggestionChosenEventArgs


def on_query_submitted(sender, args) -> None:
    query = args.query_text.strip() or sender.text.strip()
    print(f"搜索：{query}")                  # AutoSuggestBoxQuerySubmittedEventArgs
```

不需要 `args` 时直接忽略（写成 `_args`）即可。

## 3. 回调异常与事件绑定顺序

### 3.1 回调里的异常会被捕获并打印

库给每个回调包了一层保护：

```python
def wrapper(_sender, args, handler=handler, element=self):
    try:
        handler(element, args)
    except BaseException:
        traceback.print_exc()   # 打印到 stderr，不穿回原生层
```

含义是：

- 回调里抛异常**不会**让进程崩溃，界面继续运行；
- 错误信息会打印到终端（stderr），界面上的更新可能没有发生；
- 不能靠 `try/except` 包住触发事件的那行代码来捕获回调里的异常——它不会往外抛；
- 冒烟测试把非空 stderr 视为失败，所以看到 Traceback 一定要修。

### 3.2 事件先绑定，关键字属性后设置

`Element` 的构造顺序（见 [`_core.py`](../src/withui3/_core.py) 的 `__init__`）是：

1. 创建原生控件；
2. 应用位置参数（例如 `Button("保存")` 的 `"保存"`）；
3. **绑定所有 `on_*` 事件**；
4. 设置关键字属性（例如 `is_checked=True`、`value=50`、`text="初值"`）；
5. 挂到当前 `with` 父元素（或记为顶层元素）。

所以，**如果关键字初始值在设置时触发了原生事件，这个事件会进入你的回调，而且
发生在控件构造过程中**。例如：

```python
CheckBox("默认选中", is_checked=True, on_checked=on_checked)
```

在 `is_checked=True` 被设置时（从默认的未选中变为选中）就可能触发 `on_checked`，
不需要用户操作。`Slider` 的 `value=`、`TextBox` 的 `text=` 同样可能在构造时触发
对应回调。

这带来一个常见坑：回调里引用的其它控件必须**已经创建**。例如下面这样写会出问题：

```python
def page() -> None:
    def on_checked(_sender, _args) -> None:
        output.text = "已选中"        # 此时 output 还没赋值

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        CheckBox("默认选中", is_checked=True, on_checked=on_checked)
        output = TextBlock("未选中")   # 太晚了
```

回调触发时 `output` 尚未存在，异常被捕获并打印 traceback，界面不会更新。推荐的
结构是：**先创建被引用的控件，再创建可能立刻触发事件的控件**；需要在函数前面
定义变量时，用 `None` 占位并判断：

```python
output: TextBlock | None = None


def on_checked(_sender, _args) -> None:
    if output is not None:
        output.text = "已选中"


with StackPanel(orientation=Orientation.Vertical, spacing=8):
    output = TextBlock("未选中")
    CheckBox("默认选中", is_checked=True, on_checked=on_checked)
```

> 位置参数（步骤 2）是在绑定事件之前应用的，所以位置参数产生的赋值不会进入回调；
> 需要被回调感知的初始值，请写成关键字参数并在前面准备好被引用的对象。

## 4. 在回调里修改界面

回调里的 `sender` 是包装对象，直接给它或其它包装对象赋属性就会写回原生控件；库的
属性转换同样生效：

```python
with StackPanel(orientation=Orientation.Vertical, spacing=8):

    def on_click(sender, _args) -> None:
        if sender.content == "开始":
            sender.content = "暂停"
        else:
            sender.content = "开始"

    Button("开始", on_click=on_click)
```

常用写法：

- 改文字：`output.text = "..."`；
- 改按钮内容：`sender.content = "..."`（字符串会重新装箱）；
- 改颜色：`preview.background = "#FF4500"`、`preview.fill = "@AccentFillColorDefaultBrush"`
  （`background`/`fill` 等画刷属性照样做字符串转换）；
- 改尺寸/换行：`details.max_lines = 0`、`wrapped.text_wrapping = False`；
- 改选项集合：`box.items = ["甲", "乙"]`（会先清空再填入）；
- 启停控件：`box.is_enabled = False`、`button.is_enabled = True`。

少数只能通过原生对象设置的状态，用 `.native`：

```python
list_view.native.selected_index = 0          # 选中第一项
nav.native.selected_item = item.native       # 切换 NavigationView 选中项
```

> 包装对象的 `selected_item` 是**只读属性**（读取时会帮你拆箱或还原包装对象）。
> 写 `list_view.selected_item = ...` 会抛 `AttributeError`；请像上面那样设置
> `.native.selected_item` 或 `.native.selected_index`。

## 5. 闭包与状态

回调函数定义在 `page()` 里，可以自然地闭包访问同一函数里的局部变量（例如
`output`、`preview`、`tasks`）。两点需要记住：

1. **重新绑定外层变量需要 `nonlocal`**（数字、字符串、布尔值等不可变值）；
2. **循环里创建回调注意晚绑定**——默认参数可以固定当前迭代值。

### 5.1 计数器：`nonlocal`

```python
from withui3 import App, Button, StackPanel, TextBlock
from withui3.enums import Backdrop, Orientation


def page() -> None:
    clicks = 0

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        output = TextBlock("点击次数：0")

        def on_click(_sender, _args) -> None:
            nonlocal clicks
            clicks += 1
            output.text = f"点击次数：{clicks}"

        Button("点我", on_click=on_click)


app = App(page)
app.window_title = "计数器"
app.window_size = (360, 220)
app.window_backdrop = Backdrop.Mica
app.run()
```

如果忘了 `nonlocal clicks`，`clicks += 1` 会抛 `UnboundLocalError`；异常被捕获并打印，
界面上的次数不会变。用可变容器（如 `state = {"clicks": 0}`，写
`state["clicks"] += 1`）可以不写 `nonlocal`，效果相同。

### 5.2 循环里创建按钮：默认参数固定当前值

```python
with StackPanel(orientation=Orientation.Vertical, spacing=8):
    output = TextBlock("请选择一个按钮")

    for label in ("甲", "乙", "丙"):
        def on_click(_sender, _args, text=label) -> None:
            output.text = f"你选择了：{text}"

        Button(label, on_click=on_click)
```

`text=label` 让每个回调在定义时记住当前的 `label`。如果直接写 `label`，三个按钮
点击后都会显示最后一个值 `"丙"`（Python 闭包的晚绑定）。Gallery 的侧栏按钮也用
同样的方法固定页面键：`def open_page(_sender, _args, target=page.unique_id)`。

## 6. 完整示例：一步步写出待办清单

下面把一个最小页面迭代成可用的待办清单，每一步都用到了前面讲的概念。

### 第 1 步：计数器（`nonlocal` + 回调改文字）

就是 §5.1 的计数器，先确认按钮能加数字。

### 第 2 步：加入输入预览与启用勾选

在 `page()` 里把 `StackPanel` 的内容换成下面这些（启动块与第 1 步相同）：

```python
from withui3 import App, CheckBox, StackPanel, TextBlock, TextBox
from withui3.enums import HorizontalAlignment, Orientation


def page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        preview = TextBlock("输入预览：（空）", foreground="@TextFillColorSecondaryBrush")

        def on_text_changed(sender, _args) -> None:
            preview.text = f"输入预览：{sender.text or '（空）'}"

        def on_allow_checked(_sender, _args) -> None:
            box.is_enabled = True

        def on_allow_unchecked(_sender, _args) -> None:
            box.is_enabled = False

        box = TextBox(
            header="新待办",
            placeholder_text="先在这里输入内容",
            width=360,
            horizontal_alignment=HorizontalAlignment.Left,
            on_text_changed=on_text_changed,
        )
        CheckBox(
            "启用输入框",
            on_checked=on_allow_checked,
            on_unchecked=on_allow_unchecked,
        )
```

注意顺序：`box` 在 `CheckBox` 之前创建，所以勾选/取消勾选时回调里的 `box` 一定
存在。这里没有给 `CheckBox` 传 `is_checked=True`，构造时也就不会像上面那样立刻
触发回调。

### 第 3 步：完整可运行的待办清单

把下面的代码保存为 `todo_app.py`（放在仓库根目录），运行 `uv run todo_app.py`：

```python
from withui3 import App, Button, ButtonStyle, CheckBox, StackPanel, TextBlock, TextBox
from withui3.enums import Backdrop, HorizontalAlignment, Orientation


def page() -> None:
    tasks: list[str] = []

    with StackPanel(
        orientation=Orientation.Vertical,
        spacing=10,
        max_width=480,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        TextBlock("待办清单", font_size=24)

        status = TextBlock("还没有待办事项。", foreground="@TextFillColorSecondaryBrush")
        preview = TextBlock("输入预览：（空）", foreground="@TextFillColorSecondaryBrush")

        def on_text_changed(sender, _args) -> None:
            preview.text = f"输入预览：{sender.text or '（空）'}"

        task_box = TextBox(
            header="新待办",
            placeholder_text="输入内容后点击“添加”",
            width=360,
            horizontal_alignment=HorizontalAlignment.Left,
            on_text_changed=on_text_changed,
        )

        allow_add = CheckBox("允许添加待办", is_checked=True)

        def rebuild_tasks() -> None:
            # 清空真正的子元素集合，再进入 panel 的 with 上下文重新声明。
            tasks_panel.children.clear()
            with tasks_panel:
                if tasks:
                    for index, task in enumerate(tasks, start=1):
                        TextBlock(f"{index}. {task}")
                else:
                    TextBlock("列表为空。", foreground="@TextFillColorSecondaryBrush")
            status.text = (
                f"共 {len(tasks)} 条待办事项。" if tasks else "还没有待办事项。"
            )

        def on_add(_sender, _args) -> None:
            text = task_box.text.strip()
            if not text:
                status.text = "请先输入待办内容。"
                return
            if not allow_add.is_checked:
                status.text = "已关闭添加；勾选“允许添加待办”后再试。"
                return
            tasks.append(text)
            task_box.text = ""      # 触发 TextChanged，输入预览随之清空
            rebuild_tasks()

        def on_clear(_sender, _args) -> None:
            tasks.clear()
            task_box.text = ""
            rebuild_tasks()

        with StackPanel(
            orientation=Orientation.Vertical,
            spacing=6,
            background="@LayerFillColorDefaultBrush",
            border_brush="@CardStrokeColorDefaultBrush",
            border_thickness=1,
            corner_radius=6,
            padding=(12, 10, 12, 10),
        ) as tasks_panel:
            TextBlock("列表为空。", foreground="@TextFillColorSecondaryBrush")

        with StackPanel(orientation=Orientation.Horizontal, spacing=8):
            Button("添加", on_click=on_add, style=ButtonStyle.Accent)
            Button("清空", on_click=on_clear, style=ButtonStyle.Subtle)


app = App(page)
app.window_title = "待办清单"
app.window_size = (560, 560)
app.window_backdrop = Backdrop.Mica
app.run()
```

这一版串起了本章的要点：

- `tasks` 是普通 Python 列表，回调里直接 `append` / `clear`，不需要 `nonlocal`；
- `on_text_changed` 实时更新 `preview`；
- `allow_add.is_checked` 读取 CheckBox 状态（也可以在 `on_checked` 里自己维护一个
  变量）；
- `tasks_panel` 是带边框的 `StackPanel`，`children` 指向内层真正存放子元素的集合，
  所以 `tasks_panel.children.clear()` 之后用 `with tasks_panel:` 重建；
- 给 `task_box.text` 赋空字符串会再次触发 `on_text_changed`，预览同步清空；
- 回调里只改属性、清空并重建子元素，不跨线程。

## 7. 动态更新界面

### 7.1 改属性、改内容

最常见的是直接给包装对象赋属性（见 §4）。字符串内容也可以直接换：

```python
output.text = "已保存"
button.content = "已完成"
box.items = ["选项 A", "选项 B"]        # 先清空再填入，字符串自动装箱
```

`items = [...]` 适用于 `ComboBox`、`RadioButtons`、`GridView`、`AutoSuggestBox`、
`ListView` 等有 `items` 集合的控件（具体见 [04](04-controls.md)）。

### 7.2 清空并重建子元素（`StackPanel` / `Grid`）

要整体替换一组子元素，用“清空 + 重新进入 `with`”的模式：

```python
def refresh_panel(labels: list[str]) -> None:
    panel.children.clear()
    with panel:
        for label in labels:
            TextBlock(label)
```

- `panel.children` 对普通 `StackPanel` 和带边框的 `StackPanel` 都指向真正的子元素
  集合（带边框时是内层 `StackPanel`）；`Grid` 也有原生 `children`。
- 清空后 `with panel:` 会把新创建的控件自动挂回 `panel`。
- 不要对带边框的 `StackPanel` 写 `panel.native.children.clear()`：此时
  `panel.native` 是外层 `Border`，没有 `children`。
- **包装元素会留在 `_live` 列表里**：`_live` 保存本次页面构建中创建过的所有包装
  对象，用来保引用和还原 `selected_item`；清空并重建大量内容时不会自动回收旧包装。
  长生命周期、高频重建的页面需要留意内存增长。

### 7.3 `ItemsRepeater`：改数据后调用 `refresh()`

```python
repeater.items = new_items
repeater.refresh()

repeater.layout = UniformGridLayout(min_item_width=120, min_item_height=64)
repeater.item_template = another_template
repeater.refresh()
```

修改 `items`、`layout`、`item_template` 后必须 `refresh()`；模板里的元素会被重新
创建，刷新前保存的模板内元素引用会失效。数据驱动的更多说明见
[04 §7.3](04-controls.md) 与 [03 布局与列表](03-layout-and-repeaters.md)。

### 7.4 单内容容器怎么换内容

`Button`、`Expander`、`Border`、`ScrollViewer`、`InfoBar` 等只有一个内容槽。对内容
属性接受字符串或任意对象的控件，换字符串可以直接赋值（`expander.content = "新文字"`、
`button.content = "新标题"`）；`Border`（`child`）与 `ScrollViewer`（`content`）需要
`UIElement`，不能直接塞字符串。要换成新的控件树，最稳妥的是用 `with 容器:` 重新
声明：

```python
with Expander(header="详情") as expander:
    TextBlock("初始内容")


def replace_content() -> None:
    expander.content = "换成一段新文字"


def replace_with_elements() -> None:
    with expander:
        TextBlock("换成新的元素树")
```

> 新建包装元素时让它处在目标父元素的 `with` 块里，别在别的 `with` 块里把它当参数
> 临时创建（详见 [04 §15 常见坑](04-controls.md)）。

## 8. 线程与生命周期

- **控件必须在 `App.run()` 触发的页面函数里构造。** `App` 构造时只保存配置；真正的
  窗口、`Application` 与控件都在 Windows App SDK Bootstrap 之后创建。模块顶层只
  放 import 和普通函数/类定义，不要实例化控件，否则会出现“没有注册类”一类的错误。
- **UI 线程是 STA。** 事件回调在 UI 线程执行；不要在后台线程 / 其它线程里访问控件
  或修改属性，否则可能得到 `RPC_E_WRONG_THREAD`。库本身不做线程调度。
- 需要后台计算时，把要更新的数据先算好，再交回 UI 线程更新控件（例如使用 pywinrt
  的 `DispatcherQueue` 把更新排回 UI 线程）；不要在后台线程里写
  `output.text = ...`。
- 构建界面时用到的 `with` 栈是模块级状态，只在 UI 线程顺序构建时才是安全的；不要
  在多个线程里同时用 `with` 创建控件。
- `App.run()` 会阻塞直到窗口关闭，窗口关闭后消息循环退出。
- `_live` 会保留本次页面构建中创建过的包装元素（防止回调和 `selected_item` 还原
  失效）；局部清空并重建大量内容不会回收旧包装，长时间运行的高频重建页面要留意
  内存增长。

## 9. 常见坑

1. **回调没反应**：先看终端是否打印了 traceback。事件名写错会在构造控件时抛错；
   回调内部抛错则只会打印，不会让程序退出。事件名可用 §1 的 `dir()` 自省确认。
2. **初始值触发了回调**：`is_checked=True`、`value=...`、`text=...` 这类关键字初始值
   可能立刻触发回调；确保回调引用的控件已经创建，或加 `if x is None: return` 守卫。
3. **`nonlocal` 忘了写**：在回调里重新赋值外层数字/字符串/布尔值会得到
   `UnboundLocalError`（被捕获打印，界面不更新）。改用 `nonlocal` 或可变容器。
4. **循环晚绑定**：循环里的回调引用了循环变量而没有用默认参数固定，所有回调都会
   看到最后一次迭代的值。
5. **在 `TextChanged` 里改 `sender.text` 造成递归**：例如在输入框回调里重新格式化
   文本，会再次触发 `TextChanged`。用标志位在程序设置文本时跳过渲染，Gallery 的
   搜索框就用 `syncing_search` 标志避免重入。
6. **`sender` 不是原生对象**：`sender` 是包装对象，用 `sender.content` / `sender.text`
   / `sender.selected_item` 拿到 Python 值；需要原生 API 时用 `sender.native`。
7. **给 `selected_item` 赋值**：包装对象的 `selected_item` 只读，要改选中项请设置
   `.native.selected_item` 或 `.native.selected_index`。
8. **在 `with` 外创建的控件不会自动挂到布局**：构造函数不在任何 `with` 块中（且不在
   模板/内容槽里）时，它只会成为顶层元素或普通 Python 对象；动态添加控件请用
   `with 容器:` 或 `容器.children.append(...)`（后者需传原生对象）。
9. **后台线程改控件**：会触发线程错误或未定义行为；把更新排回 UI 线程。
10. **在回调里清空带边框 `StackPanel`**：用 `panel.children.clear()`，不要用
    `panel.native.children.clear()`（`native` 是外层 `Border`）。

更多症状与处理见 [11 排错与已知限制](11-troubleshooting.md)。

## 下一步

- 预置样式、颜色与主题画刷：[05 颜色、主题与样式](05-colors-theme-and-styles.md)
- 窗口、集成标题栏与 `App` 选项：[07 窗口、标题栏与应用](07-windows-titlebar-and-app.md)
- 图片、`FlipView` 与资源路径：[08 图片与资源](08-images-and-assets.md)
- 用 Minimal 冒烟测试验证修改：[09 测试与 Minimal](09-testing-and-minimal.md)
- 控件与布局：[04 控件总览与用法](04-controls.md)、[03 布局与列表](03-layout-and-repeaters.md)
- 文档首页：[docs/README.md](README.md)
