# 03 · 布局与响应式：StackPanel、Grid、Border、ScrollViewer 与 ItemsRepeater

## 本章目标

读懂 WinUI 的布局规则在 withui3 里怎么写：父容器给每个子元素一个“槽位”，子元素用对齐、固定尺寸和边距决定自己怎么填。学完本章，你能熟练使用 `StackPanel`、`Grid`、`Border`、`ScrollViewer` 四个布局/容器控件，用 `ItemsRepeater` 从 Python 列表生成列表与卡片网格，并写出随窗口宽度自适应的界面。同时你会清楚本库当前实现的边界，不踩“想当然”的坑。

## 你将学会

- `HorizontalAlignment` / `VerticalAlignment` 与 `Stretch` 在父容器里到底怎样生效；
- `StackPanel` 的纵向/横向排布、`spacing`，以及“带边框的 `StackPanel`”内部如何被包装；
- `Grid` 的 `rows` / `columns` 简写、`row_spacing` / `column_spacing`、`grid_row` / `grid_column` / 跨度附加属性；
- `Border` 的背景、描边、圆角与内边距，以及“只能有一个子元素”的规则；
- `ScrollViewer` 的滚动条可见性、内容布局与嵌套注意点；
- `ItemsRepeater` 的模板、`refresh()` 和四种布局（`StackLayout`、`UniformGridLayout`、`FlowLayout`、`VariedImageSizeLayout`）的真实行为与限制；
- 用拉伸、换行与多列网格写出响应式界面，并了解 Gallery 的自适应外壳做法。

> 本章示例使用 `@CardBackgroundFillColorDefaultBrush` 这类主题画刷，让界面在浅色和深色系统主题下都保持可读。`@` 资源、颜色简写与对比度的完整说明见 [05 颜色、主题与样式](05-colors-theme-and-styles.md)；这里先用起来即可。

## 1. 布局模型：父元素给槽位，子元素决定怎么填

WinUI 的布局是“父容器测量并安排子元素”。你可以先记住这条简化规则：

1. 父容器先决定给每个子元素多大的**槽位**（例如 `Grid` 的单元格、`StackPanel` 的可用宽度或高度）；
2. 子元素先算出自己需要的尺寸（由内容、`width` / `height`、`max_width` 等共同决定）；
3. 子元素再按 `horizontal_alignment` / `vertical_alignment` 决定在槽位里**拉伸填满**还是**靠边/居中**，`margin` 在槽位内向外留白。

每个元素都可以写这些通用属性：

| 属性 | 常用值 | 作用 |
| --- | --- | --- |
| `horizontal_alignment` | `HorizontalAlignment.Stretch`（默认）、`Left`、`Center`、`Right` | 在横向槽位里填满、靠左、居中或靠右 |
| `vertical_alignment` | `VerticalAlignment.Stretch`（默认）、`Top`、`Center`、`Bottom` | 在纵向槽位里填满、靠上、居中或靠下 |
| `width` / `height` | 数字（DIP） | 固定尺寸；覆盖“按内容”的默认行为 |
| `min_width` / `max_width` / `min_height` / `max_height` | 数字（DIP） | 给尺寸加边界，常用于限制正文阅读宽度 |
| `margin` | 数字或 1/2/4 元组 | 元素**外侧**的留白，计入父容器的布局 |

关键点是：**对齐要放在“父容器实际给了空间”的方向上才有意义。**

- `StackPanel` 在排列方向上按子元素自身所需尺寸依次排开，不会在排列方向上拉伸子元素；在交叉方向上，子元素可以 `Stretch` 或靠边/居中。例如垂直 `StackPanel` 里子元素可以填满宽度、靠左/靠右，但 `vertical_alignment=Center` 通常看不出效果（因为槽位高度就等于内容高度）。
- 在 `Grid` 的单元格里，行高与列宽由 `Grid` 决定，子元素默认 `Stretch` 填满整个单元格；只有设置了对齐或固定宽高，它才只占单元格的一部分。
- `Border` 的 `padding` 是**内侧**留白（内容与边框之间），`margin` 是外侧留白。

下面这个完整示例让三个色块在固定高度的容器里分别靠上、居中、靠下：

```python
from withui3 import App, Border, StackPanel, TextBlock
from withui3.enums import HorizontalAlignment, Orientation, VerticalAlignment


def page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=12):
        with Border(
            background="@LayerFillColorDefaultBrush",
            border_brush="@CardStrokeColorDefaultBrush",
            border_thickness=1,
            corner_radius=6,
            height=110,
            padding=8,
        ):
            with StackPanel(orientation=Orientation.Horizontal, spacing=8):
                for label, alignment in (
                    ("靠上", VerticalAlignment.Top),
                    ("居中", VerticalAlignment.Center),
                    ("靠下", VerticalAlignment.Bottom),
                ):
                    with Border(
                        width=90,
                        height=32,
                        background="@AccentFillColorDefaultBrush",
                        corner_radius=4,
                        vertical_alignment=alignment,
                    ):
                        TextBlock(
                            label,
                            foreground="@TextOnAccentFillColorPrimaryBrush",
                            horizontal_alignment=HorizontalAlignment.Center,
                            vertical_alignment=VerticalAlignment.Center,
                        )


if __name__ == "__main__":
    app = App(page)
    app.window_title = "对齐演示"
    app.window_size = (460, 300)
    app.run()
```

