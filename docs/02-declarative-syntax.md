# 02 · 声明式语法：用 with 搭元素树

## 本章目标

看懂并写出 withui3 的核心语法：控件在 `with` 块里创建的那一刻就自动挂到父元素；位置参数、关键字参数和子元素如何分流；怎样用 `with` 构造复合控件；怎样用普通 Python 函数复用界面片段；多个顶层元素会被如何处理；以及 `on_*` 事件与常用简写的全貌。读完本章，你应该能独立读懂 Gallery 里大多数页面代码的结构。

## 你将学会

- 用 `with` 块声明父子关系，知道 `children`、`content`、`flyout`、`icon` 四条挂载路径；
- 正确使用位置参数、关键字参数，并在创建后读写控件属性；
- 用 `with` 构造“图标 + 文字”的按钮、带 `MenuFlyout` 的按钮、`Expander` 等复合控件；
- 把重复的界面拆成普通 Python 辅助函数，并知道函数里的控件挂到了哪里；
- 预测多个顶层元素的包装结果；
- 认识 `on_*` 事件写法和颜色、Thickness、枚举等常用简写，知道去哪一章查细节。

## 1. 先跑起来：一个计数器

在仓库根新建 `counter.py`，写入下面这个完整脚本，然后 `uv run counter.py`：

```python
from withui3 import App, Button, ButtonStyle, StackPanel, TextBlock
from withui3.enums import Orientation


def page() -> None:
    count = 0

    with StackPanel(orientation=Orientation.Vertical, spacing=12):
        output = TextBlock("当前计数：0", font_size=24)

        def add_one(_sender, _args) -> None:
            nonlocal count
            count += 1
            output.text = f"当前计数：{count}"

        def reset(_sender, _args) -> None:
            nonlocal count
            count = 0
            output.text = "当前计数：0"

        with StackPanel(orientation=Orientation.Horizontal, spacing=8):
            Button("加 1", on_click=add_one)
            Button("重置", on_click=reset, style=ButtonStyle.Subtle)


if __name__ == "__main__":
    app = App(page)
    app.window_title = "计数器"
    app.window_size = (420, 280)
    app.run()
```

窗口里有一个显示计数的 `TextBlock`，下面是一排“加 1”和“重置”按钮。点“加 1”，数字加一；点“重置”，回到 0。这段代码已经包含了本章要讲的所有核心语法：

- `with StackPanel(...):` 搭出了一个纵向容器，缩进里的元素自动成为它的子元素；横向按钮那一排是嵌套在内部的第二个 `StackPanel`。
- `output = TextBlock("当前计数：0", font_size=24)` 既把文字放进了界面，也把**包装对象**保存在变量 `output` 里；回调里写 `output.text = ...`，界面立刻更新。
- `count` 是普通的 Python 变量，由 `add_one` / `reset` 闭包共享；`nonlocal` 让回调可以修改它。
- `on_click=add_one` 把点击事件绑到一个普通函数上。回调的两个参数是 `(sender, args)`：这里用 `_sender` / `_args` 表示先不关心。
- 点击按钮时 `page()` **不会**重新运行：界面是通过修改属性更新的。这也是下一章布局与[第 06 章事件与状态](06-events-and-state.md)的共同基础。

下面把每一块拆开讲。

## 2. `with` 块：控件在创建的那一刻挂到父元素

withui3 最核心的规则只有一句：**一个控件在构造时，如果当前有一个正在进行的 `with` 块，它就会自动交给这个块对应的父元素；否则它就是一个顶层元素。**

```python
# 片段：只用于理解挂载时机，放进 page() 里也成立
with StackPanel(orientation=Orientation.Vertical, spacing=8):
    TextBlock("我会自动成为 StackPanel 的子元素")
    saved = TextBlock("保存到变量不会改变挂载结果，我仍然在 StackPanel 里")

# 这里 with 已经结束，再构造的控件不会进入上面的 StackPanel
TextBlock("我在 with 外构造，是一个顶层元素")
```

所以写 withui3 代码时，思路不是“先创建控件，再把它加到面板上”，而是直接**把构造语句写进父元素的 `with` 块里**。变量名只是之后访问控件用的；赋值本身不等于挂载。

### 父元素怎么接纳子元素

不同父元素能接纳的子元素类型不同。`Element` 基类（在 [`_core.py`](../src/withui3/_core.py)）按下面的优先级决定去向：

