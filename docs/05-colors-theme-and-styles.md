# 05 · 颜色、主题与样式

## 本章目标

读完本章，你可以：

- 用十六进制、颜色名或 `@` 主题资源画刷给控件上色，并知道什么时候该用哪一种；
- 用 `ButtonStyle`、尺寸简写和带边框的 `StackPanel` 快速做出统一的界面外观；
- 写出一张在浅色和深色系统主题下都清晰可读的卡片；
- 明白 Mica、`@` 画刷与标题栏配色在启动时解析、运行中不保证实时切换的边界。

> 先读：[02 声明式语法](02-declarative-syntax.md)（`with` 与属性写法）、
> [04 控件总览与用法](04-controls.md)（控件属性速查）。布局与 `GridLength` 细节见
> [03 布局与列表](03-layout-and-repeaters.md)，窗口标题栏配色见
> [07 窗口、标题栏与应用](07-windows-titlebar-and-app.md)。

> 本章 §9 是完整可运行脚本；其余代码块都是**片段**，默认已经导入用到的控件与
> 枚举，放在某个父元素的 `with` 块内阅读或使用。

## 1. 颜色写在哪、怎么写

库只对五个“画刷属性”做颜色字符串转换：`background`、`foreground`、`fill`、`stroke`、
`border_brush`。其它属性（例如 `requested_theme`、`color`）不会被转换。

可用的写法有三种：

1. 十六进制或颜色名；
2. `@ThemeBrushName` 主题资源画刷；
3. 原生 `Brush` 对象（例如渐变画刷）。

### 1.1 十六进制与颜色名

```python
TextBlock("白色文字", foreground="white")
TextBlock("标题", foreground="#005FB8")
TextBlock("半透明强调文字", foreground="#CC005FB8")  # AARRGGBB：0xCC 是 alpha
TextBlock("透明文字", foreground="transparent")

Border(
    background="#F3F3F3",
    border_brush="#CCCCCC",
    border_thickness=1,
    corner_radius=4,
)
Rectangle(width=120, height=40, fill="#FF4500", stroke="black", stroke_thickness=1)
```

规则以 [`src/withui3/_core.py`](../src/withui3/_core.py) 的 `_parse_color` 为准：

- `#RGB` 会逐位扩展成 `#RRGGBB`（`#F00` 等于 `#FF0000`）；
- `#RRGGBB` 是不带 alpha 的颜色；
- `#AARRGGBB` 把 **alpha 放在最前面**（不是 `#RRGGBBAA`）；
- 颜色名只有以下这些（不区分大小写，前后空白会被去掉）：
  `black`、`white`、`red`、`green`、`blue`、`yellow`、`orange`、`purple`、
  `gray` / `grey`、`lightgray` / `lightgrey`、`darkgray` / `darkgrey`、`silver`、
  `transparent`；
- 其它字符串（例如 `"#12345"`、`"rebeccapurple"`）会在构造时抛
  `ValueError: 无法识别的颜色`；
- 颜色字符串会被转成原生 `SolidColorBrush`，同一颜色值在库内复用缓存。

> 十六进制颜色是**固定颜色**，不会跟随系统深浅主题变化；想要跟随主题，请看下一节。

### 1.2 `@` 主题资源画刷

在颜色字符串前加 `@`，后面写 WinUI 主题资源的完整键名，例如
`foreground="@TextFillColorPrimaryBrush"`。库会通过
`Application.current.resources.lookup("TextFillColorPrimaryBrush")` 取出原生 `Brush`。
它引用的是 WinUI 的**主题资源**，因此应用以浅色或深色主题启动时，取到的是对应的
主题画刷。

```python
TextBlock("标题", foreground="@TextFillColorPrimaryBrush")
TextBlock("说明文字", foreground="@TextFillColorSecondaryBrush")

with Border(
    background="@CardBackgroundFillColorDefaultBrush",
    border_brush="@CardStrokeColorDefaultBrush",
    border_thickness=1,
    corner_radius=8,
    padding=(16, 12, 16, 12),
):
    with StackPanel(orientation=Orientation.Vertical, spacing=6):
        TextBlock("卡片标题", font_size=16, foreground="@TextFillColorPrimaryBrush")
        TextBlock(
            "正文使用主题画刷，在深浅主题下都会保持可读。",
            foreground="@TextFillColorSecondaryBrush",
            text_wrapping=True,
        )
```

