# 04 · 控件总览与用法

## 本章目标

读完本章，你可以：

- 知道 withui3 从顶层导出了哪些控件，以及每个控件适合放在什么场景；
- 为任意控件写出正确的声明代码（位置参数、关键字属性、子元素挂载）；
- 避开最常见的坑：内容被覆盖、包装元素错挂、`TextBox` 没有位置参数、`MenuFlyout` 挂错父元素等；
- 找到对应的 Minimal 最小示例，再跳到更细的章节。

> 先读：[02 声明式语法](02-declarative-syntax.md)。
> 布局细节在 [03 布局与列表](03-layout-and-repeaters.md)，颜色与尺寸简写在
> [05 颜色、主题与样式](05-colors-theme-and-styles.md)，事件与状态在
> [06 事件与状态](06-events-and-state.md)。本章只讲“有哪些控件、怎么写、注意什么”，
> 不重复讲透布局、配色和事件机制。

## 1. 先看约定

- 控件全部从 `withui3` 顶层导出，例如
  `from withui3 import Button, StackPanel, TextBlock`；完整列表见
  [`src/withui3/__init__.py`](../src/withui3/__init__.py) 的 `__all__`。
- 枚举从 `withui3.enums` 导入（`Orientation`、`HorizontalAlignment`、`Placement`、
  `SelectionMode`、`InfoBarSeverity`、`TickPlacement`、`SliderSnapsTo` 等）；
  `ItemsRepeater` 的布局声明从 `withui3.layouts` 导入；`ButtonStyle` 也在 `withui3`
  顶层导出（定义在 [`styles.py`](../src/withui3/styles.py)）。
- 只有部分控件接受位置参数，例如 `Button("保存")`、`TextBlock("正文")`、
  `MenuFlyoutItem("打开")`、`ListViewItem("第一项")`。其余控件（例如 `TextBox`、
  `InfoBadge`、`ProgressBar`）要全部写成关键字属性，例如 `TextBox(text="你好")`。
- 关键字参数直接对应 pywinrt 的 snake_case 属性，库不发明别名；事件写成
  `on_<原生事件>`，详见 [06 事件与状态](06-events-and-state.md)。
- 每个包装对象都保留 `native`：`button.native` 是原生
  `winrt.microsoft.ui.xaml.controls.Button`。只有需要 pywinrt 原生专属类型
  （如 `Stretch`、`ScrollBarVisibility`、`FontIconSource`）时才用它。
- 除 §2 的完整骨架外，本章其余代码块都是**片段**：默认假设已经导入了用到的控件
  与枚举，并且代码位于某个父元素的 `with` 块内（通常是一个 `StackPanel`）。
  需要完整窗口时看 §2 的骨架或 [01 入门](01-getting-started.md)。

## 2. 完整骨架：先跑起来

把下面的代码保存为 `controls_demo.py`（放在仓库根目录），然后在项目根运行
`uv run controls_demo.py`：

```python
from withui3 import App, Button, StackPanel, TextBlock
from withui3.enums import Backdrop, HorizontalAlignment, Orientation


def page() -> None:
    with StackPanel(
        orientation=Orientation.Vertical,
        spacing=10,
        max_width=480,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        output = TextBlock("还没点过。", foreground="@TextFillColorSecondaryBrush")

        def on_click(_sender, _args) -> None:
            output.text = "按钮被点击了！"

        Button("点我", on_click=on_click, horizontal_alignment=HorizontalAlignment.Left)


app = App(page)
app.window_title = "控件一章的骨架"
app.window_size = (520, 320)
app.window_backdrop = Backdrop.Mica
app.run()
```

这段骨架已经包含本章反复出现的三件事：

1. 页面用一个根 `StackPanel` 组织子控件；
2. `output = TextBlock(...)` 先创建，回调里再改 `output.text`；
3. 回调签名是 `(sender, args)`，`sender` 是 withui3 包装对象。

## 3. 控件总览

| 分类 | 控件 | 本章位置 |
|---|---|---|
| 文本 | `TextBlock`、`TextBox` | §4 |
| 按钮与选择 | `Button`、`RepeatButton`、`HyperlinkButton`、`ToggleButton`、`RadioButton`、`RadioButtons`、`DropDownButton`、`SplitButton`、`ToggleSplitButton` | §5 |
| 输入 | `CheckBox`、`ComboBox`、`ToggleSwitch`、`Slider`、`RatingControl`、`ColorPicker` | §6 |
| 集合与媒体 | `FlipView`、`GridView`、`ItemsRepeater`、`Image` | §7、§12 |
| 菜单 | `MenuFlyout`、`MenuFlyoutItem`、`MenuFlyoutSeparator` | §8 |
| 展开与列表 | `Expander`、`ListView`、`ListViewItem` | §9 |
| 导航、搜索与反馈 | `NavigationView`、`NavigationViewItem`、`NavigationViewItemHeader`、`NavigationViewItemSeparator`、`AutoSuggestBox`、`InfoBar`、`TitleBar` | §10 |
| 进度与徽标 | `ProgressBar`、`ProgressRing`、`InfoBadge` | §11 |
| 图标、形状与图片 | `FontIcon`、`Rectangle`、`Ellipse`、`Image` | §12 |
| 布局容器 | `Border`、`Grid`、`StackPanel`、`ScrollViewer` | §13（详链 03、05） |