| 子元素 | 父元素 | 去向 | 写法示例 |
| --- | --- | --- | --- |
| `MenuFlyout` | 支持 flyout 的控件：`Button` 及其子类（`RepeatButton`、`HyperlinkButton`、`DropDownButton`），以及 `SplitButton` / `ToggleSplitButton` | 父元素的 `flyout` 属性 | `with Button("更多操作"): with MenuFlyout(): ...` |
| `FontIcon` | 有图标槽的控件（`MenuFlyoutItem`、`NavigationViewItem`） | 父元素的 `icon` 属性 | `with NavigationViewItem("首页"): FontIcon(glyph="\ue80f")` |
| `FontIcon` | 已经有字符串 `content` 的控件（例如 `Button("保存")`） | 自动组合成一个横向 `StackPanel`（图标 + 文字，间距 8），作为新的内容 | `with Button("保存"): FontIcon(glyph="\ue74e")` |
| 任意子元素 | 用子元素集合的容器：`StackPanel`、`Grid` → `children`；`ComboBox`、`RadioButtons`、`FlipView`、`GridView`、`ListView`、`MenuFlyout`、`AutoSuggestBox` → `items`；`NavigationViewItem` → `menu_items` | 追加到集合末尾 | `with StackPanel(): TextBlock("子元素")` |
| 任意子元素 | 只有单个内容槽的容器/控件：`Border` → `child`；`ScrollViewer` → `content`；`Button`、`Expander`、`TitleBar`、`InfoBar`、`ListViewItem` 等 → `content` | 设为内容；**同一个槽再放一个就会替换掉前一个** | `with Border(): TextBlock("唯一的孩子")` |
| 其它情况 | 不能包含子元素的对象，例如 `TextBlock` 里再塞控件 | 抛出 `TypeError` | `TextBlock("文字")` 不能再放子元素 |

几个值得记住的特例：

- **`NavigationView`** 在基类规则之外做了定制：`NavigationViewItem`、`NavigationViewItemHeader`、`NavigationViewItemSeparator` 进入它的 `menu_items`，**其它子元素成为它的页面内容**（`content`，同样只保留最后一个）；把 `MenuFlyout` 放进 `NavigationView` 会报错。典型写法见第 07 章和 Gallery 外壳。
- **`Button` 与 `FontIcon`** 是唯一会自动“图标 + 文字”组合的场景，而且只当按钮已有**字符串**内容时才组合。如果你写 `with Button(): FontIcon(...)`，结果只是把按钮内容设成这个图标，不再有文字；如果同时写 `Button("保存")` 又在 `with` 里放 `TextBlock(...)`，那就会用 `TextBlock` 整体替换掉字符串内容（见“常见坑”）。
- **字符串内容 vs 控件内容**：`Button("保存")` 是把字符串直接设为 `content`；`with Button(): TextBlock("保存")` 是把一个 `TextBlock` 控件设为 `content`。两种写法二选一，不要同时用。
- **`Border`、`ScrollViewer`、`Expander`、`TitleBar` 都是单内容槽**。需要多个子元素时，先放进一个 `StackPanel` 或 `Grid`，再把这个容器交给它们。

## 3. 位置参数、关键字参数与属性读写

### 位置参数：最多一个

每个控件最多接受一个位置参数，它映射到该控件的“主属性”：

- `TextBlock("你好")` 写入 `text`（位置参数必须是字符串）；
- `Button("保存")`、`CheckBox("接收通知")`、`ListViewItem("第一项")`、`NavigationViewItem("首页")` 等写入 `content`。注意 `Expander` 的位置参数同样写入 `content`（展开后的内容），它的标题要用 `header="..."`；`TitleBar` 则没有位置参数，标题写成 `title="..."`。

大多数控件没有主属性，不接受位置参数，统一用关键字：`TitleBar(title="我的应用")`、`Slider(minimum=0, maximum=100, value=40)`、`StackPanel(orientation=Orientation.Vertical, spacing=8)`。如果你给一个不接受位置参数的类传了位置参数，会得到 `TypeError`（“……不接受位置参数”）。各控件是否接受位置参数，以 [04 控件](04-controls.md) 为准。

### 关键字参数：直接写原生属性名

关键字参数就是 pywinrt 的 snake_case 原生属性名，没有别名或另一套转换表：