使用 `@` 时必须注意：

- **只能在应用启动后的页面构建阶段使用。** 它依赖已经存在的 `Application.current`；
  在模块导入阶段或没有 WinUI 应用的纯 Python 脚本里解析会失败。
- 键名要写**完整的资源名**（区分大小写），写错会在构造控件时抛错；本章 §4 列出了
  常用键。
- `@` 只对那五个画刷属性生效；把 `"@..."` 传给非画刷属性不会被解析。
- `@` 画刷**不会**触发 §3 的“浅色背景自动 Light 子主题”规则。
- `@` 在属性被设置时解析一次，不是绑定一个会随运行中主题切换自动更新的表达式；
  主题切换的限制见 §8.3。

### 1.3 原生画刷对象（渐变等）

如果值不是字符串，库会原样交给原生属性。因此可以直接传原生画刷对象，例如
`LinearGradientBrush`。Gallery 的 [`theme.py`](../examples/Gallery/gallery/theme.py) 中
的 `gradient()` 就是构造 `LinearGradientBrush` + `GradientStop` 的小工具，
`hero_background()` / `hero_overlay()` 用它做随主题变化的首页渐变，可以作为参考。

## 2. 三个颜色写法的选择建议

| 你的目标 | 推荐写法 |
|---|---|
| 界面跟随系统浅色/深色主题 | `@` 主题资源画刷（§4） |
| 固定的品牌色、插画色、pastel 提示块 | 十六进制 / 颜色名（§1.1） |
| 渐变或运行时算出来的画刷 | 原生 `Brush` 对象（§1.3） |
| 给浅色固定背景配文字 | 显式深色十六进制文字，不要用主题文字画刷（§8.2） |

## 3. 浅色背景的“自动 Light 子主题”

为了少写“浅色卡片上的文字看不见”这类问题，库有一条自动规则（见
[`_core.py`](../src/withui3/_core.py) 的 `_set_prop` 与 `_is_light`）：

> 当 `background` 是一个**非 `@` 开头**的颜色字符串，且不是全透明、亮度足够高
> （加权亮度 > 0.72）时，库会把该元素的 `requested_theme` 设为 `ElementTheme.LIGHT`。
> 子元素会继承这个 Light 主题。

```python
# 浅色十六进制背景：该 Border 及其子元素切到 Light 主题，默认文字会变成深色
with Border(background="#E8F3FC", corner_radius=8, padding=(12, 8, 12, 8)):
    TextBlock("这里的默认文字会变成深色")

# @ 主题画刷：不触发强制切换，跟随应用主题
with Border(
    background="@CardBackgroundFillColorDefaultBrush",
    corner_radius=8,
    padding=(12, 8, 12, 8),
):
    TextBlock("这里跟随系统深浅主题")
```

边界条件：

- 只对 `background` 生效；`foreground`、`fill`、`border_brush` 不会触发；
- 只对字符串生效；原生画刷对象不会触发；
- `@...` 开头的画刷不会触发；
- `"transparent"`（alpha 为 0）不会触发；
- 之后通过属性赋值设置 `background`（例如 `preview.background = "#FF4500"`）时同样会
  走这条规则。

> 这条规则只是默认值兜底。如果你显式给子元素写了 `@TextFillColorPrimaryBrush`
> 这类**应用级**主题文字画刷，它在深色系统主题下仍然是浅色文字，落在固定浅色底上
> 可能看不清——固定浅色底请按 §8.2 显式配深色文字。

## 4. 常用主题资源速查

下表列出 Gallery 实际使用的主题资源键（来源：
[`examples/Gallery/gallery/theme.py`](../examples/Gallery/gallery/theme.py)）。
使用时在键名前加 `@`。