`App`、`Backdrop`、`ButtonStyle`、对齐/方向/布局枚举也都在顶层导出，但它们不是控件：
`App` 见 [07 窗口、标题栏与应用](07-windows-titlebar-and-app.md)，样式见
[05 颜色、主题与样式](05-colors-theme-and-styles.md)。

## 4. 文本：TextBlock 与 TextBox

### 4.1 TextBlock：只读文本

`TextBlock` 是显示只读文字的控件：位置参数就是文字字符串（必须先是字符串）；
常用属性有 `font_size`、`foreground`、`text_wrapping`、`max_lines`、
`is_text_selection_enabled`、`character_spacing`、`padding` 等。

```python
with StackPanel(orientation=Orientation.Vertical, spacing=6):
    TextBlock("大号标题", font_size=28)
    TextBlock(
        "这段正文会在 360 像素宽的列内自动换行；超过两行时只显示前两行。",
        font_size=14,
        width=360,
        text_wrapping=True,
        max_lines=2,
        horizontal_alignment=HorizontalAlignment.Left,
    )
    TextBlock(
        "这段文字可以选中并复制。",
        foreground="@TextFillColorSecondaryBrush",
        is_text_selection_enabled=True,
    )
```

- `text_wrapping=True/False` 是库提供的布尔简写，会转换成原生 `TextWrapping`。
- 需要等宽字体时设置 `font_family`，传原生 `FontFamily`：
  `from winrt.microsoft.ui.xaml.media import FontFamily`，然后
  `TextBlock("a = 1", font_family=FontFamily("Consolas"))`。
- `TextBlock` 不接收子元素；把文字作为字符串传入即可。
- 颜色与 `@` 主题画刷的规则见 [05](05-colors-theme-and-styles.md)。

### 4.2 TextBox：可编辑文本

`TextBox` **没有位置参数**：初始文字要写成 `text="..."`。`header` 是原生 `object`
属性，库会自动把字符串装箱；`placeholder_text`、`max_length`、`is_read_only`、
`is_enabled` 等直接透传。`on_text_changed` 每次输入都会触发。

```python
with StackPanel(orientation=Orientation.Vertical, spacing=6):
    counter = TextBlock("0 / 20 个字符", foreground="@TextFillColorSecondaryBrush")

    def on_text_changed(sender, _args) -> None:
        counter.text = f"{len(sender.text)} / 20 个字符"

    TextBox(
        header="你的名字",
        placeholder_text="请输入名字",
        max_length=20,
        width=320,
        horizontal_alignment=HorizontalAlignment.Left,
        on_text_changed=on_text_changed,
    )
```

多行输入使用原生属性 `accepts_return=True`（回车换行）和 `text_wrapping=True`
（长行折行），并给出高度：

```python
TextBox(
    header="备注",
    placeholder_text="写一条备注，按 Enter 键换行",
    accepts_return=True,
    text_wrapping=True,
    min_height=110,
    width=420,
)
```

`TextBox` 是单内容控件的反例：它既不接受子元素，也没有 `content`。不要写
`with TextBox(): ...`，会抛“`TextBox` 不能包含子元素”。

## 5. 按钮与选择

### 5.1 Button 与三个常见变体

`Button` 是内容控件：位置参数是按钮内容（字符串或自定义元素）；`on_click` 绑定点击；
`style` 选择预置样式；`is_enabled=False` 禁用。

```python
Button("保存")
Button("强调操作", style=ButtonStyle.Accent)
Button("低调操作", style=ButtonStyle.Subtle)
Button("禁用", is_enabled=False)

with Button("带图标的按钮"):
    FontIcon(glyph="\ue74e")
```

- **RepeatButton**：按住不放会持续触发 `on_click`，适合步进类操作。
- **HyperlinkButton**：超链接按钮；`navigate_uri="https://example.com"` 会自动转成
  原生 `Uri`，`is_enabled=False` 可禁用。
- **ToggleButton**：带 `is_checked` 状态；可以在 `on_click` 里读
  `sender.is_checked`，也可以绑定 `on_checked` / `on_unchecked`。

```python
ToggleButton("静音", is_checked=False)
ToggleButton("默认开启", is_checked=True)
RepeatButton("按住不放", on_click=on_repeat)
HyperlinkButton("打开示例", navigate_uri="https://example.com")
```

> 字符串内容加一个 `FontIcon` 子元素时，库会自动把图标和文字并排。如果按钮内容
> 已经是自定义元素，再放 `FontIcon` 会替换掉原内容；需要自定义排版时，自己在
> `with Button():` 里写一个横向 `StackPanel`。

### 5.2 RadioButton 与 RadioButtons

`RadioButton` 是带 `is_checked` 的按钮，位置参数是文字；`on_checked` 在它被选中时
触发。`RadioButtons` 是成组容器：`items=[...]` 直接给字符串列表，或者把
`RadioButton` 作为子元素写进 `with RadioButtons(...)`；`header`、`selected_index`、
`max_columns`、`on_selection_changed` 都可以直接使用。