外层 `Border` 的高度固定为 110，内部横向 `StackPanel` 就有了确定的高度；三个小 `Border` 高度都是 32，再分别设 `vertical_alignment`，于是出现靠上、居中、靠下的三种位置。把小色块的 `TextBlock` 在自身内部居中，又用到了它所在 `Border` 的槽位。

> 默认的 `App(page)` 会把页面包进一个可纵向滚动的 `ScrollViewer`。在纵向滚动方向上，内容拿到的是“无限高”的测量空间并自然撑开，所以**纵向的 `Stretch` 或 `*` 行需要你把容器的高度定下来**（设 `height`，或用 `App(page, scrollable=False)` 自己做固定外壳）才会按预期分配。横向相反：自动滚动容器的水平滚动是关闭的，宽度受窗口约束，所以横向的 `Stretch` 和 `*` 列可以直接用。

## 2. StackPanel：一维排列

`StackPanel` 把子元素按创建顺序排成一行或一列：

- `orientation`：`Orientation.Vertical`（默认）从上到下，`Orientation.Horizontal` 从左到右；
- `spacing`：相邻子元素之间的间距（默认 0）；
- 子元素按顺序追加，不能重叠（要叠放用 `Grid`，见下一节）。

```python
from withui3 import App, Border, Button, ButtonStyle, StackPanel, TextBlock
from withui3.enums import HorizontalAlignment, Orientation, VerticalAlignment


def page() -> None:
    with StackPanel(
        orientation=Orientation.Vertical,
        spacing=8,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        TextBlock("垂直 StackPanel", font_size=22)

        for index in range(1, 4):
            with Border(
                width=320,
                height=36,
                background="@LayerFillColorDefaultBrush",
                corner_radius=6,
                padding=(12, 8, 12, 8),
            ):
                TextBlock(
                    f"第 {index} 项",
                    vertical_alignment=VerticalAlignment.Center,
                )

        with StackPanel(
            orientation=Orientation.Horizontal,
            spacing=8,
            horizontal_alignment=HorizontalAlignment.Left,
        ):
            Button("确定", style=ButtonStyle.Accent)
            Button("取消")


if __name__ == "__main__":
    app = App(page)
    app.window_title = "StackPanel 示例"
    app.window_size = (480, 340)
    app.run()
```

外层是垂直排列：标题、三个条块、最后一排按钮。最后一排按钮又是一个嵌套的横向 `StackPanel`：它作为外层的一个子元素参与纵向排列，自己的子元素则从左到右排列。`horizontal_alignment=Left` 让这个按钮行只占自身需要的宽度，而不是拉满整行。

### 带边框的 StackPanel：库的包装行为

withui3 对 `StackPanel` 的边框参数有一套统一的包装规则：**只要你传入 `border_brush`、`border_thickness`、`corner_radius` 中的任意一个（即使值为 0），库就会在内部额外套一层原生 `Border`**，并这样分配属性：

| 你写的参数 | 实际去向 |
| --- | --- |
| `orientation`、`spacing` | 内层 `StackPanel` |
| `border_brush`、`border_thickness`、`corner_radius`、`background`、`padding`、`width`、`height`、`margin`、对齐等 | 外层 `Border` |
| 子元素 | 内层 `StackPanel`（带边框时 `.children` 也统一指向这个内层集合） |

```python
from withui3 import App, StackPanel, TextBlock
from withui3.enums import HorizontalAlignment, Orientation


def page() -> None:
    with StackPanel(
        orientation=Orientation.Vertical,
        spacing=8,
        padding=(16, 12, 16, 12),
        background="@CardBackgroundFillColorDefaultBrush",
        border_brush="@CardStrokeColorDefaultBrush",
        border_thickness=1,
        corner_radius=8,
        horizontal_alignment=HorizontalAlignment.Left,
        width=360,
    ) as card:
        TextBlock("装饰型 StackPanel", font_size=18)
        TextBlock(
            "我同时有背景、边框、圆角和内边距。",
            foreground="@TextFillColorSecondaryBrush",
            text_wrapping=True,
        )

    # card.children 始终指向真正存放子元素的集合；这里长度为 2。
    # 它对带边框与不带边框的 StackPanel 都有效。


if __name__ == "__main__":
    app = App(page)
    app.window_title = "带边框的 StackPanel"
    app.window_size = (460, 300)
    app.run()
```

几点说明：

- 只想加圆角背景、不想看见描边？可以只写 `background=...` 和 `corner_radius=8`（`corner_radius` 本身就会触发包装，外层的 `Border` 负责圆角与背景）。**只写 `background` 和 `padding`、不写三个边框参数中的任何一个**时，不会包装，仍然使用原生 `StackPanel`（它自身也支持背景与内边距）。
- 参数去向不同带来的直接后果是：`padding` 是外层 `Border` 的内边距，所以会在边框内、子元素外留白；`spacing` 只作用于内层 `StackPanel`。修改 `card.orientation`、`card.spacing` 会被转发到内层，修改 `card.background`、`card.width` 等作用在外层。
- `.children` 是库在 `StackPanel` 包装类上提供的统一视图，返回**原生子元素集合**（不是包装对象列表）。`len(card.children)` 或遍历检查时注意这一点；日常动态列表更推荐用下一节的 `ItemsRepeater`。
- 需要精确控制“边框外面是什么、里面是什么”时，显式写 `with Border(...): with StackPanel(...): ...` 也很清晰；库的包装只是让常见写法更短。