```python
# 片段：假设写在 page() 的 with 块或任意父元素中
TextBlock("副标题", font_size=14, foreground="@TextFillColorSecondaryBrush", text_wrapping=True)
Button("强调按钮", style=ButtonStyle.Accent, min_width=160)
CheckBox("接收邮件提醒", is_checked=True)
Slider(minimum=0, maximum=100, step_frequency=10, value=40)
```

`width`、`height`、`margin`、`horizontal_alignment`、`opacity` 等布局/外观属性来自 WinUI 的基类，所有元素都能用；`font_size`、`text_wrapping` 属于 `TextBlock`；`minimum`、`value` 属于 `Slider`。不确定某个属性叫什么时，查 pywinrt 的原生名称，或在 [04 控件](04-controls.md) 里找对应控件。

构造时，库会**先绑定事件、再设置关键字属性**。因此像 `CheckBox(..., is_checked=True, on_checked=...)` 这样的初始值也可能触发回调，写初始化逻辑时要注意（见第 06 章和 [11 排错与已知限制](11-troubleshooting.md)）。

### 创建之后：用变量读写属性

`with ... as name:` 和普通赋值都会拿到同一个**包装对象**。之后读写属性会转发到原生控件：

```python
output.text = "新的文字"
button.is_enabled = False
slider.value = 42
check_box.is_checked = True
```

`element.native` 是底层的 pywinrt 原生对象，需要调用未封装的 API 时使用它；平时不需要。包装对象上还有几个方便的 Python 视图属性：`.content`（返回你设置的 Python 值）、`.text`、`.selected_item`、`.tag` 等，细节在 [06 事件与状态](06-events-and-state.md)。

> 小陷阱：构造时写错关键字会直接报错；但**创建之后**用 `element.属性 = 值` 赋值时，如果原生控件没有这个属性，库会把它当成普通 Python 属性保存在包装对象上，界面不会变化。例如把 `foreground` 拼成 `foregroud`，赋值可能“成功”却毫无效果。遇到“改了没反应”，先核对原生属性名。

### 对象属性、样式与值转换

一些细节库已经替你处理：

- **字符串装箱**：`content`、`header`、`tag`、`on_content`、`off_content` 这类原生 `object` 属性，库里会自动把字符串装箱；`items=["苹果", "香蕉"]` 这样的字符串列表也可以直接传给 `ComboBox`、`RadioButtons` 等。
- **子元素优先用 `with` 块声明**：需要给内容槽（`content` / `child`）传控件时，用 `with` 块包住它，或者像 `FontIcon` 那样使用专门的挂载规则；不要把 `TextBlock(...)` 这类包装元素的构造直接内联在参数里（原因见本节结尾与“常见坑”）。
- **`style`**：`Button("确定", style=ButtonStyle.Accent)` 会去 WinUI 资源字典里取 `AccentButtonStyle`；`ButtonStyle` 从 `withui3` 或 `withui3.styles` 导入，值有 `Default`、`Accent`、`Subtle`。
- **`navigate_uri`**：`HyperlinkButton("文档", navigate_uri="https://learn.microsoft.com/")` 会自动把字符串转成 `Uri`。
- **枚举**：`withui3.enums` 提供 PascalCase 门面（如 `Orientation.Vertical`、`HorizontalAlignment.Stretch`、`Placement.Bottom`、`Backdrop.Mica`），值仍是原生枚举成员。没有门面的枚举（如 `Stretch`、`ScrollBarVisibility`、`ScrollMode`）从对应的 `winrt` 模块直接导入；第 04、05、08 章会按控件给出。

> **为什么参数里不要内联构造元素？** Python 会先计算函数参数，再调用构造函数。`Expander(header=TextBlock("高级选项"))` 里的 `TextBlock(...)` 会在这行代码所处的 `with` 上下文里先被创建——如果这行写在一个父容器的 `with` 块中，这个 `TextBlock` 会先被挂到外层父容器上，界面里就可能出现两份或位置不对。需要给控件配子元素时，用 `with` 块声明；完整说明与推荐写法见 [04 控件](04-controls.md) 的“常见坑速查”。

## 4. 用 `with` 构造复合控件

叶子控件（`TextBlock`、`Button` 的纯文字形式等）直接调用即可；需要给控件塞子元素时，用 `with` 把它变成“构造器”：