```python
def on_radio_selection(sender, _args) -> None:
    print(f"选中：{sender.selected_item}")


def on_radio_checked(sender, _args) -> None:
    print(f"选中：{sender.content}")


RadioButtons(
    header="背景颜色",
    items=["绿色", "黄色", "白色"],
    selected_index=0,
    max_columns=3,
    on_selection_changed=on_radio_selection,
)

with RadioButtons(header="字号"):
    RadioButton("小", is_checked=True, on_checked=on_radio_checked)
    RadioButton("中", on_checked=on_radio_checked)
    RadioButton("大", on_checked=on_radio_checked)
```

`RadioButtons` 的 `selected_item` 在 `items` 是字符串时返回拆箱后的 `str`；
选中项是包装元素时返回包装对象。

### 5.3 DropDownButton、SplitButton 与 ToggleSplitButton

三者都通过挂载 `MenuFlyout` 提供菜单，区别在点击行为：

- **DropDownButton**：点击按钮展开挂载的菜单；
- **SplitButton**：点击主体触发 `on_click`，点击右侧箭头展开菜单；
- **ToggleSplitButton**：点击主体触发 `on_click` 并切换 `is_checked`，箭头展开菜单。

```python
from withui3.enums import Placement

with (
    DropDownButton("导出格式"),
    MenuFlyout(placement=Placement.Bottom),
):
    MenuFlyoutItem("CSV")
    MenuFlyoutItem("JSON")


def on_primary(_sender, _args) -> None:
    output.text = "已执行默认操作"


with (
    SplitButton("执行", on_click=on_primary),
    MenuFlyout(placement=Placement.Bottom),
):
    MenuFlyoutItem("选项 1")
    MenuFlyoutItem("选项 2")

with (
    ToggleSplitButton("切换", on_click=on_primary),
    MenuFlyout(placement=Placement.Bottom),
):
    MenuFlyoutItem("选项 1")
```

普通 `Button` 同样可以挂 `MenuFlyout`，点击时展开；`MenuFlyout` 的挂载规则与菜单项
写法见 §8。

## 6. 输入类

### 6.1 CheckBox

位置参数是标签文字；两态用 `on_checked` / `on_unchecked`，三态再加
`is_three_state=True` 和 `on_indeterminate`。

```python
with StackPanel(orientation=Orientation.Vertical, spacing=8):
    state = TextBlock("未选中")

    def on_checked(_sender, _args) -> None:
        state.text = "已选中"

    def on_unchecked(_sender, _args) -> None:
        state.text = "未选中"

    def on_indeterminate(_sender, _args) -> None:
        state.text = "不确定"

    CheckBox("同意条款", on_checked=on_checked, on_unchecked=on_unchecked)
    CheckBox("默认选中", is_checked=True)
    CheckBox("禁用", is_enabled=False)
    CheckBox(
        "三态复选框",
        is_three_state=True,
        on_checked=on_checked,
        on_unchecked=on_unchecked,
        on_indeterminate=on_indeterminate,
    )
```

### 6.2 ComboBox

`items=[...]` 提供选项（字符串会自动装箱），`header`、`placeholder_text` 说明用途；
`selected_index` 设置初始选中项，`on_selection_changed` 里用 `sender.selected_item`
读取选中值。设置 `is_editable=True` 后可以输入列表外的内容，用 `on_text_submitted`
取 `sender.text`。

```python
def on_color_changed(sender, _args) -> None:
    print(f"选中的颜色：{sender.selected_item}")


ComboBox(
    header="颜色",
    placeholder_text="选择一种颜色",
    items=["蓝色", "绿色", "红色", "黄色"],
    max_width=200,
    on_selection_changed=on_color_changed,
)
```

也可以把**包装元素**作为子元素写进 `with ComboBox(header="颜色"):`，它们会进入
`items`；纯字符串选项请用 `items=[...]`。

### 6.3 ToggleSwitch

用 `is_on` 表示状态；`header`、`on_content`、`off_content` 是原生 `object` 属性，
传字符串即可；`on_toggled` 里读 `sender.is_on`。

```python
with StackPanel(orientation=Orientation.Vertical, spacing=8):
    state = TextBlock("状态：关")

    def on_toggled(sender, _args) -> None:
        state.text = f"状态：{'开' if sender.is_on else '关'}"

    ToggleSwitch(
        header="工作状态",
        on_content="工作中",
        off_content="未工作",
        on_toggled=on_toggled,
    )
```

### 6.4 Slider

`minimum` / `maximum` / `value` / `step_frequency` / `small_change` /
`tick_frequency` / `tick_placement` / `snaps_to` / `orientation` 都是原生属性；
`on_value_changed` 里读 `sender.value`。

```python
from withui3.enums import SliderSnapsTo, TickPlacement

with StackPanel(orientation=Orientation.Vertical, spacing=8):
    value_text = TextBlock("当前值：0")

    def on_value_changed(sender, _args) -> None:
        value_text.text = f"当前值：{sender.value}"

    Slider(
        header="音量",
        width=240,
        minimum=0,
        maximum=100,
        step_frequency=5,
        value=40,
        on_value_changed=on_value_changed,
    )
    Slider(
        width=200,
        tick_frequency=20,
        tick_placement=TickPlacement.Outside,
        snaps_to=SliderSnapsTo.StepValues,
        on_value_changed=on_value_changed,
    )
```

### 6.5 RatingControl

评分控件：`value` 是当前评分，`caption` 显示说明文字，`placeholder_value` 设置未评分
时的占位星数，`is_read_only=True` 只读；`on_value_changed` 里读 `sender.value`。