## 3. Grid：行列与单元格

`Grid` 把空间划分成行和列，子元素按 `grid_row` / `grid_column` 放到单元格里，可以跨越多行多列。它是做响应式布局最常用的容器。

```python
from withui3 import App, Border, Grid, StackPanel, TextBlock
from withui3.enums import Orientation, VerticalAlignment


def page() -> None:
    with Grid(
        rows=("Auto", "*"),
        columns=(160, "*"),
        row_spacing=8,
        column_spacing=8,
        height=240,
    ):
        TextBlock(
            "网格布局",
            font_size=22,
            grid_row=0,
            grid_column=0,
            grid_column_span=2,
        )
        with Border(
            background="@CardBackgroundFillColorDefaultBrush",
            border_brush="@CardStrokeColorDefaultBrush",
            border_thickness=1,
            corner_radius=8,
            padding=12,
            grid_row=1,
            grid_column=0,
        ):
            with StackPanel(orientation=Orientation.Vertical, spacing=6):
                TextBlock("侧栏", font_size=16)
                TextBlock(
                    "固定 160 像素",
                    font_size=12,
                    foreground="@TextFillColorSecondaryBrush",
                )
        with Border(
            background="@LayerFillColorDefaultBrush",
            border_brush="@CardStrokeColorDefaultBrush",
            border_thickness=1,
            corner_radius=8,
            padding=12,
            grid_row=1,
            grid_column=1,
        ):
            with StackPanel(
                orientation=Orientation.Vertical,
                spacing=6,
                vertical_alignment=VerticalAlignment.Center,
            ):
                TextBlock("主内容", font_size=20)
                TextBlock(
                    "右侧列使用 *，自动占用剩余宽度。",
                    foreground="@TextFillColorSecondaryBrush",
                    text_wrapping=True,
                )


if __name__ == "__main__":
    app = App(page)
    app.window_title = "网格布局"
    app.window_size = (760, 460)
    app.run()
```

这个示例里的 `Grid` 有两行两列：

- 第 0 行是 `Auto` 高，只占标题需要的高度；标题放在 `(0, 0)` 并写了 `grid_column_span=2`，横跨两列。
- 第 1 行是 `*` 高，吃掉剩下的高度（这里把 `Grid` 的 `height` 固定为 240，剩余高度才有意义）。
- 第 0 列固定 160 像素，第 1 列是 `*`，占用剩余宽度；`column_spacing` / `row_spacing` 是轨道之间的间距。
- 两个 `Border` 都放在第 1 行，单元格把它们默认拉伸填满；主内容里的 `StackPanel` 设置了 `vertical_alignment=Center`，所以在单元格里垂直居中。

### `rows` / `columns` 的写法

`rows` 和 `columns` 是 withui3 在构造 `Grid` 时消费的关键字参数，**只在构造时读取一次**，转换成原生的 `RowDefinitions` / `ColumnDefinitions`：

| 写法 | 含义 |
| --- | --- |
| 数字（`160`、`2.5`）或数字字符串（`"160"`） | 固定像素（DIP） |
| `"*"` | 按比例占用剩余空间（1 份） |
| `"2*"`（任意数字 + `*`） | 占用 2 份剩余空间；可与 `*` 混用，例如 1:2 |
| `"Auto"` | 按内容所需尺寸自适应（适合标题、工具栏） |
| `GridLength(...)`（来自 `winrt.microsoft.ui.xaml`） | 直接使用原生轨道长度对象 |
| `None` | 等于 `"*"`（较少用） |

多行/多列请写成**元组或列表**：`rows=("Auto", "*")`、`columns=(160, "*", 120)`。只定义一条轨道时可以只写单个值：`rows=200`、`columns="*"`。注意像 `rows="*,*"` 这样的逗号字符串会被当成**一个**轨道尺寸，转换失败并报错——多个轨道一定用元组。

`row_spacing`、`column_spacing` 是原生 `Grid` 的属性，直接写在构造参数里即可（默认 0）。

### 把子元素放进单元格

在子元素声明时直接写附加属性（索引从 0 开始）：

| 附加属性 | 作用 |
| --- | --- |
| `grid_row` | 所在行，默认 0 |
| `grid_column` | 所在列，默认 0 |
| `grid_row_span` | 跨几行，默认 1 |
| `grid_column_span` | 跨几列，默认 1 |

这些关键字由 `Element` 在创建子元素时统一识别，并通过原生 `Grid.set_row` / `set_column` 等方法写入，所以任何可以作为 `Grid` 子元素的控件都能直接写。请确保索引与跨度落在已定义的行列范围内；不要依赖越界值。

**常见误解**：如果 `Grid` 定义了行列，却忘了给子元素写 `grid_row` / `grid_column`，它们全都默认落在 `(0, 0)`，看起来就会“叠在一起”。反过来，**不定义行列、也不写附加属性时，所有子元素都在同一个单元格里叠放**——`Grid` 也常被用来做图层叠加（Gallery 首页的主视觉就是在一个 `Grid` 里依次叠放底色、图片、渐隐层和文字）。