```python
from withui3 import (
    App,
    Button,
    Expander,
    FontIcon,
    MenuFlyout,
    MenuFlyoutItem,
    MenuFlyoutSeparator,
    StackPanel,
    TextBlock,
)
from withui3.enums import Orientation, Placement


def page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=12):
        with Button("保存"):
            FontIcon(glyph="\ue74e")          # 已有文字 → 图标与文字并排显示

        with Button("更多操作"):
            with MenuFlyout(placement=Placement.Bottom):
                MenuFlyoutItem("复制")
                MenuFlyoutSeparator()
                MenuFlyoutItem("删除")

        with Expander(header="高级选项", is_expanded=False) as advanced:
            TextBlock("展开后看到的内容。", text_wrapping=True)

        # with 结束后变量仍然有效：可以直接修改控件属性
        advanced.is_expanded = True


if __name__ == "__main__":
    app = App(page)
    app.window_title = "复合控件"
    app.window_size = (480, 360)
    app.run()
```

这里演示了三种复合：

1. **图标按钮**：`Button("保存")` 的内容是字符串，随后的 `FontIcon` 会被库自动包成一个横向 `StackPanel`（图标 + 文字，间距 8），再设为按钮内容。`MenuFlyoutItem`、`NavigationViewItem` 的 `FontIcon` 则进入它们的 `icon` 槽，由原生控件负责绘制。
2. **按钮 + 菜单**：`with Button("更多操作"):` 里放 `MenuFlyout`，因为 `Button` 支持 flyout，菜单会挂到按钮的 `flyout` 属性上。`MenuFlyout` 的子元素进入 `items`；`MenuFlyoutItem("复制")` 把字符串写进 `text`，`MenuFlyoutSeparator()` 不需要内容。
3. **`Expander` 与 `as` 变量**：`with Expander(...) as advanced:` 既构造了带内容槽的控件，又把包装对象交给 `advanced`。退出 `with` 后变量仍然指向这个控件，可以继续改属性（这里把初始折叠状态改为展开）。

`with ... as name` 返回的就是包装对象本身，所以嵌套 `with` 里的变量在块结束后都能继续使用——这是后面在回调里更新界面的基础。

## 5. 用普通函数拆分和复用

`with` 的父元素上下文是一个“当前栈”。这意味着**在 `with` 块里调用一个普通 Python 函数，函数内部构造的控件会自动挂到调用处的父元素上**。因此可以把重复的界面片段抽成辅助函数：

```python
from withui3 import App, Border, Button, CheckBox, StackPanel, TextBlock
from withui3.enums import HorizontalAlignment, Orientation


def section(title: str) -> None:
    """在当前 with 父元素中追加一个分区标题和分隔线。"""
    with StackPanel(orientation=Orientation.Vertical, spacing=4):
        TextBlock(title, font_size=18)
        Border(height=1, background="@DividerStrokeColorDefaultBrush")


def page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=20):
        section("账户")
        Button("登录", horizontal_alignment=HorizontalAlignment.Left)

        section("通知")
        CheckBox("接收邮件提醒")
        CheckBox("接收推送通知")


if __name__ == "__main__":
    app = App(page)
    app.window_title = "辅助函数"
    app.window_size = (420, 340)
    app.run()
```

`section` 没有接收“父元素”参数，也不需要返回控件：它在被调用时正处于外层的 `with StackPanel(...)` 上下文中，所以它创建的 `StackPanel` 自动成为外层 `StackPanel` 的子元素；它内部的两个 `TextBlock` / `Border` 又成为内层 `StackPanel` 的子元素。函数返回后，最外层的正文继续用原来的父元素。

几条实用规则：

- 辅助函数**要在 `with` 块里调用**，它的“根”控件才会挂到期望的父元素；在 `with` 外调用会变成顶层元素（见下一节）。
- 辅助函数可以接收数据参数、返回包装对象（比如返回创建好的按钮供调用者修改），也可以调用其它辅助函数。
- 需要复用带状态的小组件时，可以让辅助函数创建并返回一个包装对象，或者像计数器那样把回调与控件都放在同一个函数里。更复杂的状态组织见 [06 事件与状态](06-events-and-state.md)。
- 辅助函数里构造控件仍然必须在 `page()` 被调用期间：函数定义可以放在模块顶层，但不要在模块导入时就执行构造。

## 6. 多个顶层元素会怎样

`page()` 返回后，库会收集所有**不在任何 `with` 块里创建的**元素，称为顶层元素：