```python
with StackPanel(orientation=Orientation.Vertical, spacing=8):
    rating_text = TextBlock("当前评分：-1")

    def on_rating_changed(sender, _args) -> None:
        rating_text.text = f"当前评分：{sender.value}"

    RatingControl(
        caption="312 条评分",
        is_clear_enabled=False,
        on_value_changed=on_rating_changed,
    )
    RatingControl(placeholder_value=3)
    RatingControl(value=4, is_read_only=True)
```

### 6.6 ColorPicker

颜色选择器，属性全部是原生属性；`color_spectrum_shape` 传入
`ColorSpectrumShape.Box` 或 `ColorSpectrumShape.Ring`。

```python
from withui3.enums import ColorSpectrumShape

ColorPicker(
    color_spectrum_shape=ColorSpectrumShape.Box,
    is_more_button_visible=False,
    is_color_slider_visible=True,
    is_color_channel_text_input_visible=True,
    is_hex_input_visible=True,
    is_alpha_enabled=False,
)
```

## 7. 集合与媒体：FlipView、GridView、ItemsRepeater

### 7.1 FlipView

在 `with FlipView(...)` 里声明要翻页的子元素，它们进入 `items`。默认横向翻页；
`orientation=Orientation.Vertical` 会由库替换成纵向的 `ItemsPanel`。

```python
from pathlib import Path

assets = Path("examples/Minimal/assets")

with FlipView(max_width=400, height=270):
    Image(source=str(assets / "安徽交通广播.jpg"))
    Image(source=str(assets / "安徽生活广播.jpg"))
    Image(source=str(assets / "安徽音乐广播.jpg"))
```

> 示例假设从仓库根目录运行。自己的图片请用
> `Path(__file__).resolve()` 构造绝对路径；图片路径与解码规则见
> [08 图片与资源](08-images-and-assets.md)。

### 7.2 GridView

`GridView` 用 `with` 声明每个网格项（进入原生 `items`）；`selection_mode` 使用
`SelectionMode`，`on_selection_changed` 里用 `sender.selected_index`（`-1` 表示没选中）
或 `sender.selected_item`（选中的包装元素）。它适合中等规模的卡片网格。

```python
from pathlib import Path

assets = Path("examples/Minimal/assets")
images = [
    (str(assets / "安徽交通广播.jpg"), "安徽交通广播"),
    (str(assets / "安徽生活广播.jpg"), "安徽生活广播"),
    (str(assets / "安徽音乐广播.jpg"), "安徽音乐广播"),
]

with StackPanel(orientation=Orientation.Vertical, spacing=8):
    output = TextBlock("点击选择电台")

    def on_grid_selection(sender, _args) -> None:
        if sender.selected_index >= 0:
            output.text = f"正在收听：{images[sender.selected_index][1]}"

    with GridView(
        max_width=614,
        selection_mode=SelectionMode.Single,
        on_selection_changed=on_grid_selection,
    ):
        for source, title in images:
            with StackPanel(orientation=Orientation.Vertical, spacing=4):
                Image(source=source, width=160, height=160)
                TextBlock(title)
```

### 7.3 ItemsRepeater

`ItemsRepeater` 是数据驱动的重复器：`items` 是 Python 列表，`item_template` 是普通
Python 函数，函数里用 `with` 声明的顶层元素就是该项的外观；`layout` 决定排布。
修改 `items`、`item_template` 或 `layout` 之后要调用 `repeater.refresh()` 重建。

```python
from withui3.layouts import UniformGridLayout


def page() -> None:
    def card_template(item: str) -> None:
        with Border(
            width=150,
            padding=(12, 10, 12, 10),
            background="@CardBackgroundFillColorDefaultBrush",
            border_brush="@CardStrokeColorDefaultBrush",
            border_thickness=1,
            corner_radius=6,
        ):
            TextBlock(item, foreground="@TextFillColorPrimaryBrush")

    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        repeater = ItemsRepeater(
            items=["甲", "乙", "丙"],
            item_template=card_template,
            layout=UniformGridLayout(
                min_item_width=160,
                min_item_height=64,
                min_row_spacing=8,
                min_column_spacing=8,
            ),
        )
```

```python
repeater.items = ["甲", "乙"]
repeater.refresh()
```

- 模板函数创建的元素会被“捕获”到当前项里，不会挂到调用方的父容器；一个模板
  创建多个顶层元素时，库会自动用纵向 `StackPanel` 包起来。
- `withui3.layouts` 提供 `StackLayout`、`UniformGridLayout`、`FlowLayout`、
  `VariedImageSizeLayout`；四种布局的行为、间距与限制见
  [03 布局与列表](03-layout-and-repeaters.md)。
- 当前实现一次性创建全部项目元素，没有原生虚拟化/回收；数据量大时优先考虑
  `ListView` 或 `GridView`。

## 8. 菜单：MenuFlyout、MenuFlyoutItem、MenuFlyoutSeparator

`MenuFlyout` 是浮出菜单，**必须挂在支持 flyout 的控件里**：`Button`（以及它的子类
`DropDownButton`、`HyperlinkButton`、`RepeatButton`）和 `SplitButton`（以及
`ToggleSplitButton`）。把 `MenuFlyout` 写在按钮的 `with` 块里即可；写到
`StackPanel` 等其他父元素里会抛“不接受 flyout”。