子元素在单元格里默认 `Stretch`，所以 `Border`、`Button`、`StackPanel` 等会填满整个单元格；如果你希望它只占一部分，可以设置 `horizontal_alignment=Left` / `vertical_alignment=Top`、固定宽高或 `margin`。

## 4. Border：背景、描边、圆角与内边距

`Border` 是最常用的装饰容器：它**只能有一个子元素**（单内容槽），负责给内容加背景、描边、圆角和内边距。

```python
from withui3 import App, Border, StackPanel, TextBlock
from withui3.enums import HorizontalAlignment, Orientation


def page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=12):
        with Border(
            background="@CardBackgroundFillColorDefaultBrush",
            border_brush="@CardStrokeColorDefaultBrush",
            border_thickness=1,
            corner_radius=8,
            padding=(16, 12, 16, 12),
            horizontal_alignment=HorizontalAlignment.Left,
            max_width=360,
        ):
            with StackPanel(orientation=Orientation.Vertical, spacing=6):
                TextBlock("圆角卡片", font_size=18)
                TextBlock(
                    "背景、描边、圆角和内边距都在 Border 上声明；内部内容放在一个 StackPanel 里。",
                    foreground="@TextFillColorSecondaryBrush",
                    text_wrapping=True,
                )

        with Border(
            background="#E8F3FC",
            corner_radius=6,
            padding=(12, 10, 12, 10),
            horizontal_alignment=HorizontalAlignment.Left,
        ):
            TextBlock("浅色固定背景请配深色文字", foreground="#1B1B1B")


if __name__ == "__main__":
    app = App(page)
    app.window_title = "Border 示例"
    app.window_size = (480, 360)
    app.run()
```

要点：

- 常用属性：`background`（填充）、`border_brush` + `border_thickness`（描边）、`corner_radius`（圆角）、`padding`（内边距）；`width`、`height`、`max_width`、对齐和 `margin` 等通用属性照样可用。
- 第二张卡片演示了固定浅色背景：`background="#E8F3FC"` 在深色系统主题下不会自动变暗，所以必须给文字显式深色前景（`#1B1B1B`），否则会变成“浅底白字”。更好的现代写法是用主题画刷（如 `@CardBackgroundFillColorDefaultBrush`）搭配 `@TextFillColorPrimaryBrush`，让背景与文字一起随主题切换。颜色、主题资源与对比度的详细规则见 [05 颜色、主题与样式](05-colors-theme-and-styles.md)。
- `Border` 只能有一个子元素。需要多个内容时先放进 `StackPanel` 或 `Grid`，就像第一张卡片那样；直接往同一个 `Border` 的 `with` 块里放两个元素，只有最后一个会留下。
- 只需要内边距、不需要可见外观时，`Border(padding=12)` 也是给单个子元素加内边距的轻量办法（没有子元素时则可以用它做一条分隔线，例如 `Border(height=1, background="@DividerStrokeColorDefaultBrush")`）。
- 上一节“带边框的 `StackPanel`”正是库在内部自动创建了 `Border`；当你需要精确控制边框层与内容的嵌套关系时，显式写 `Border` + `StackPanel` 更直观。

## 5. ScrollViewer：可滚动视口

`ScrollViewer` 给内容一个固定大小的“窗口”，内容超出时出现滚动条。它同样**只有一个内容槽**（`content`），所以通常用 `with ScrollViewer(...):` 包一个 `StackPanel` 或 `Grid`。

```python
from winrt.microsoft.ui.xaml.controls import ScrollBarVisibility, ScrollMode, ZoomMode

from withui3 import App, Border, ScrollViewer, StackPanel, TextBlock
from withui3.enums import HorizontalAlignment, Orientation


def page() -> None:
    with StackPanel(
        orientation=Orientation.Vertical,
        spacing=8,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        TextBlock(
            "固定 320 x 200 的视口，里面放了 20 行。",
            foreground="@TextFillColorSecondaryBrush",
        )
        with Border(
            background="@CardBackgroundFillColorDefaultBrush",
            border_brush="@CardStrokeColorDefaultBrush",
            border_thickness=1,
            corner_radius=8,
            padding=1,
        ):
            with ScrollViewer(
                width=320,
                height=200,
                vertical_scroll_bar_visibility=ScrollBarVisibility.AUTO,
                horizontal_scroll_bar_visibility=ScrollBarVisibility.DISABLED,
                vertical_scroll_mode=ScrollMode.ENABLED,
                horizontal_scroll_mode=ScrollMode.DISABLED,
                zoom_mode=ZoomMode.DISABLED,
            ):
                with StackPanel(orientation=Orientation.Vertical, spacing=6, padding=8):
                    for index in range(1, 21):
                        with Border(
                            height=32,
                            background="@LayerFillColorDefaultBrush",
                            corner_radius=4,
                            padding=(10, 6, 10, 6),
                        ):
                            TextBlock(f"第 {index} 行")


if __name__ == "__main__":
    app = App(page)
    app.window_title = "ScrollViewer 示例"
    app.window_size = (480, 380)
    app.run()
```