| 资源键 | 用途 | Gallery 常量（`theme.py`） |
|---|---|---|
| `TextFillColorPrimaryBrush` | 主要文字 | `TEXT_PRIMARY` |
| `TextFillColorSecondaryBrush` | 次要文字（说明、辅助信息） | `TEXT_SECONDARY` |
| `TextFillColorTertiaryBrush` | 第三级文字（分组标签、弱提示） | `TEXT_TERTIARY` |
| `CardBackgroundFillColorDefaultBrush` | 卡片/面板背景 | `SURFACE` |
| `LayerFillColorDefaultBrush` | 层背景（侧栏、次级表面） | `SURFACE_ALT`、`SIDEBAR_BACKGROUND` |
| `CardStrokeColorDefaultBrush` | 卡片描边 | `BORDER` |
| `DividerStrokeColorDefaultBrush` | 分隔线 | `DIVIDER` |
| `AccentTextFillColorPrimaryBrush` | 强调色**文字/图标**（放在普通表面上） | `ACCENT` |
| `AccentFillColorDefaultBrush` | 实心强调色**填充** | `ACCENT_FILL` |
| `AccentFillColorSecondaryBrush` | 强调色二级填充（悬停等） | `ACCENT_HOVER` |
| `AccentFillColorTertiaryBrush` | 强调色三级/柔和填充 | `ACCENT_SOFT` |
| `TextOnAccentFillColorPrimaryBrush` | 放在实心强调色上的文字 | `TEXT_ON_ACCENT` |

常见用法：

```python
TextBlock("页面标题", font_size=24, foreground="@TextFillColorPrimaryBrush")
TextBlock("补充说明", foreground="@TextFillColorSecondaryBrush", text_wrapping=True)

with Border(
    background="@CardBackgroundFillColorDefaultBrush",
    border_brush="@CardStrokeColorDefaultBrush",
    border_thickness=1,
    corner_radius=8,
    padding=(16, 12, 16, 12),
):
    TextBlock("卡片内容", foreground="@TextFillColorPrimaryBrush", text_wrapping=True)
```

### 强调色的三种角色

强调色资源分成“文字强调”和“填充”两套，**不能混用**：

- **文字/图标的强调色**：`@AccentTextFillColorPrimaryBrush`。用在普通表面（页面、
  卡片）上的强调文字、选中态文字、图标。它本身不是实心色块背景。
- **实心填充的强调色**：`@AccentFillColorDefaultBrush`（以及表示状态/层级的
  `AccentFillColorSecondaryBrush`、`AccentFillColorTertiaryBrush`）。用在进度条填充、
  色块、徽标背景等。
- **填充上的文字**：`@TextOnAccentFillColorPrimaryBrush`，放在强调色填充上保证对比度。

> 不要用 `@AccentTextFillColorPrimaryBrush` 当实心色块背景再配普通文字：它在浅色
> 主题下是深蓝、在深色主题下是浅蓝，都是为“当文字色”设计的，放在填充上对比度不
> 可靠。Gallery 统一用 `ACCENT_FILL` 做实心填充，`ACCENT` 只用于强调文字。

柔和强调填充的例子（Gallery 的计数徽标就是这样配的）：

```python
with StackPanel(
    background="@AccentFillColorTertiaryBrush",
    corner_radius=14,
    padding=(12, 5, 12, 5),
    horizontal_alignment=HorizontalAlignment.Left,
):
    TextBlock(
        "3 个示例",
        font_size=12,
        foreground="@TextOnAccentFillColorPrimaryBrush",
    )
```

## 5. ButtonStyle 与按钮外观

`ButtonStyle` 是 `withui3` 顶层导出的按钮预置样式（也定义在
[`src/withui3/styles.py`](../src/withui3/styles.py)）。它的值就是 WinUI 资源字典里的
样式 key：

| 枚举值 | 资源 key | 适用场景 |
|---|---|---|
| `ButtonStyle.Default` | `DefaultButtonStyle` | 默认按钮（通常无需显式传） |
| `ButtonStyle.Accent` | `AccentButtonStyle` | 页面主操作 |
| `ButtonStyle.Subtle` | `SubtleButtonStyle` | 次要操作、工具栏、链接感按钮 |