```python
from withui3 import MenuFlyout, MenuFlyoutItem, MenuFlyoutSeparator
from withui3.enums import Placement

with Button("更多操作"):
    with MenuFlyout(placement=Placement.Bottom):
        MenuFlyoutItem("复制", on_click=on_copy)
        MenuFlyoutItem("重命名", on_click=on_rename)
        MenuFlyoutSeparator()
        MenuFlyoutItem("删除", on_click=on_delete)
```

- `MenuFlyoutItem` 的位置参数是菜单文字；点击触发 `on_click`，回调里
  `sender.text` 就是菜单文字。
- 菜单项带图标：在 `MenuFlyoutItem` 的 `with` 块里声明 `FontIcon`，它会写入原生
  `icon` 属性：

```python
with MenuFlyoutItem("保存", on_click=on_save):
    FontIcon(glyph="\ue74e")
```

- `MenuFlyoutSeparator()` 放在菜单项之间画分隔线；它没有内容。
- `placement` 使用 `withui3.enums.Placement`（`Bottom`、`Top`、`Left`、`Right`、
  `Auto` 等）。
- 也可以写成并列的 `with (Button(...), MenuFlyout(...)):`，效果相同。
- 示例里的 `on_copy`、`on_rename`、`on_delete`、`on_save` 是占位回调，替换成你自己的
  处理函数即可。

## 9. 展开与列表：Expander、ListView、ListViewItem

### 9.1 Expander

`header` 是原生 `object` 属性（字符串自动装箱）；`with` 块里的元素成为展开后的
`content`。`is_expanded` 控制初始展开状态。

```python
with Expander(
    header="高级选项",
    is_expanded=True,
    on_expanding=lambda sender, _args: print("正在展开"),
    on_collapsed=lambda sender, _args: print("已折叠"),
):
    TextBlock("展开后才会显示的内容。", text_wrapping=True)
```

> 把内容写进 `Expander` 的 `with` 块，不要内联写成 `content=TextBlock(...)`；
> 原因见本章“常见坑”。

### 9.2 ListView 与 ListViewItem

`ListView` 用 `with` 声明列表项（进入原生 `items`）；`ListViewItem` 的位置参数就是
该项显示的内容。`selection_mode` 使用 `SelectionMode`（`Single`、`Multiple`、
`Extended`、`None_`），`on_selection_changed` 里用 `sender.selected_item` 读取选中的
包装元素（没有选中时为 `None`）。

```python
with StackPanel(orientation=Orientation.Vertical, spacing=8):
    output = TextBlock("未选中任何项")

    def on_list_selection(sender, _args) -> None:
        item = sender.selected_item
        if item is None:
            output.text = "未选中任何项"
        else:
            output.text = f"已选中：{item.content}"

    with ListView(
        width=320,
        height=140,
        selection_mode=SelectionMode.Single,
        on_selection_changed=on_list_selection,
    ):
        ListViewItem("第一项")
        ListViewItem("第二项")
```

- 以代码选中某一项：用原生属性，例如 `list_view.native.selected_index = 0`
  或 `list_view.native.selected_item = item.native`（包装对象的 `selected_item`
  属性是只读的，不能直接赋值）。
- `ListViewItem` 没有 `icon` 属性；需要图标和文字时，把内容设为自定义元素：

```python
with ListViewItem():
    with StackPanel(orientation=Orientation.Horizontal, spacing=8):
        FontIcon(glyph="\ue80f")
        TextBlock("首页")
```

- 如果直接用 `ListView(items=["甲", "乙"])` 传字符串列表，`selected_item` 会返回字符串
  而不是 `ListViewItem`；需要 `.content` 时请用 `ListViewItem` 声明。

## 10. 导航、搜索与反馈

### 10.1 NavigationView

`NavigationView` 是原生导航外壳。`with` 块里：

- `NavigationViewItem`、`NavigationViewItemHeader`、`NavigationViewItemSeparator`
  自动进入 `menu_items`（左侧导航菜单）；
- 其他元素成为右侧内容区的 `content`（多次设置会替换，所以多个内容元素要包在
  一个 `StackPanel` / `Grid` 里）；
- `NavigationViewItem` 的位置参数是文字，`tag` 用来存自定义键；`with` 块里的
  `FontIcon` 成为图标，嵌套的 `NavigationViewItem` 进入下一级菜单。

```python
def on_nav_selected(sender, _args) -> None:
    item = sender.selected_item
    if isinstance(item, NavigationViewItem):
        print(f"选中的页面键：{item.tag}")


with NavigationView(
    pane_display_mode=NavigationViewPaneDisplayMode.Left,
    is_settings_visible=False,
    on_selection_changed=on_nav_selected,
):
    NavigationViewItemHeader("导航")
    with NavigationViewItem("首页", tag="home"):
        FontIcon(glyph="\ue80f")
    with NavigationViewItem("设置", tag="settings"):
        FontIcon(glyph="\ue713")
        NavigationViewItem("子页面", tag="settings-child")
    NavigationViewItemSeparator()

    with StackPanel(
        orientation=Orientation.Vertical,
        spacing=10,
        margin=(16, 16, 16, 16),
    ):
        TextBlock("这里是内容区", font_size=20)
```

- `sender.selected_item` 在选中项是 `NavigationViewItem` 时返回对应包装对象，
  `item.tag` 自动拆箱为字符串；不是导航项时忽略即可。