三条判定滚动的规则：

1. **视口必须有约束。** 给 `ScrollViewer` 设置 `width` / `height`（或至少 `max_height` 等限制），内容超出时才会滚动。如果把一个没有高度约束的 `ScrollViewer` 放进纵向 `StackPanel` 或默认的页面滚动容器里，它会随内容一起长高，看起来“没有滚动条”。示例里显式写了 `width=320`、`height=200`。
2. **内容只能有一个根。** 示例用 `StackPanel` 装 20 行；也可以放 `Grid` 或单个控件。直接放多个子元素只会留下最后一个。
3. **滚动条可见性与滚动模式要一起设。** 下面的枚举来自 `winrt.microsoft.ui.xaml.controls`（不在 `withui3.enums` 的门面里），需要从 `winrt` 直接导入：

| 属性 | 常用值 | 说明 |
| --- | --- | --- |
| `vertical_scroll_bar_visibility` / `horizontal_scroll_bar_visibility` | `ScrollBarVisibility.AUTO` / `VISIBLE` / `HIDDEN` / `DISABLED` | `AUTO` 在内容超出时显示；`DISABLED` 关闭该方向的滚动与滚动条 |
| `vertical_scroll_mode` / `horizontal_scroll_mode` | `ScrollMode.ENABLED` / `DISABLED` / `AUTO` | 控制该方向能否滚动；只做横向滚动时可把纵向设为 `DISABLED` |
| `zoom_mode` | `ZoomMode.DISABLED` / `ENABLED` | 是否需要缩放；示例里显式关闭，避免触控板缩放手势意外缩放内容 |
| `is_vertical_scroll_chaining_enabled` / `is_horizontal_scroll_chaining_enabled` | `True`（默认）/ `False` | 内层滚到边界后，是否把继续滚动交给父级 `ScrollViewer` |

其他注意点：

- **横向滚动**需要内容本身比视口宽：用一个横向 `StackPanel` 装固定宽度的卡片（或给内容设置明确的 `width`），再把 `horizontal_scroll_bar_visibility` 设为 `AUTO`/`VISIBLE`、`horizontal_scroll_mode` 设为 `ENABLED`；只想横向滚动时把纵向两者都设为关闭。
- **嵌套滚动**：内层 `ScrollViewer` 会先处理落在它上面的滚动；到达边界后，默认的滚动链接（chaining）会交给外层页面级滚动容器。Gallery 的“滚动视图”页就是给内层视口明确的宽高、外面套可见的边框，并在文字里提示“先在这个框内滚动”；你可以用 `is_vertical_scroll_chaining_enabled` 等属性按需关闭或显式开启。需要完全由自己控制系统滚动时，用 `App(page, scrollable=False)` 去掉页面默认的 `ScrollViewer`，再在页面里自己放（Gallery 的外壳就是如此，见 [07 章](07-windows-titlebar-and-app.md)）。
- `ScrollViewer` 不是列表控件：内容会一次性全部创建。数据驱动的长列表或卡片网格用下一节的 `ItemsRepeater`；超大数据量的原生虚拟化列表可用 `ListView` / `GridView`（见 [04 控件](04-controls.md)）。

## 6. ItemsRepeater：从 Python 列表生成界面

需要把一组数据重复渲染成多个控件时，用 `ItemsRepeater`：给它一个 Python 列表、一个“模板函数”和一个布局。

```python
from withui3 import (
    App,
    Border,
    Button,
    ButtonStyle,
    ItemsRepeater,
    StackPanel,
    TextBlock,
    UniformGridLayout,
)
from withui3.enums import HorizontalAlignment, Orientation, VerticalAlignment


def page() -> None:
    items = [f"项目 {index}" for index in range(1, 9)]

    def item_template(item: str) -> None:
        with Border(
            background="@CardBackgroundFillColorDefaultBrush",
            border_brush="@CardStrokeColorDefaultBrush",
            border_thickness=1,
            corner_radius=8,
            padding=12,
        ):
            TextBlock(
                item,
                horizontal_alignment=HorizontalAlignment.Center,
                vertical_alignment=VerticalAlignment.Center,
            )

    with StackPanel(orientation=Orientation.Vertical, spacing=12):
        TextBlock("响应式卡片网格", font_size=22)

        repeater = ItemsRepeater(
            items=items,
            item_template=item_template,
            layout=UniformGridLayout(
                min_item_width=140,
                min_item_height=84,
                min_row_spacing=10,
                min_column_spacing=10,
            ),
        )

        def add_item(_sender, _args) -> None:
            items.append(f"项目 {len(items) + 1}")
            repeater.refresh()

        def remove_item(_sender, _args) -> None:
            if items:
                items.pop()
                repeater.refresh()

        with StackPanel(orientation=Orientation.Horizontal, spacing=8):
            Button("添加项目", on_click=add_item)
            Button("移除末尾", on_click=remove_item, style=ButtonStyle.Subtle)


if __name__ == "__main__":
    app = App(page)
    app.window_title = "ItemsRepeater 网格"
    app.window_size = (640, 420)
    app.run()
```

运行后你会看到 8 张卡片按网格排列；把窗口拉宽，每行的卡片会变多；点“添加项目”/“移除末尾”，网格立即重建。理解这段代码需要掌握四点。