```python
from withui3 import Button, ButtonStyle

Button("默认")
Button("强调", style=ButtonStyle.Accent)
Button("低调", style=ButtonStyle.Subtle)
```

`style=` 的处理（[`_core.py`](../src/withui3/_core.py) 的 `_resolve_style`）：

- 如果传入的是原生 `Style` 对象，直接使用；
- 否则取枚举值（或字符串）作为 key，到 `Application.current.resources` 里查找并转成
  `Style`。所以 `style="AccentButtonStyle"` 也能查到，但推荐用枚举，避免拼错；
- 查找发生在控件构造时，同样要求已经启动 WinUI 应用（在页面函数里使用）。

除 `style` 外，按钮的外观还可以用原生属性微调，例如 `background`、`foreground`、
`border_brush`、`border_thickness`、`corner_radius`、`padding`、`font_size`。
给按钮换背景色时请同时显式指定合适的前景色，避免默认文字颜色与背景撞色。

## 6. 尺寸简写

### 6.1 Thickness：`margin`、`padding`、`border_thickness`

这三个属性接受数字或 1 / 2 / 4 元组（列表同样可用），库会转成四元组
`(左, 上, 右, 下)`：

| 你写的 | 含义 |
|---|---|
| `10` | 四边都是 10 |
| `(10,)` | 四边都是 10 |
| `(16, 12)` | 水平 16、垂直 12（左右 16，上下 12） |
| `(8, 4, 8, 0)` | 左 8、上 4、右 8、下 0 |

给 3 个值会抛 `ValueError: ... 需要 1、2 或 4 个数值`。需要更明确时也可以直接传
原生 `Thickness`（`from winrt.microsoft.ui.xaml import Thickness`，构造顺序
`Thickness(左, 上, 右, 下)`）。

```python
with Border(
    margin=(8, 0, 8, 0),
    padding=(16, 12),
    background="@CardBackgroundFillColorDefaultBrush",
    border_brush="@CardStrokeColorDefaultBrush",
    border_thickness=(0, 1, 0, 0),  # 只保留底边 1 像素
    corner_radius=8,
):
    TextBlock("四元组顺序是：左、上、右、下", padding=(4, 2, 4, 2))
```

### 6.2 `corner_radius`

传数字表示四角统一圆角（例如 `corner_radius=8`）。需要四角不同，可以传原生
`CornerRadius`：

```python
from winrt.microsoft.ui.xaml import CornerRadius

Border(
    background="@CardBackgroundFillColorDefaultBrush",
    corner_radius=CornerRadius(4, 12, 4, 12),  # 左上、右上、右下、左下
)
```

### 6.3 `App` 的 `content_padding`

`App(page, content_padding=16)` 只作用于默认自动添加的外层 `ScrollViewer`，接受数字
或 1 / 2 / 4 元组，规则与 Thickness 相同；直接传字符串会抛 `TypeError`。详见
[07 窗口、标题栏与应用](07-windows-titlebar-and-app.md)。

### 6.4 `Grid` 的 `GridLength` 与 `text_wrapping`

- `Grid(rows=..., columns=...)` 接受数字（像素）、`"*"` / `"2*"`（比例）、`"Auto"`
  （自适应）或原生 `GridLength`；子元素用 `grid_row`、`grid_column`、
  `grid_row_span`、`grid_column_span` 定位。详见
  [03 布局与列表](03-layout-and-repeaters.md)。
- `text_wrapping=True/False` 是布尔简写，会转成原生 `TextWrapping.WRAP` /
  `TextWrapping.NO_WRAP`；`TextBlock`、`TextBox` 都适用。

## 7. StackPanel 的“带边框”写法

### 7.1 机制

WinUI 3 原生 `StackPanel` 自身也支持 `background`、`padding`、边框与圆角。withui3 仍保留
一套统一的“装饰型”包装规则：只要给 `StackPanel` 传入以下任意一个属性——
`border_brush`、`border_thickness`、`corner_radius`——库就会把原生根换成“装饰型”：