- 以代码切换选中项用 `nav.native.selected_item = item.native`（`None` 表示清空）。
- 常用原生属性：`pane_display_mode`（`NavigationViewPaneDisplayMode.Auto` / `Left` /
  `Top` / `LeftCompact` / `LeftMinimal`）、`is_settings_visible`、
  `is_back_button_visible`（`NavigationViewBackButtonVisible`）、`is_pane_open`、
  `open_pane_length`、`compact_mode_threshold_width`、`always_show_header`。
- 把导航固定成窗口外壳、与 `TitleBar` 和 Mica 配合的完整做法见
  [07 窗口、标题栏与应用](07-windows-titlebar-and-app.md) 和 `examples/Gallery`。

### 10.2 AutoSuggestBox

带建议下拉的搜索框。`placeholder_text`、`items=[...]`、`on_text_changed`、
`on_suggestion_chosen`、`on_query_submitted` 是最常用的部分。

```python
def on_search_changed(sender, _args) -> None:
    # 根据当前输入动态刷新建议项；赋值会清空并重新填入 items。
    sender.items = ["按钮", "文本块", "文本框"] if sender.text else []


def on_suggestion_chosen(_sender, args) -> None:
    print(f"选择了：{args.selected_item}")


def on_query_submitted(sender, args) -> None:
    query = args.query_text.strip() or sender.text.strip()
    print(f"搜索：{query}")


AutoSuggestBox(
    placeholder_text="搜索控件",
    width=320,
    on_text_changed=on_search_changed,
    on_suggestion_chosen=on_suggestion_chosen,
    on_query_submitted=on_query_submitted,
)
```

- `items=[...]` 在声明时提供初始建议；`on_text_changed` 里给 `sender.items` 赋新列表
  可以动态更新（传 `[]` 清空）。
- `on_suggestion_chosen` 的参数里有 `args.selected_item`；`on_query_submitted` 的参数
  里有 `args.query_text`。

### 10.3 InfoBar

页面内状态提示条：`title`、`message`、`severity`、`is_open`、`is_closable`。
`severity` 使用 `InfoBarSeverity.Informational` / `Success` / `Warning` / `Error`。

```python
from withui3.enums import InfoBarSeverity

InfoBar(
    title="保存成功",
    message="你的更改已写入本地文件。",
    severity=InfoBarSeverity.Success,
    is_closable=True,
    is_open=True,
)
```

`is_open` 控制显示/隐藏，`is_closable` 控制是否显示关闭按钮。`InfoBar` 也是内容
控件：`with InfoBar(...):` 里的子元素成为 `content`（例如放一个操作按钮）。

### 10.4 TitleBar

原生窗口标题栏控件。它**没有位置参数**，`title=` 等全部写成关键字；`with TitleBar(...):`
里的子元素（例如 `AutoSuggestBox`）成为它的 `content`。要让它成为真正的窗口标题栏，
必须同时设置 `App(page, extends_content_into_title_bar=True)`；页面里没有
`TitleBar` 时启动会抛 `RuntimeError`。

```python
with TitleBar(
    title="我的应用",
    is_pane_toggle_button_visible=True,
    is_back_button_visible=False,
    on_pane_toggle_requested=lambda sender, _args: print("切换导航窗格"),
):
    AutoSuggestBox(placeholder_text="搜索...", width=280)
```

标题栏的布局、配色、Mica 与最小窗口尺寸见
[07 窗口、标题栏与应用](07-windows-titlebar-and-app.md)。

## 11. 进度与徽标

### 11.1 ProgressBar

`value` / `minimum` / `maximum` 显示确定进度；`is_indeterminate=True` 进入不确定
模式（忽略数值）；`show_error=True` / `show_paused=True` 切换错误和暂停外观。

```python
with StackPanel(orientation=Orientation.Vertical, spacing=10):
    ProgressBar(value=65, minimum=0, maximum=100, width=240)
    ProgressBar(is_indeterminate=True, width=240)
    ProgressBar(value=40, show_error=True, width=240)
    ProgressBar(value=40, show_paused=True, width=240)
```

### 11.2 ProgressRing

`is_active` 启停动画；`is_indeterminate` 切换确定/不确定模式；确定模式下还可以声明
`value` / `minimum` / `maximum`。

```python
with StackPanel(orientation=Orientation.Horizontal, spacing=12):
    ProgressRing(is_active=True, width=36, height=36)
    ProgressRing(
        is_active=True,
        is_indeterminate=False,
        value=65,
        width=36,
        height=36,
    )
```

### 11.3 InfoBadge

用 `value=` 显示数字徽标；也可以传原生 `icon_source`（例如 `FontIconSource`）。

```python
from winrt.microsoft.ui.xaml.controls import FontIconSource

InfoBadge(value=7)

source = FontIconSource()
source.glyph = "\ue7ba"
InfoBadge(icon_source=source)
```

`FontIconSource` 来自 pywinrt，不是 withui3 的包装控件，所以需要从 `winrt` 导入并
构造；`icon_source` 只接受原生 `IconSource`。

## 12. 图标、形状与图片

### 12.1 FontIcon

`FontIcon(glyph="\ue74e")` 使用 Segoe Fluent Icons / Segoe MDL2 Assets 的字形码显示
图标。它最常作为图标子元素出现：