### 6.1 `items`、`item_template`、`layout`

- **`items`**：任意 Python 列表（元素可以是字符串、字典、dataclass、整数……），`ItemsRepeater` 保存的是这个列表的引用；模板会逐个收到列表里的元素。
- **`item_template`**：普通 Python 函数，接收一个数据项。函数里用 `with` 构造出的**顶层元素**就是该项的可视内容；嵌套在它内部的控件照常挂载。模板只应创建一个顶层元素（通常是一个 `Border` 或 `StackPanel`）；如果创建了多个顶层元素，库会把它们塞进一个原生纵向 `StackPanel`（没有间距）里，通常不是你想要的；如果一个都没创建，该项会被跳过。
- **`layout`**：布局声明，下一小节详细讲。不传时默认是纵向的 `StackLayout`（间距 0）。

模板函数在每次 `refresh()` 时对每个数据项调用一次；它在独立的捕获上下文里运行，**不会**挂到页面根上，也不会污染你外层的 `with` 栈。

### 6.2 修改数据后必须 `refresh()`

`items`、`item_template`、`layout` 是 `ItemsRepeater` 包装对象上的 Python 属性：

- 构造时会自动 `refresh()` 一次；
- 之后**原地修改 `items` 列表**（`append` / `pop` / `clear`）、**给 `repeater.items` 赋新列表**、**更换模板或布局**，都需要手动调用 `repeater.refresh()` 才会重建界面；
- `refresh()` 会清空旧的全部项目元素并重新调用模板创建；之前通过模板创建的元素引用随之失效，不要拿旧变量去改新界面。需要按数据变化更新时，改数据后再次 `refresh()` 即可。

因此一定要把 `ItemsRepeater(...)` 赋给一个变量（示例里的 `repeater`），回调里才能调用它的 `refresh()`。

### 6.3 四种布局的真实行为

布局类从 `withui3.layouts` 或 `withui3` 顶层导入。它们不是 WinUI 原生 `ItemsRepeater` 布局的完整移植，而是基于原生面板的 Python 侧近似实现；请按下面的实际行为理解（源码见 [`layouts.py`](../src/withui3/layouts.py)）：

| 布局 | 构造参数（默认值） | 当前实现的行为 | 适合 |
| --- | --- | --- | --- |
| `StackLayout` | `orientation=Orientation.Vertical`，`spacing=0.0` | 内部是一个原生 `StackPanel`；`orientation` 决定纵向/横向，`spacing` 是相邻项间距 | 一维列表、横向条带 |
| `UniformGridLayout` | `min_item_width=120.0`，`min_item_height=120.0`，`min_row_spacing=0.0`，`min_column_spacing=0.0` | 内部是横向 `VariableSizedWrapGrid`；**每个单元格固定为 `min_item_width` × `min_item_height`**（不是“最小宽度、可伸缩”），可用宽度不够时自动换行；间距通过给每项四周各加一半外边距实现，相邻两项之间正好是 `min_row_spacing` / `min_column_spacing` | 等大小卡片网格（Gallery 的控件卡片与首页快捷入口就用它）；列数随窗口宽度自动变化 |
| `FlowLayout` | `orientation=Orientation.Horizontal`，`line_alignment=None`，`min_item_spacing=0.0`，`line_spacing=0.0` | 内部是横向 `VariableSizedWrapGrid`，单元格尺寸交给第一个子元素决定；当前**只应用了 `min_item_spacing`**（同样按每项四周一半外边距实现），`orientation`、`line_alignment`、`line_spacing` 会被接受但未改变实际排布——它是近似实现 | 想按内容宽度自动换行的小块；不要期待官方 Gallery 的 FlowLayout 行为 |
| `VariedImageSizeLayout` | `width=200.0`，`columns=2`，`spacing=10.0` | 内部是一个原生 `Grid`：`columns` 个固定宽度为 `width` 的像素列，`column_spacing=spacing`，每列放一个纵向 `StackPanel`；条目按当前条目总数对列数取模，依次轮流放入各列。它**不会**测量图片高度，不是真正的瀑布流 | 想把条目分成若干等宽列时；需要不等高瀑布流请自己用 `Grid`/`StackPanel` 组合 |

使用 `UniformGridLayout` 时，模板的根元素默认会在单元格里 `Stretch`。示例里的 `Border` 没有写宽高，所以它会填满“单元格减去四周一半间距”的区域；如果你在模板根部再把高度写成与 `min_item_height` 相同的值，它会比可用空间高而显得拥挤甚至被裁切——让根元素拉伸，或把 `min_item_*` 调大。`min_item_width` 在这里实际就是单元格宽度，所以它同时决定了响应式列数：窗口越宽，每行能放的单元格越多。

### 6.4 没有虚拟化：适合小到中等规模

当前 `ItemsRepeater` 是库在 Python 侧实现的：原生根元素是一个 `Grid`，里面放布局宿主面板；每次 `refresh()` 都会**一次性创建全部项目元素**，没有虚拟化与回收。因此：