```
外层 Border（wrapper.native）
└─ 内层 StackPanel（_inner，真正存放子元素）
```

属性分配规则（[`panels.py`](../src/withui3/panels.py)）：

- `orientation`、`spacing` 设到**内层** `StackPanel`；
- `background`、`padding`、`border_brush`、`border_thickness`、`corner_radius`、
  `width` / `height` / `margin` / 对齐等其余属性设到**外层** `Border`；
- 子元素追加到内层 `StackPanel.children`。

只写 `background` 和 `padding`、不传上述三个边框参数时，库不会包装，直接使用原生
`StackPanel`（原生就支持这两项）。因此简单的内边距面板不需要额外套 `Border`。

```python
with StackPanel(
    orientation=Orientation.Vertical,
    spacing=6,
    background="@CardBackgroundFillColorDefaultBrush",
    border_brush="@CardStrokeColorDefaultBrush",
    border_thickness=1,
    corner_radius=8,
    padding=(16, 12, 16, 12),
) as card:
    TextBlock("卡片标题", font_size=16, foreground="@TextFillColorPrimaryBrush")
    TextBlock(
        "卡片正文：orientation 与 spacing 作用在内层 StackPanel，"
        "背景、边框与 padding 落在包裹它的 Border 上。",
        foreground="@TextFillColorSecondaryBrush",
        text_wrapping=True,
    )

print(len(card.children))  # 2
```

### 7.2 `children` 始终指向真正的子元素集合

无论是普通 `StackPanel` 还是带边框的 `StackPanel`，`panel.children` 都指向真正存放
子元素的集合：带边框时是内层 `StackPanel` 的 `children`，普通时就是原生
`StackPanel.children`。因此可以统一用它检查、清空或重建：

```python
card.children.clear()
with card:
    TextBlock("重建后的第一项")
    TextBlock("重建后的第二项")
```

> 注意：带边框时 `card.native` 是**外层 `Border`**，所以不要写
> `card.native.children.clear()`（`Border` 没有 `children`）。清空请用
> `card.children.clear()`；或者像 Gallery 那样只用普通 `StackPanel` 作为会在运行时
> 重建的容器。动态重建的完整说明见
> [06 事件与状态](06-events-and-state.md)。

### 7.3 什么时候改用显式 `Border` + `StackPanel`

如果需要对“外层边框”和“内层内容面板”分别设置更多属性，或者需要多层背景/裁剪，
直接手写更清楚：

```python
with Border(
    background="@CardBackgroundFillColorDefaultBrush",
    border_brush="@CardStrokeColorDefaultBrush",
    border_thickness=1,
    corner_radius=8,
    padding=(16, 12, 16, 12),
):
    with StackPanel(orientation=Orientation.Vertical, spacing=6):
        TextBlock("显式的 Border + StackPanel")
```

普通 `StackPanel`（没有传入边框参数）可以直接写 `padding` 与 `background`，它们由
原生 `StackPanel` 接收。一旦传入任一边框参数，`padding` 就落在外层 `Border` 上；
若想完全控制边框层，显式写 `Border` + `StackPanel` 更直观。

## 8. 深色、Mica 与对比度经验

### 8.1 让 Mica 透出来

在已经定义 `page()` 的脚本里，用下面的片段打开 Mica（赋值要在 `app.run()` 之前）：

```python
app = App(page)
app.window_backdrop = Backdrop.Mica   # Backdrop.Acrylic 是亚克力；Backdrop.Default 不使用材质
app.run()
```

- Mica 只有在页面根元素**透明或使用 `@` 主题资源画刷**时才透得出来；根元素一旦
  写了不透明的 `background="#FFFFFF"` 或深色不透明背景，就会盖住材质。
- 典型做法（Gallery 的做法）是：`App(page, scrollable=False,
  extends_content_into_title_bar=True)`，根 `Grid` 的 `background` 用
  `"transparent"`，各个区域用 `@CardBackgroundFillColorDefaultBrush` /
  `@LayerFillColorDefaultBrush` 等主题画刷。完整做法见
  [07 窗口、标题栏与应用](07-windows-titlebar-and-app.md) 与
  [`examples/Gallery/README.md`](../examples/Gallery/README.md)。