- 放进 `with Button("文字"):` 会和文字自动并排；
- 放进 `with MenuFlyoutItem("保存"):` 会成为菜单项图标；
- 放进 `with NavigationViewItem("首页", tag="home"):` 会成为导航项图标。

也可以单独放进布局里（如 §9.2 的 `ListViewItem` 示例）。字形码写错时通常显示为
空白或方框；从 WinUI 官方图标列表复制十六进制码即可。

### 12.2 Rectangle 与 Ellipse

两种形状都直接使用原生属性：`width`、`height`、`fill`、`stroke`、`stroke_thickness`。
`fill` 与 `stroke` 接受颜色字符串或 `@` 主题画刷。

```python
Rectangle(
    width=120,
    height=24,
    fill="@AccentFillColorDefaultBrush",
    stroke="@CardStrokeColorDefaultBrush",
    stroke_thickness=1,
    radius_x=4,
    radius_y=4,
)
Ellipse(width=48, height=48, fill="#0078D4")
```

### 12.3 Image

`source` 接受本地路径、`http(s)://` 等带 scheme 的 URI，以及原生 `ImageSource`；
`width` / `height` / `stretch` / 对齐由原生属性控制。`stretch` 使用 pywinrt 的
`Stretch` 枚举（不是 `withui3.enums` 的成员）。

```python
from pathlib import Path

from winrt.microsoft.ui.xaml.media import Stretch

Image(
    source=str(Path("examples/Minimal/assets/安徽交通广播.jpg")),
    width=240,
    height=160,
    stretch=Stretch.UNIFORM_TO_FILL,
    horizontal_alignment=HorizontalAlignment.Left,
)
```

- 相对路径按**当前工作目录**解析，不是按脚本所在目录；建议用
  `Path(__file__).resolve()` 构造绝对路径。
- 本地文件不存在会在构造时抛 `FileNotFoundError`；路径里的中文保留原样，不要自行
  做百分号编码。
- 图片在 `FlipView`、`GridView`、`ItemsRepeater` 模板里的用法与详细坑见
  [08 图片与资源](08-images-and-assets.md)。

## 13. 布局容器（索引）

本节只给索引，不展开：

| 容器 | 一句话 | 详细 |
|---|---|---|
| `Border` | 给单个子元素加背景、描边、圆角、内边距 | [03 布局与列表](03-layout-and-repeaters.md)、[05](05-colors-theme-and-styles.md) |
| `Grid` | 用 `rows` / `columns` 和 `grid_row` / `grid_column` 等附加属性排布（含跨行跨列） | [03](03-layout-and-repeaters.md) |
| `StackPanel` | 横向或纵向依次排列子元素；传入边框属性时自动外包一层 `Border` | [03](03-layout-and-repeaters.md)、[05 §7](05-colors-theme-and-styles.md) |
| `ScrollViewer` | 给超出视口的内容提供滚动；默认 `App` 已经在外层包了一个 | [03](03-layout-and-repeaters.md) |

`App` 默认 `scrollable=True`，会自动把页面根元素包进一个带 16 DIP 内边距的
`ScrollViewer`；固定外壳用 `App(page, scrollable=False)`，详见
[07 窗口、标题栏与应用](07-windows-titlebar-and-app.md)。

## 14. 与 Minimal 示例的对应关系

[`examples/Minimal`](../examples/Minimal/README.md) 是 Agent 用的最小示例集：
17 个 Python 文件、每个都是可独立运行的小应用、**不写注释和 docstring**。想知道某个
控件最短怎么写，先看对应文件；想交互式看效果，可以运行它：

```powershell
uv run "examples\Minimal\basic_input\button.py"
```

| 控件 | Minimal 示例文件 |
|---|---|
| `Button`（含 `ButtonStyle`、图标按钮、尺寸） | [basic_input/button.py](../examples/Minimal/basic_input/button.py) |
| `CheckBox`（两态、三态、默认选中、禁用） | [basic_input/check_box.py](../examples/Minimal/basic_input/check_box.py) |
| `ColorPicker` | [basic_input/color_picker.py](../examples/Minimal/basic_input/color_picker.py) |
| `ComboBox`（选择、可编辑、禁用） | [basic_input/combo_box.py](../examples/Minimal/basic_input/combo_box.py) |
| `DropDownButton` + `MenuFlyout` | [basic_input/drop_down_button.py](../examples/Minimal/basic_input/drop_down_button.py) |
| `HyperlinkButton` | [basic_input/hyperlink_button.py](../examples/Minimal/basic_input/hyperlink_button.py) |
| `RadioButton` / `RadioButtons` | [basic_input/radio_button.py](../examples/Minimal/basic_input/radio_button.py) |
| `RatingControl` | [basic_input/rating_control.py](../examples/Minimal/basic_input/rating_control.py) |
| `RepeatButton` | [basic_input/repeat_button.py](../examples/Minimal/basic_input/repeat_button.py) |
| `Slider` | [basic_input/slider.py](../examples/Minimal/basic_input/slider.py) |
| `SplitButton` + `MenuFlyout` | [basic_input/split_button.py](../examples/Minimal/basic_input/split_button.py) |
| `ToggleButton` | [basic_input/toggle_button.py](../examples/Minimal/basic_input/toggle_button.py) |
| `ToggleSplitButton` + `MenuFlyout` | [basic_input/toggle_split_button.py](../examples/Minimal/basic_input/toggle_split_button.py) |
| `ToggleSwitch` | [basic_input/toggle_switch.py](../examples/Minimal/basic_input/toggle_switch.py) |
| `FlipView` + `Image` | [collections/flip_view.py](../examples/Minimal/collections/flip_view.py) |
| `GridView` + `Image` | [collections/grid_view.py](../examples/Minimal/collections/grid_view.py) |
| `ItemsRepeater` + 四种布局 | [collections/item_repeater.py](../examples/Minimal/collections/item_repeater.py) |