- 一个都没有：启动时报错“页面没有创建任何元素”；
- 只有一个：直接作为页面根元素；
- 多于一个：库会自动把它们按创建顺序放进一个新建的纵向 `StackPanel`（默认方向、间距为 0），再把这个 `StackPanel` 作为根元素。

```python
from withui3 import App, TextBlock


def page() -> None:
    TextBlock("第一行（顶层元素 1）")
    TextBlock("第二行（顶层元素 2）")


if __name__ == "__main__":
    app = App(page)
    app.window_title = "多个顶层元素"
    app.window_size = (360, 200)
    app.run()
```

这两个 `TextBlock` 会被自动包进一个没有间距的纵向 `StackPanel`。如果你的界面需要间距、背景或对齐，**自己显式写一个根容器**（`StackPanel`、`Grid` 等）更清晰：

```python
# 片段：推荐的单根写法
def page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        TextBlock("第一行")
        TextBlock("第二行")
```

自动包装只影响“顶层有几个根”，不会改变父子规则；默认 `App(page)` 还会在这之上套页面级 `ScrollViewer`（`scrollable=False` 时则不套），详见 [01 入门](01-getting-started.md) 与 [07 窗口、标题栏与应用](07-windows-titlebar-and-app.md)。

## 7. 常用简写速览

withui3 在把值写给原生属性前会做几项方便书写的转换。这里先建立印象，完整细节在对应章节：

| 写法 | 行为 | 例子 | 详见 |
| --- | --- | --- | --- |
| 颜色字符串 | `background` / `foreground` / `fill` / `stroke` / `border_brush` 接受 `#RGB`、`#RRGGBB`、`#AARRGGBB` 或 `"white"`、`"black"`、`"red"` 等颜色名，转成 `SolidColorBrush` | `foreground="white"`、`background="#F3F3F3"` | [05 章](05-colors-theme-and-styles.md) |
| `@` 主题画刷 | 以 `@` 开头的字符串按名称在应用资源里查找 WinUI 主题画刷，随系统深浅主题切换 | `foreground="@TextFillColorPrimaryBrush"` | [05 章](05-colors-theme-and-styles.md) |
| Thickness 简写 | `margin` / `padding` / `border_thickness`：数字＝四边一致；1 元组＝同数字；2 元组＝（水平, 垂直）；4 元组＝（左, 上, 右, 下）；列表也可用 | `padding=16`、`padding=(16, 12)`、`margin=(16, 8, 16, 8)` | [03 章](03-layout-and-repeaters.md)、[05 章](05-colors-theme-and-styles.md) |
| `corner_radius` 数字 | 数字表示四角使用相同圆角 | `corner_radius=8` | [05 章](05-colors-theme-and-styles.md) |
| `text_wrapping` 布尔 | `True` → 换行（`TextWrapping.WRAP`）；`False` → 不换行 | `text_wrapping=True` | [04 章](04-controls.md) |
| Grid 轨道与附加属性 | `rows` / `columns` 接受数字（像素）、`"*"` / `"2*"`（比例）、`"Auto"`（自适应）；子元素写 `grid_row`、`grid_column`、`grid_row_span`、`grid_column_span` | `Grid(rows=("Auto", "*"), columns=(160, "*"))` | [03 章](03-layout-and-repeaters.md) |
| `ButtonStyle` | `Default` / `Accent` / `Subtle` 对应 WinUI 资源里的按钮样式 | `Button("确定", style=ButtonStyle.Accent)` | [05 章](05-colors-theme-and-styles.md) |
| `on_*` 事件 | `on_click=handler` 绑定原生 `Click` 事件，回调签名 `(sender, args)` | `Button("点我", on_click=handler)` | [06 章](06-events-and-state.md) |

> 浅色字面量 `background`（如 `"#EEF2F6"`、`"white"`）会触发一项额外处理：库会把该元素设为浅色（Light）子主题，避免在深色系统主题下默认白字落到浅色卡片上看不见。`@` 主题画刷不会触发这项逻辑。浅色背景仍然建议配显式深色文字或改用主题画刷，原因和做法见 [05 章](05-colors-theme-and-styles.md)。

## 8. 事件语法：先认识 `on_*`