- Mica 是 Windows 11 的材质；在不支持的系统（例如 Windows 10）上，背景设置会被
  静默忽略，应用仍能正常运行。

### 8.2 对比度经验

1. **强调文字用 `@AccentTextFillColorPrimaryBrush`，实心填充用
   `@AccentFillColorDefaultBrush`，填充上的文字用
   `@TextOnAccentFillColorPrimaryBrush`。** 三者不要互相顶替。
2. **固定 pastel 浅色底块显式写深色文字。** 例如 `background="#E8F3FC"` 配
   `foreground="#1B1B1B"` 或 `foreground="#005FB8"`。除了“自动 Light 子主题”的
   兜底外，显式指定深色前景最稳，尤其是在深色系统主题下。
3. **不要在固定浅色底上用 `@TextFillColor*` / `@AccentTextFillColorPrimaryBrush`
   当文字色。** 这些 `@` 画刷在控件构造时按**应用级**主题解析：深色系统主题下
   `TextFillColorPrimaryBrush` 是浅色文字，落在浅色底上会看不清。要么省略
   `foreground` 让默认文字继承 Light 子主题，要么显式写深色十六进制值。
4. **实心色块（图表条、进度填充、色块预览）用 `ACCENT_FILL` 这类填充色。**
   Gallery 的 `items_repeater.py`、`border.py`、`grid.py` 都做过这类区分，
   见 [`theme.py`](../examples/Gallery/gallery/theme.py) 的常量命名。
5. **带边框/背景的块尽量用主题画刷**（`@CardBackgroundFillColorDefaultBrush` +
   `@CardStrokeColorDefaultBrush`），这样深浅主题下都不需要分别调色。

### 8.3 主题切换的限制

- `@` 画刷是在**属性被设置（控件构造）时**通过 `resources.lookup` 解析出来的；
  标题栏按钮配色是在窗口启动（`SetTitleBar` 与 `activate()` 之后）按当前主题写入的。
- 因此：应用启动时系统是浅色还是深色，界面就按那一套主题构建。**运行期间切换
  Windows 深浅主题，不保证已经创建的控件和标题栏立即更新。** 需要一致外观时，
  切换主题后重新打开窗口最稳妥。
- Gallery 的首页 Hero 在构建时读取 `Application.current.requested_theme` 选择浅色/
  深色渐变（见 `theme.py` 的 `hero_background()` / `hero_overlay()`），同样是在
  页面构建时决定，而不是实时响应主题切换。
- 标题栏配色的具体写入方式与限制见
  [07 窗口、标题栏与应用](07-windows-titlebar-and-app.md)。

## 9. 完整示例：跟随主题的卡片

把下面的代码保存为 `theme_card.py`（放在仓库根目录），运行
`uv run theme_card.py`。它演示：根透明以透出 Mica、主题卡片、强调文字、实心强调
填充 + `TextOnAccent` 文字、固定 pastel 浅底配显式深色文字，以及两种按钮样式。