以下控件暂没有独立的 Minimal 文件，请直接参考本章片段或 `examples/Gallery` 对应页面：
`TextBlock`、`TextBox`、`NavigationView` 系列、`AutoSuggestBox`、`InfoBar`、`TitleBar`、
`ProgressBar`、`ProgressRing`、`InfoBadge`、`Expander`、`ListView`、`ListViewItem`、
`MenuFlyout`（独立用法）、`MenuFlyoutItem`、`MenuFlyoutSeparator`、`Border`、`Grid`、
`StackPanel`、`ScrollViewer`、`FontIcon`、`Rectangle`、`Ellipse`、`Image`（独立用法）。

## 15. 常见坑速查

1. **包装元素不要当作参数内联构造。** 参数表达式会先于父元素构造求值；如果它是在
   某个父容器的 `with` 块里求值的，这个子元素会先被挂到外层父容器上。例如：

   ```python
   # 不推荐：TextBlock 会先被创建，并挂到当前 StackPanel 上
   Expander(header="详情", content=TextBlock("内容"))

   # 推荐：把内容写进 Expander 的 with 块
   with Expander(header="详情"):
       TextBlock("内容")
   ```

   同样的规则适用于 `Button(content=TextBlock(...))`、`ComboBox(items=[TextBlock(...)])`
   以及 `header=TextBlock(...)` 等所有“参数里放包装元素”的写法。要么像上面这样用
   `with` 块声明子元素，要么在没有外层 `with` 上下文的地方先创建好对象再传入。
2. **`TextBox` 没有位置参数**：写 `TextBox(text="初值")`，不要写 `TextBox("初值")`。
3. **装饰型 `StackPanel` 会改变 `padding` 的落点**：原生 `StackPanel` 支持 `padding`
   与 `background`；但一旦传 `border_brush` / `border_thickness` / `corner_radius`，
   withui3 会包一层 `Border`，`padding`、`background` 落在外层 `Border` 上。不需要包装
   时别传边框参数；需要精确控制时显式写 `with Border(...): with StackPanel(...):`。
   详见 [05 §7](05-colors-theme-and-styles.md)。
4. **Thickness 元组只能 1、2、4 个数字**：`(左, 上, 右, 下)` 是四元组的顺序；二元组
   表示 `(水平, 垂直)`；三元组会抛 `ValueError`。详见
   [05 颜色、主题与样式](05-colors-theme-and-styles.md)。
5. **单内容容器只保留最后一个子元素**：`Border`、`ScrollViewer`、`Expander`、`InfoBar`
   以及 `NavigationView` 的非菜单内容都是单个内容槽；多个子元素请先包进
   `StackPanel` / `Grid`。
6. **`MenuFlyout` 只能挂在支持 flyout 的控件上**（`Button` 及其子类、`SplitButton`
   及其子类）；挂到 `StackPanel` 等会抛 `TypeError`。
7. **`selected_item` 的类型不固定**：没有选中时是 `None`；选中项来自字符串列表时是
   `str`；选中项是包装元素时返回包装对象。使用前先判断，别直接访问属性。
8. **包装对象的 `selected_item` 是只读属性**：要改选中项，用
   `列表.native.selected_index = 0` 或 `nav.native.selected_item = item.native`。
9. **`on_*` 只对原生存在 `add_<事件>` 的名字生效**：名字写错会被当普通属性处理，
   构造控件时抛错；事件回调里的异常会被捕获并打印 traceback，不会让程序退出，但
   界面也不会更新。详见 [06 事件与状态](06-events-and-state.md)。
10. **`ItemsRepeater` 改完数据要刷新**：修改 `items` / `layout` / `item_template` 后
    调用 `refresh()`；直接赋值不会自动重建。
11. **`TitleBar` 没有位置参数**：`TitleBar(title="...")`；并且必须配合
    `App(page, extends_content_into_title_bar=True)` 使用。
12. **`Image.source` 的相对路径按当前工作目录解析**：用
    `Path(__file__).resolve()` 构造；缺失文件会在构造时抛 `FileNotFoundError`。

## 下一步

- 颜色、`@` 主题画刷、尺寸简写与 `ButtonStyle`：[05 颜色、主题与样式](05-colors-theme-and-styles.md)
- 事件绑定、闭包、动态增删控件与线程限制：[06 事件与状态](06-events-and-state.md)
- 窗口、标题栏、Mica 与最小窗口：[07 窗口、标题栏与应用](07-windows-titlebar-and-app.md)
- 图片路径、资源与 `FlipView` 细节：[08 图片与资源](08-images-and-assets.md)
- 布局与 `ItemsRepeater` 的四种布局：[03 布局与列表](03-layout-and-repeaters.md)
- 文档首页与阅读路线：[docs/README.md](README.md)