- 数据量越大，创建耗时与内存越随之线性增长；几百项以内用于卡片网格、标签条等是合适的；
- 不要把 `ItemsRepeater` 当成超大列表的虚拟化方案——数据很多时优先使用原生的 `ListView` / `GridView`（见 [04 控件](04-controls.md)），或者分页/筛选后只渲染一部分；
- `ItemsRepeater` 自己不带滚动；列表长到超出页面时，靠页面默认的 `ScrollViewer` 滚动，或把它放进一个固定高度的 `ScrollViewer`（参考上一节与 `examples/Minimal/collections/item_repeater.py` 的写法）。
- 嵌套 `ItemsRepeater` 是允许的（例如外层分类、内层该分类的标签），模板里照常创建内层 `ItemsRepeater` 即可；每一层都要自己调用 `refresh()`。

### 6.5 切换布局与模板

运行时换布局很简单：给 `layout` / `item_template` 重新赋值，再 `refresh()`：

```python
# 片段：假设 repeater 与 new_template 已经存在
repeater.layout = StackLayout(orientation=Orientation.Horizontal, spacing=8)
repeater.item_template = new_template
repeater.refresh()
```

`examples/Minimal/collections/item_repeater.py` 与 Gallery 的“项重复器”页面都有完整示例，可以对照阅读。

## 7. 响应式布局实践

withui3 没有封装 CSS 媒体查询或 XAML VisualState 那样的声明式断点；响应式主要来自两件事：**容器按可用空间测量**，以及**控件自身的自适应行为**。在 withui3 里可以遵循这些原则：

1. **让根元素拉伸，不要给整页写死宽度。** 默认 `Stretch` 会随窗口宽度变化；固定宽度的根元素会在大窗口里留下大片空白，在小窗口里溢出。
2. **用 `*` 分配剩余空间，用像素和 `Auto` 给固定部分。** 例如 `columns=("*", 160)`：左侧弹性收缩，右侧固定；`rows=("Auto", "*")`：标题固定，内容区吃剩余高度（记得给 `Grid` 高度约束，或使用非滚动外壳）。
3. **让文字可以换行。** 在会变窄的列里，给 `TextBlock` 加 `text_wrapping=True`，必要时配 `max_width` 控制阅读宽度；不换行的长文本会把布局撑宽。
4. **卡片网格用 `ItemsRepeater` + `UniformGridLayout`。** 固定单元格宽度、按可用宽度自动换行，就是最常见的“多列随窗口变列数”；Gallery 的控件卡片网格和首页快捷入口都是这么做的。
5. **限制最小窗口，避免布局被压到不可用。** 在 `app.run()` 之前设置 `app.window_min_size = (640, 500)`（DIP，默认 `None` 不限制）。
6. **必要时监听尺寸变化。** 元素都支持原生 `on_size_changed` 事件（`SizeChanged`），可以在回调里用 `args.new_size.width` 调整子控件的宽度/可见性；Gallery 的标题栏搜索框就是这样在 160–620 之间伸缩的。

下面是一个完整的响应式卡片：左侧弹性列中的正文会随窗口变窄而自动换行，右侧固定 160 像素：

```python
from withui3 import App, Border, Grid, StackPanel, TextBlock
from withui3.enums import Orientation


def page() -> None:
    with Grid(
        rows=("Auto", "Auto"),
        columns=("*", 160),
        row_spacing=12,
        column_spacing=12,
    ):
        TextBlock(
            "响应式卡片",
            font_size=24,
            grid_row=0,
            grid_column=0,
            grid_column_span=2,
        )
        with StackPanel(
            orientation=Orientation.Vertical,
            spacing=8,
            grid_row=1,
            grid_column=0,
        ):
            TextBlock("左侧是弹性区域（*）", font_size=18)
            TextBlock(
                "这段正文设置了 text_wrapping=True。窗口变窄时它会自动换行，而不是把布局撑出窗口。",
                foreground="@TextFillColorSecondaryBrush",
                text_wrapping=True,
            )
        with Border(
            background="@LayerFillColorDefaultBrush",
            border_brush="@CardStrokeColorDefaultBrush",
            border_thickness=1,
            corner_radius=8,
            padding=12,
            grid_row=1,
            grid_column=1,
        ):
            TextBlock("右侧固定 160", text_wrapping=True)


if __name__ == "__main__":
    app = App(page)
    app.window_title = "响应式布局"
    app.window_size = (760, 420)
    app.run()
```

### Gallery 的自适应外壳（简述）

[`examples/Gallery`](../examples/Gallery/README.md) 是一个可缩放的真实应用，它的做法可以作为进阶参考：

- 用 `App(lambda: build_gallery(key), scrollable=False, extends_content_into_title_bar=True)` 关闭默认页面滚动容器，自己管理内容区滚动（详见 [07 章](07-windows-titlebar-and-app.md)）。
- 根元素是 `Grid(rows=("Auto", "*"), background=CANVAS)`：第 0 行放原生 `TitleBar`（标题栏里嵌搜索框和汉堡按钮），第 1 行放 `NavigationView`；`CANVAS` 是 `"transparent"`，让 Mica 透出来。
- 内容区是一个横向/纵向都 `Stretch` 的 `ScrollViewer`，里面是 `StackPanel` 页面宿主；侧栏折叠或窗口变宽/变窄时，内容自动填满剩余空间。
- `NavigationView` 使用 `pane_display_mode=NavigationViewPaneDisplayMode.Auto` 与 `compact_mode_threshold_width=600`：宽窗口展开侧栏，变窄时收成图标栏，再窄时进入最小形态；标题栏汉堡按钮可折叠/展开侧栏。
- 标题栏搜索框监听 `on_size_changed`，把宽度限制在 160–620 之间；首页 Hero 用 `Grid` 叠放多层内容并让头图 `Stretch.UNIFORM_TO_FILL` 铺满；卡片网格全部使用 `ItemsRepeater` + `UniformGridLayout`，随宽度自动改变列数。
- `app.window_min_size = (640, 500)` 限制最小窗口，保证最小尺寸下导航仍保留一列可点击的图标。