```python
from withui3 import App, Border, Button, ButtonStyle, StackPanel, TextBlock
from withui3.enums import Backdrop, HorizontalAlignment, Orientation


def page() -> None:
    with StackPanel(
        orientation=Orientation.Vertical,
        spacing=12,
        max_width=520,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        TextBlock(
            "跟随主题的卡片",
            font_size=24,
            foreground="@TextFillColorPrimaryBrush",
        )

        # 主题卡片：背景、描边和文字都来自主题资源，深浅主题下自动适配。
        with Border(
            background="@CardBackgroundFillColorDefaultBrush",
            border_brush="@CardStrokeColorDefaultBrush",
            border_thickness=1,
            corner_radius=8,
            padding=(20, 16, 20, 16),
        ):
            with StackPanel(orientation=Orientation.Vertical, spacing=8):
                TextBlock(
                    "示例卡片",
                    font_size=18,
                    foreground="@TextFillColorPrimaryBrush",
                )
                TextBlock(
                    "正文使用次要文字画刷，较长时会在卡片内自动换行。",
                    foreground="@TextFillColorSecondaryBrush",
                    text_wrapping=True,
                )
                TextBlock(
                    "这是一段强调色文字。",
                    foreground="@AccentTextFillColorPrimaryBrush",
                )
                with StackPanel(orientation=Orientation.Horizontal, spacing=8):
                    Button("强调操作", style=ButtonStyle.Accent)
                    Button("低调操作", style=ButtonStyle.Subtle)

        # 实心强调色块：填充用 AccentFillColorDefaultBrush，文字用 TextOnAccent。
        with Border(
            background="@AccentFillColorDefaultBrush",
            corner_radius=8,
            padding=(16, 10, 16, 10),
        ):
            TextBlock(
                "实心强调色填充 + TextOnAccent 文字",
                foreground="@TextOnAccentFillColorPrimaryBrush",
            )

        # 固定 pastel 浅色底：显式写深色文字，保证深色系统主题下仍可读。
        with Border(
            background="#E8F3FC",
            corner_radius=8,
            padding=(16, 10, 16, 10),
        ):
            TextBlock("固定浅色底块，显式深色文字", foreground="#1B1B1B")


app = App(page)
app.window_title = "主题与配色示例"
app.window_size = (640, 460)
app.window_backdrop = Backdrop.Mica
app.run()
```

## 10. 常见坑

1. **`@` 画刷在模块导入阶段不能用**：它需要 `Application.current`。把它写进
   `page()` 里（或页面调用的函数里），不要在模块顶层构造控件。
2. **alpha 位置**：`#AARRGGBB`，不是 `#RRGGBBAA`。`#CC005FB8` 是 alpha=0xCC 的
   蓝色。
3. **颜色名有限**：只支持 §1.1 列出的名字，其它 CSS 颜色名会抛 `ValueError`。
4. **自动 Light 子主题只对 `background`、非 `@` 的浅色字符串生效**；不要指望
   `fill`、`foreground` 或 `@` 画刷自动切换。
5. **固定浅底别配主题文字画刷**：深色系统主题下 `@TextFillColor*` 解析为浅色文字，
   会看不清；显式写深色十六进制值。
6. **别把 `ACCENT`（文字强调色）当实心填充**：用 `ACCENT_FILL` /
   `@AccentFillColorDefaultBrush`。
7. **Tuple 长度**：Thickness 简写只接受 1、2、4 个数字；四元组顺序是左、上、右、下。
8. **装饰型包装会改变 `padding` 的落点**：只写 `background` / `padding` 时使用原生
   `StackPanel`；传了 `border_brush` / `border_thickness` / `corner_radius` 后会包一层
   `Border`，`padding` 落在外层 `Border` 上。
9. **装饰型 `StackPanel.native` 是 `Border`**：`.children` 仍指向真实子元素集合；
   清空用 `panel.children.clear()`，不要用 `panel.native.children`。
10. **`ButtonStyle` 依赖资源查找**：在页面函数里使用；要自定义样式可以传原生
    `Style` 对象。
11. **主题切换不是实时的**：`@` 画刷与标题栏配色在启动时解析并写入，运行中切换
    系统主题后请重新打开窗口确认外观。
12. **Mica 被不透明根背景挡住**：根元素用 `transparent` 或 `@` 主题画刷。
13. **`App(content_padding="16")` 不接受字符串**：传数字或 1/2/4 元组。

更多排错条目见 [11 排错与已知限制](11-troubleshooting.md)。

## 下一步

- 事件、回调与动态重建界面：[06 事件与状态](06-events-and-state.md)
- 窗口、集成标题栏、Mica 与最小窗口：[07 窗口、标题栏与应用](07-windows-titlebar-and-app.md)
- 控件属性速查：[04 控件总览与用法](04-controls.md)
- 布局与尺寸的完整说明：[03 布局与列表](03-layout-and-repeaters.md)
- Gallery 如何用主题画刷实现深浅主题适配：[`examples/Gallery/README.md`](../examples/Gallery/README.md)
- 文档首页：[docs/README.md](README.md)