事件用 `on_<事件名>=可调用对象` 声明：`on_click` 对应原生 `add_click`，`on_text_changed` 对应 `add_text_changed`，依此类推。只有原生对象确实存在 `add_<名字>` 时，这个关键字才会被当成事件；否则它就是一个普通属性。例如 `ToggleSwitch` 的 `on_content` / `off_content` 是开关两侧的文字，不是事件，因为原生没有 `add_on_content`。

```python
# 片段：假设已导入 Button，并写在 page() 中
def handle_click(sender, args) -> None:
    sender.content = "点过了"

Button("点我", on_click=handle_click)
```

- 回调的签名是 `(sender, args)`。`sender` 是 withui3 的**包装对象**（不是裸 WinRT 对象）：`sender.content`、`sender.text` 返回 Python 值，`sender.is_checked` 等其它属性转发到原生；确实需要原生对象时用 `sender.native`。`args` 是原生事件参数。
- 回调里抛出的异常会被库捕获并打印 traceback，**不会**传回 WinUI 导致进程退出。所以界面可能看似正常，但 stderr 里有报错——排查时别忽略终端。
- 事件在初始关键字属性之前绑定，所以初始值（如 `is_checked=True`）也可能触发回调。需要区分“用户操作”和“初始化”时，可以用一个标志位标记正在初始化，或者在初始化完成后再设置初始值。

回调里怎么更新界面、怎么组织多个控件的状态、`selected_item` / `tag` 的返回值细节，都在 [06 事件与状态](06-events-and-state.md)。

## 9. 常见坑

- **挂载只发生在构造时。** 在 `with` 结束后才创建（或用循环之外的方式构造）的控件不会自动回到那个父元素；务必把构造语句写进对应的 `with` 块，或作为父元素的 `content` / `items` 参数传入。
- **单内容槽会被替换。** `Border`、`ScrollViewer`、`Button`、`Expander`、`TitleBar` 等只有一个内容槽；连续放两个子元素只会留下最后一个。需要多个子元素时先包一个 `StackPanel` 或 `Grid`。`FontIcon` + 字符串内容是唯一会自动组合的例外。
- **叶子控件塞子元素会报 `TypeError`。** `TextBlock` 没有子元素槽；`MenuFlyout` 只能挂到支持 flyout 的按钮类控件上。
- **变量赋值不等于挂载。** `leaked = TextBlock("...")` 在 `with` 里构造时仍会挂上去；在 `with` 外构造则成为顶层元素。判断依据永远是“构造时是否在 `with` 上下文中”。
- **创建后属性名拼错不一定会报错。** 构造关键字写错会直接抛错；`element.属性 = 值` 写错时可能只是在包装对象上存了个 Python 属性。界面没变化时先核对属性名。
- **多个顶层元素会被自动包成无间距的 `StackPanel`。** 需要间距或外观时，显式写根容器。
- **`Button("保存")` 与 `with Button(): ...` 只能二选一。** `Button("保存")` 后又在 `with` 里放 `TextBlock` 会替换掉文字；想保留“图标 + 文字”就用 `FontIcon`（库会组合）。
- **不要把包装元素的构造内联到参数里。** 例如在 `with StackPanel(...):` 里写 `Expander(header=TextBlock("标题"))`，`TextBlock(...)` 会先被创建并挂到外层 `StackPanel` 上。子元素用 `with` 块声明，详见 [04 控件](04-controls.md)。
- **不要在模块顶层实例化控件。** 模块导入时 Windows App SDK 还没引导，也没法解析 `@` 主题画刷。模块顶层只放 `import`、常量、数据和函数定义（详见 [01 入门](01-getting-started.md) 与 [11 排错与已知限制](11-troubleshooting.md)）。
- **改了 Python 变量，界面不会自动变。** 界面只在属性被写入（或列表刷新）时更新；`count += 1` 之后记得写 `output.text = ...`。

## 下一步

现在你理解了元素树是怎么搭起来的。下一章进入布局：[03 布局与响应式](03-layout-and-repeaters.md)，学习如何让这些控件在窗口里排得整齐、随窗口自适应。

## 相关文档

- [01 入门：安装、第一个窗口与运行](01-getting-started.md)
- [03 布局与响应式](03-layout-and-repeaters.md)
- [04 控件](04-controls.md)
- [05 颜色、主题与样式](05-colors-theme-and-styles.md)
- [06 事件与状态](06-events-and-state.md)
- [11 排错与已知限制](11-troubleshooting.md)
- [返回文档首页](README.md)