更完整的页面结构、主题与实测结果见 [Gallery README](../examples/Gallery/README.md)；窗口、标题栏与外壳的 API 细节见 [07 窗口、标题栏与应用](07-windows-titlebar-and-app.md)。

## 8. 常见坑

- **在垂直 `StackPanel` 里设 `vertical_alignment` 没效果。** 排列方向上槽位等于内容高度；做上下对齐请用 `Grid` 单元格、固定高度的横向 `StackPanel`，或 `Border` 的 `padding`/`margin`。
- **`rows` / `columns` 多个轨道要写成元组。** `rows="*,*"` 这样的字符串不是两条轨道，转换会失败；而且 `rows` / `columns` 只在构造 `Grid` 时读取一次。
- **忘了写 `grid_row` / `grid_column`。** 所有子元素都会落在 `(0, 0)` 叠在一起；定义行列后记得给每个子元素定位，并让行列索引与跨度不越界。
- **`*` 行需要确定的可用高度。** 默认 `App(page)` 的页面滚动容器只约束宽度、不约束高度；`rows=("Auto", "*")` 的 `*` 行不会凭空撑满窗口。给 `Grid` 设 `height`，或用 `App(page, scrollable=False)` 自己做固定外壳。
- **单内容槽只保留最后一个子元素。** `Border`、`ScrollViewer`、`Expander`、`TitleBar` 以及 `Button("文字")` 之后的 `with` 内容都会替换前面的内容；先把多个元素放进一个 `StackPanel` / `Grid`。
- **带边框的 `StackPanel` 属性去向不同。** `orientation` / `spacing` 在内层，`background` / `padding` / 宽高在外层；只要出现 `border_brush`、`border_thickness`、`corner_radius` 中任意一个（哪怕值是 0）就会套 `Border`。需要精确嵌套时直接写 `Border` + `StackPanel`。
- **`ScrollViewer` 没有高度约束就不会“滚”。** 把 `height` / `max_height` 定下来；内容只放一个根；横向滚动要同时开启滚动条可见性与滚动模式（`ScrollBarVisibility`、`ScrollMode` 来自 `winrt.microsoft.ui.xaml.controls`）。
- **`ItemsRepeater` 修改后忘了 `refresh()`。** 原地改列表、给 `items` 赋新列表、换 `layout` / `item_template` 后都要手动 `refresh()`；构造时会自动刷新一次。模板应只创建一个顶层元素。
- **把 `UniformGridLayout.min_item_width/height` 当成“最小尺寸”来写。** 当前实现里它们就是固定单元格尺寸；模板根元素默认拉伸即可，不要写死一个等于单元格的高度。想要更窄/更宽的卡片，就改 `min_item_width`。
- **`FlowLayout` / `VariedImageSizeLayout` 是近似实现。** 不要依赖官方 Gallery 自定义布局的滚动动画、按高度排列等行为；目前 `FlowLayout` 只真正使用了 `min_item_spacing`，`VariedImageSizeLayout` 只是等宽分栏轮询。
- **`ItemsRepeater` 不是虚拟化列表。** 每次刷新都重建全部项目；数据量大时用 `ListView` / `GridView` 或先筛选，见 [11 排错与已知限制](11-troubleshooting.md)。
- **浅色固定背景上的文字不会自动变色。** 使用 `"#E8F3FC"` 之类字面量背景时，文字要么显式用深色（如 `#1B1B1B`），要么改用 `@` 主题画刷；库只会对浅色字面量 `background` 自动把该元素切到浅色子主题，不会把深色主题的浅色文字变黑。详见 [05 颜色、主题与样式](05-colors-theme-and-styles.md)。

## 下一步

布局容器与重复器已经掌握，下一步认识具体控件：[04 控件](04-controls.md)。之后建议读 [05 颜色、主题与样式](05-colors-theme-and-styles.md)，让布局在浅色和深色系统主题下都清晰可读。

## 相关文档

- [02 声明式语法](02-declarative-syntax.md)
- [04 控件](04-controls.md)
- [05 颜色、主题与样式](05-colors-theme-and-styles.md)
- [06 事件与状态](06-events-and-state.md)
- [07 窗口、标题栏与应用](07-windows-titlebar-and-app.md)
- [09 测试与 Minimal](09-testing-and-minimal.md)
- [11 排错与已知限制](11-troubleshooting.md)
- [Gallery README](../examples/Gallery/README.md) · [Minimal README](../examples/Minimal/README.md) · [架构与核心模型（内部）](../agents/ARCHITECTURE.md) · [文档首页](README.md)
