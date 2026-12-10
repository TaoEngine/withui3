# WithUI3

用声明式方式在 Python 中编写 WinUI 3 界面。

WithUI3 是 [pywinrt](https://pywinrt.readthedocs.io/) 的一层薄封装：控件仍然是原生
WinUI 3 控件，属性名、枚举值和事件都直接沿用 WinRT 投影，只是把“建对象 → 设属性
→ 挂到父节点”这三个动作压缩成了 `with` 块和关键字参数。

```python
from withui3 import App, Button, StackPanel, TextBlock
from withui3.enums import Backdrop, Orientation


def page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        TextBlock("你好，WithUI3")
        Button("点我")


app = App(page)
app.window_title = "你好 WithUI3"
app.window_size = (480, 320)
app.window_backdrop = Backdrop.Mica
app.run()
```

## 环境

- Windows 10 1809+ / Windows 11
- Python 3.13+
- [uv](https://docs.astral.sh/uv/)
- WinUI 3 运行时由 `winrt-Microsoft.WindowsAppRuntime.Bootstrap` 自动引导；
  机器上需要安装 Windows App Runtime（`initialize(ON_NO_MATCH_SHOW_UI)` 会在缺失时提示）

```powershell
uv sync
uv run "examples\Controls\Basic Input\Button\Button.py"
```

## 写法

### 元素树用 `with` 搭

元素在构造时会自动挂到当前 `with` 块的父元素上，挂到哪里由父元素决定：

```python
with StackPanel(spacing=8):          # 子元素 → children
    Button("普通按钮")                # 字符串 → content
    with Button():                   # 控件 → content
        TextBlock("按钮里的文字")

with DropDownButton("菜单"):
    FontIcon(glyph="\ue715")         # 已有文字时，图标和文字自动并排
    with MenuFlyout(placement=Placement.Bottom):
        MenuFlyoutItem("选项 1")      # → MenuFlyout.items
        with MenuFlyoutItem("选项 2"):
            FontIcon(glyph="\ue715")  # 图标 → MenuFlyoutItem.icon
```

顶层元素会自动成为窗口内容；如果有多个顶层元素，`App` 会用纵向 `StackPanel`
把它们包起来，再放进一个可滚动的 `ScrollViewer`（默认 16 DIP 内边距）。

### 属性就是原生属性名

关键字参数直接映射到 pywinrt 的 snake_case 属性；没有别名、没有转换表：

```python
Button("强调色按钮", style=ButtonStyle.Accent)
Button("填满宽度", horizontal_alignment=HorizontalAlignment.Stretch)
Button("限制尺寸", max_width=240, max_height=240)
Slider(minimum=500, maximum=1000, step_frequency=10, value=800)
```

`content`、`header` 这类原生 `Object` 属性会自动装箱；`items=[...]` 里的字符串
也会自动装箱，列表项可以是字符串或 WithUI3 元素。

### 颜色与尺寸简写

```python
TextBlock("标题", foreground="white", padding=10)
Button("强调", background="#0078D4", foreground="white")
Rectangle(fill="#FF4500", stroke="black", stroke_thickness=1)
Border(
    background="#F3F3F3",
    border_brush="#CCCCCC",
    border_thickness=1,
    corner_radius=4,
)
```

- `background` / `foreground` / `fill` / `stroke` / `border_brush` 接受
  `#RGB`、`#RRGGBB`、`#AARRGGBB` 或 `white` / `black` / `red` 等颜色名
- `margin` / `padding` / `border_thickness` / `corner_radius` 传数字表示四边一致
- `text_wrapping=True` / `False` 直接控制换行
- 浅色 `background` 会自动把该元素设为 Light 主题，避免深色主题下默认白字
  落在浅色卡片上看不见

### 事件用 `on_*`

事件名去掉 `on_` 就是原生事件名（`on_click` → `add_click`）：

```python
def on_click(sender, args) -> None:
    sender.content = "点过了"

Button("点我", on_click=on_click)
```

回调里的 `sender` 是 WithUI3 包装对象，而不是裸 WinRT 对象。这样
`sender.content`、`sender.text`、`sender.selected_item` 拿到的是 Python 值
（字符串已拆箱），`sender.is_checked`、`sender.value` 等仍直接转发到原生属性。
回调异常会被捕获并打印 traceback，不会穿回原生层。

### 枚举

示例按 WinUI Gallery 的 PascalCase 写，库在 `withui3.enums` 里做了门面：

```python
Orientation.Vertical / Horizontal
HorizontalAlignment.Stretch
Placement.Bottom
ColorSpectrumShape.Box
SliderSnapsTo.StepValues
TickPlacement.Outside
SelectionMode.Single / Multiple / Extended
Backdrop.Mica / Acrylic / Default
```

### 按钮风格

```python
from withui3.styles import ButtonStyle

Button("默认")
Button("强调", style=ButtonStyle.Accent)
Button("低调", style=ButtonStyle.Subtle)
```

`ButtonStyle` 的值就是 WinUI 资源字典里的 key（`AccentButtonStyle` 等）。

### ItemsRepeater 与布局

```python
from withui3.layouts import FlowLayout, StackLayout, UniformGridLayout

ItemsRepeater(
    items=items,
    item_template=card_template,   # def card_template(item): with Border(...): ...
    layout=UniformGridLayout(
        min_item_width=108,
        min_item_height=108,
        min_row_spacing=12,
        min_column_spacing=12,
    ),
)
```

- `item_template` 是普通 Python 函数；函数里用 `with` 搭出来的顶层元素就是该数据项
- `withui3.layouts` 提供 `StackLayout`、`UniformGridLayout`、`FlowLayout`、
  `VariedImageSizeLayout`
- `StackLayout` / `UniformGridLayout` 用原生面板排列；`FlowLayout` /
  `VariedImageSizeLayout` 是 Python 侧近似实现（分别用 `VariableSizedWrapGrid`
  和两列 `StackPanel`），行为接近但**不是** WinUI Gallery 里的自定义虚拟化布局
- 修改 `items` / `layout` / `item_template` 后调用 `repeater.refresh()` 重建；
  直接给 `items` 赋值不会自动刷新
- 当前实现会一次性创建全部项目元素，没有做原生 ItemsRepeater 的虚拟化与回收；
  500 条的 Gallery 示例可以跑，但不是 O(1) 内存

## 控件

当前实现覆盖 `examples/Controls` 用到的控件：

`TextBlock`、`StackPanel`、`Grid`、`Border`、`ScrollViewer`、`Button`、
`RepeatButton`、`HyperlinkButton`、`DropDownButton`、`SplitButton`、
`ToggleSplitButton`、`ToggleButton`、`CheckBox`、`RadioButton`、`RadioButtons`、
`ComboBox`、`Slider`、`ToggleSwitch`、`RatingControl`、`ColorPicker`、`TextBox`、
`FlipView`、`GridView`、`ItemsRepeater`、`Image`、`Rectangle`、`Ellipse`、
`MenuFlyout`、`MenuFlyoutItem`、`FontIcon`。

新增控件通常只需要在 `src/withui3/controls.py` 里声明三件事：原生类型、
位置参数挂到哪个属性、子元素挂到哪个集合。

### 图片与 FlipView

```python
with FlipView(max_width=400, height=270, orientation=Orientation.Vertical):
    Image(source="examples/static/安徽交通广播.jpg")
```

- `Image.source` 接受相对路径、绝对路径和 `http(s)://` 等带 scheme 的 URI；
  相对路径按当前工作目录解析。
- 本地图片会转成 `file:///` URI。**不做百分号编码**：Windows App SDK 的
  `BitmapImage` 读不了编码后的中文路径，会静默触发 `ImageFailed`。
- `FlipView` 原生没有 `Orientation` 属性；`orientation=Orientation.Vertical`
  会替换成纵向的 `ItemsPanel`，选中项/滚动仍然可用。

## 示例与验证

`examples/Controls` 下每个 `.py` 都是一个可以单独运行的小应用：

```powershell
uv run "examples\Controls\Basic Input\CheckBox.py"
```

看不到窗口的环境（CI、远程会话）可以打开冒烟模式：

```powershell
$env:WITHUI3_SMOKE_EXIT_MS = "900"     # 启动后自动关窗
$env:WITHUI3_SMOKE_INTERACT = "1"      # 用代码触发第一个可交互控件
uv run "examples\Controls\Basic Input\CheckBox.py"
```

仓库自带一键冒烟脚本，会启动全部示例、检查退出码、stderr、`SMOKE:` 标记，
以及图片是否真的解码成功：

```powershell
uv run python tests\smoke_examples.py
```

## 目录

```
src/withui3/
  _core.py      # 元素基类、with 上下文栈、属性/事件/内容挂载
  _app.py       # Bootstrap → Application → Window → 页面，窗口尺寸/Mica/冒烟
  controls.py   # 控件声明
  panels.py     # 布局容器
  enums.py      # 枚举门面
  styles.py     # 按钮风格
tests/
  smoke_examples.py
```

## 限制

- 只支持 Windows；`App.run()` 会阻塞在 WinUI 消息循环里。
- 不写 `.xaml` 文件，全部界面由 Python 构建。
- 控件构造必须在 `App.run()` 触发的页面函数里（Windows App SDK Bootstrap 之后），
  模块导入阶段只能 import，不能实例化控件。
- `sender` 是包装对象；如果需要原生对象，用 `sender.native`。
