# 08 · 图片与资源

## 本章目标

读完本章，你可以：

- 把本地图片、带 scheme 的 URI 或原生 `ImageSource` 交给 `Image`；
- 用 `Path(__file__).resolve()` 构造不依赖当前工作目录的资产路径，并正确处理中文文件名；
- 控制图片的尺寸、`Stretch` 与对齐，并知道圆角/裁剪该怎么做；
- 在 `GridView`、`ItemsRepeater` 模板和 `FlipView` 里显示图片；
- 了解 `examples/Minimal/assets` 与 `examples/Gallery/assets` 的约定。

> 先读：[02 声明式语法](02-declarative-syntax.md)、[03 布局与响应式](03-layout-and-repeaters.md) 与 [07 窗口、标题栏与应用](07-windows-titlebar-and-app.md)。本章示例使用仓库自带的本地电台图片，不联网下载。

## 1. `Image` 的 `source` 如何解析

`Image(source=...)` 的处理逻辑在 [`controls.py`](../src/withui3/controls.py) 的 `_image_source` 中：

| 传入的 `source` | 行为 |
|---|---|
| 非字符串，例如原生 `ImageSource` / `BitmapImage` 对象 | 原样交给原生 `Image.Source` |
| 含 `://`，或以 `ms-appx:`、`ms-appdata:`、`data:` 开头的字符串 | 直接 `BitmapImage(Uri(value))`，不再检查文件是否存在 |
| 其它字符串 | 当作本地文件路径：`Path(value).expanduser()`；相对路径按**当前工作目录**解析；`.resolve()` 后必须存在，否则抛 `FileNotFoundError` |
| 本地路径被接受后 | 转成 `BitmapImage(Uri("file:///" + path.as_posix()))`；**保留原始 Unicode，不做百分号编码** |

几个容易忽略的点：

- 本地图片的检查只做“路径存在”：文件损坏、不是图片或格式不受支持时，路径检查会通过，但解码会失败——界面空白，冒烟输出 `SMOKE: image[i] 0x0`（见 [09 测试与 Minimal](09-testing-and-minimal.md)）。
- 带 scheme 的 URI 由 WinUI 的 `BitmapImage` 处理：网络地址是否可访问、`ms-appx:` 资源是否存在，不归 withui3 检查。
- **路径必须传字符串**（通常写 `str(Path(...))`）。直接传一个 `pathlib.Path` 对象不是字符串，会原样落到原生属性上而失败。

下面是 `source` 写法的片段（`ASSETS` 见第 2 节）：

```python
from withui3 import Image

Image(source="https://example.com/photos/demo.png")         # 带 scheme 的 URI，原样交给 BitmapImage
Image(source="ms-appx:///Assets/Photo.png")                 # 仅当你的应用确实包含该打包资源
Image(source=str(ASSETS / "安徽交通广播.jpg"))               # 本地路径，推荐写法（ASSETS 见下文）
```

## 2. 用 `Path(__file__)` 定位图片（含中文文件名）

本地相对路径是相对**当前工作目录**解析的，而不是相对 `.py` 文件所在目录。从不同目录启动脚本时，
`Image(source="assets/photo.jpg")` 可能找不到文件。Minimal 与 Gallery 都用
`Path(__file__).resolve()` 把路径锚定到源文件。下面是一个片段（`ASSETS` 可按你的目录调整）：

```python
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"

Image(source=str(ASSETS / "安徽交通广播.jpg"))
```

- `Path(__file__).resolve().parent` 是当前 `.py` 文件所在目录；`.parents[1]` 是上一级。
  Minimal 的示例分在 `examples/Minimal/basic_input/` 与 `examples/Minimal/collections/`，图片统一放在
  `examples/Minimal/assets/`，所以两级目录都用 `parents[1] / "assets"`。
- `str(...)` 把 `Path` 变成普通字符串再交给 `Image`。
- **中文文件名不要做 URI 编码**：`Path.as_uri()`、`urllib.parse.quote` 会生成
  `%E5%AE%89...` 这样的百分号编码路径。withui3 对 `file:///` 或含 `://` 的字符串原样透传，而 Windows App SDK 的
  `BitmapImage` 读取编码后的中文路径会失败（表现为 `ImageFailed` / `0x0`）。传原始路径字符串，库内部会
  用 `"file:///" + path.as_posix()` 处理，保留 Unicode。
- 用户名、OneDrive 目录里带中文或空格也同理：传原始路径，不要自己拼 `file://` URI。

仓库自带的三张电台图片是：

`安徽交通广播.jpg`、`安徽生活广播.jpg`、`安徽音乐广播.jpg`，位于
[`examples/Minimal/assets`](../examples/Minimal/assets)。

## 3. 尺寸、`Stretch`、对齐与圆角

下面是常用写法片段（`ASSETS` 同上）：

```python
from winrt.microsoft.ui.xaml.media import Stretch

from withui3 import Image

Image(source=str(ASSETS / "安徽交通广播.jpg"), width=120, height=120)
Image(source=str(ASSETS / "安徽音乐广播.jpg"), width=160, height=100, stretch=Stretch.UNIFORM)
Image(source=str(ASSETS / "安徽音乐广播.jpg"), width=160, height=100, stretch=Stretch.UNIFORM_TO_FILL)
Image(source=str(ASSETS / "安徽音乐广播.jpg"), width=160, height=100, stretch=Stretch.FILL)
```

- `width` / `height` 单位是 DIP；同时给出两者就得到一个固定画框。
- `Stretch` 来自原生 `winrt.microsoft.ui.xaml.media`（withui3 不重新导出枚举）：
  - `Stretch.UNIFORM`：等比缩放并完整显示图片，留白（**不写 `stretch` 时的原生默认值**）；
  - `Stretch.UNIFORM_TO_FILL`：等比缩放直到填满画框，超出部分被裁剪；
  - `Stretch.FILL`：拉伸填满，可能变形；
  - `Stretch.NONE`：按原始尺寸显示，可能溢出画框。
- 位置用 `horizontal_alignment` / `vertical_alignment`（`withui3.enums` 的
  `HorizontalAlignment` / `VerticalAlignment`）调整，例如在父容器中居中。
- **圆角与裁剪**：withui3 没有为 `Image` 增加 `corner_radius` 参数。常见做法是把图片放进带
  `corner_radius` 的 `Border` 中，再让 `Image` 用 `Stretch.UNIFORM_TO_FILL` 铺满（Gallery 的媒体页就是这样做的）。片段如下：

  ```python
  from withui3 import Border, Image
  from winrt.microsoft.ui.xaml.media import Stretch

  with Border(width=150, height=150, corner_radius=10):
      Image(source=str(ASSETS / "安徽音乐广播.jpg"), stretch=Stretch.UNIFORM_TO_FILL)
  ```

  需要任意形状的精确裁剪时，可以直接操作原生对象，例如给 `image.native.clip` 赋值一个
  `RectangleGeometry`；库不额外包装 `Clip`。

## 4. 在 `GridView` 与 `ItemsRepeater` 里显示图片

### 4.1 `GridView`：在 `with` 块里声明每个图片项

withui3 的 `GridView` 只声明了 `_children_attr="items"`：你在 `with GridView(...):` 里创建的
元素直接成为它的列表项，没有额外的 `item_template` 参数。常用写法是每一项放一个带图片和标题的
`StackPanel`。下面是一个片段（`ASSETS` 同上；放进你的页面函数里）：

```python
from withui3 import GridView, Image, StackPanel, TextBlock
from withui3.enums import SelectionMode

STATIONS = [
    (str(ASSETS / "安徽交通广播.jpg"), "安徽交通广播"),
    (str(ASSETS / "安徽生活广播.jpg"), "安徽生活广播"),
    (str(ASSETS / "安徽音乐广播.jpg"), "安徽音乐广播"),
]


def selection_changed(sender, _args) -> None:
    index = sender.selected_index
    if 0 <= index < len(STATIONS):
        print(f"已选电台：{STATIONS[index][1]}")


with GridView(
    max_width=614,
    selection_mode=SelectionMode.Single,
    on_selection_changed=selection_changed,
) as grid_view:
    for source, title in STATIONS:
        with StackPanel(spacing=4):
            Image(source=source, width=160, height=160)
            TextBlock(title)

grid_view.selected_index = 0
```

- 在选择回调里用 `sender.selected_index` 取下标；多选时用 `sender.selected_ranges`
  （每段有 `first_index` 与 `length`），Gallery 的“网格视图”页有多选示例。
- 在 `with` 块之后赋值 `grid_view.selected_index = 0` 可以从代码选中第一项。
- 原生 `items_source` 等属性仍会原样透传，但 withui3 不提供对应的数据模板/图片项适配；对图片项而言，上面的声明式写法最直接。
- 完整示例：[Minimal 的 grid_view.py](../examples/Minimal/collections/grid_view.py)（基础图片项与选中输出）、[Gallery 的网格视图页](../examples/Gallery/gallery/pages/collections/grid_view.py)（单选、多选与代码切换）。

### 4.2 `ItemsRepeater`：给模板函数传数据

`ItemsRepeater` 是 Python 侧实现的重复器（原生根元素是 `Grid`，由布局宿主排列子项）：
`items` 是 Python 列表，`item_template` 是普通 Python 函数，每项调用一次；模板函数里用
`with` 创建的顶层元素就是该项内容。模板返回多个顶层元素时，它们会被放进一个原生纵向
`StackPanel` 再作为该项；模板没有创建任何元素时，该项被跳过。

下面是图片卡片网格的片段（`ASSETS` 同上）：

```python
from withui3 import Image, ItemsRepeater, StackPanel, TextBlock
from withui3.layouts import UniformGridLayout

PHOTOS = [
    (str(ASSETS / "安徽交通广播.jpg"), "安徽交通广播"),
    (str(ASSETS / "安徽生活广播.jpg"), "安徽生活广播"),
    (str(ASSETS / "安徽音乐广播.jpg"), "安徽音乐广播"),
]


def photo_card(item) -> None:
    source, title = item
    with StackPanel(spacing=6):
        Image(source=source, width=140, height=140)
        TextBlock(title)


repeater = ItemsRepeater(
    items=PHOTOS,
    item_template=photo_card,
    layout=UniformGridLayout(
        min_item_width=160,
        min_item_height=190,
        min_row_spacing=12,
        min_column_spacing=12,
    ),
)
```

- 布局来自 [`withui3.layouts`](../src/withui3/layouts.py)：
  `StackLayout(orientation, spacing)`、`UniformGridLayout(min_item_width, min_item_height, min_row_spacing, min_column_spacing)`、
  `FlowLayout(orientation, line_alignment, min_item_spacing, line_spacing)`、
  `VariedImageSizeLayout(width, columns, spacing)`。它们是 Python 侧近似实现（布局宿主分别用
  `StackPanel`、`VariableSizedWrapGrid` 与多列 `StackPanel`），不是虚拟化布局，详见
  [03 布局与响应式](03-layout-and-repeaters.md)。
- 修改 `items` / `layout` / `item_template` 后调用 `repeater.refresh()` 才重建界面；直接给列表
  `append` 或给 `repeater.items` 重新赋值不会自动刷新。`refresh()` 会重建全部项目（当前没有虚拟化/回收），适合小规模图片卡片网格。
- 完整示例：[Minimal 的 item_repeater.py](../examples/Minimal/collections/item_repeater.py) 与 Gallery 的“项重复器”页。

## 5. `FlipView`：轮播与方向

`FlipView` 用 `with` 块声明每一项（`_children_attr="items"`）；项可以是 `Image`，也可以是任意元素
（例如带文字的 `Border`）。常用的 `Image` 轮播片段如下（`ASSETS` 同上）：

```python
from withui3 import FlipView, Image
from withui3.enums import Orientation

with FlipView(width=320, height=320, orientation=Orientation.Vertical) as flip_view:
    for file_name in ("安徽交通广播.jpg", "安徽生活广播.jpg", "安徽音乐广播.jpg"):
        Image(source=str(ASSETS / file_name))

flip_view.selected_index = 0
```

实现细节与注意点：

- **原生 `FlipView` 没有 `Orientation` 属性**。withui3 在 `orientation=Orientation.Vertical` 时把
  `items_panel` 换成一个只含纵向普通 `StackPanel` 的 `ItemsPanelTemplate`（`XamlReader` 创建并缓存）。
  `Orientation.Horizontal` 是默认方向，设置它不会改变面板；传入其它值会抛 `TypeError`。
- **方向请在构造时决定**。构造后再把 `orientation` 改成 `Vertical` 仍会替换面板，但之后改回
  `Horizontal` 时封装只是直接返回，**不会**恢复默认水平面板；需要动态切换方向时请自己重新设置
  `items_panel`。
- **不要为了让方向生效而把 `items_panel` 换成 `ItemsStackPanel`**：项目中记录原生 `FlipView` 首帧布局
  使用 `ItemsStackPanel` 会崩溃（见 [agents/ARCHITECTURE.md](../agents/ARCHITECTURE.md)）；库用的是普通 `StackPanel`。
- `FlipView` 的项容器默认按内容自然尺寸布局，大图不会自动缩小。`FlipView.__init__` 默认把
  `horizontal_content_alignment` / `vertical_content_alignment` 设为 `Stretch`（除非你在参数里显式指定），
  让项容器跟随 `FlipView` 的宽高，图片才能按 `Stretch` 缩放到视口。记得给 `FlipView` 一个有界的尺寸
  （`width` / `height` 或 `max_width` / `max_height`）。
- 选中项用 `selected_index` 读取或赋值；`on_selection_changed` 对应原生 `SelectionChanged`，回调里可用
  `sender.selected_index`。内置的左右/上下箭头可直接翻页。
- 完整示例：[Minimal 的 flip_view.py](../examples/Minimal/collections/flip_view.py)（横向 + 纵向）、[Gallery 的轮播视图页](../examples/Gallery/gallery/pages/collections/flip_view.py)（图片轮播、非图片页与代码翻页）。

## 6. 完整示例：本地中文图片的纵向 `FlipView`

把下面代码保存为项目根目录的 `photo_demo.py`，运行 `uv run python photo_demo.py`。它直接使用仓库里
的三张本地图片；把文件名换成你自己的图片（放在同一目录结构下）即可替换：

```python
from pathlib import Path

from winrt.microsoft.ui.xaml.media import Stretch

from withui3 import App, FlipView, Image, StackPanel, TextBlock
from withui3.enums import Backdrop, HorizontalAlignment, Orientation

ASSETS = Path(__file__).resolve().parent / "examples" / "Minimal" / "assets"


def page() -> None:
    with StackPanel(
        spacing=12,
        margin=20,
        max_width=420,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        TextBlock("本地图片轮播", font_size=24)
        with FlipView(
            width=360,
            height=260,
            orientation=Orientation.Vertical,
        ) as flip_view:
            for file_name in (
                "安徽交通广播.jpg",
                "安徽生活广播.jpg",
                "安徽音乐广播.jpg",
            ):
                Image(
                    source=str(ASSETS / file_name),
                    stretch=Stretch.UNIFORM,
                )
        TextBlock(
            "把上面三个文件名换成你自己目录里的图片即可；中文文件名不需要做 URI 编码。",
            foreground="@TextFillColorSecondaryBrush",
            text_wrapping=True,
        )

    flip_view.selected_index = 0


if __name__ == "__main__":
    app = App(page)
    app.window_title = "图片与 FlipView"
    app.window_size = (460, 420)
    app.window_backdrop = Backdrop.Mica
    app.run()
```

解释：

- `ASSETS` 用 `Path(__file__).resolve().parent` 找到脚本所在目录，再进入仓库的 `examples/Minimal/assets`；换到自己的项目时把这段改成你的资产目录即可。
- `Image(source=str(...))` 传的是普通路径字符串；中文文件名原样保留，交给库转成 `file:///` URI。
- `FlipView` 用纵向模式；`width` / `height` 给视口一个有界尺寸，`Stretch.UNIFORM` 让方图完整显示在 360×260 的区域内。
- `flip_view.selected_index = 0` 显式选中第一张，启动后直接看到图片；用内置的上下箭头翻页。

## 7. 资产目录约定

- **Minimal**：图片放在 [`examples/Minimal/assets`](../examples/Minimal/assets)。`basic_input/` 与
  `collections/` 下的脚本统一用 `Path(__file__).resolve().parents[1] / "assets"` 定位，再
  `str(...)` 传给 `Image`。资产清单见 [examples/Minimal/README.md](../examples/Minimal/README.md)。
- **Gallery**：素材放在 [`examples/Gallery/assets`](../examples/Gallery/assets)：
  - `control_images/`：25 张官方控件图标（分类页、全部控件页、搜索结果与首页卡片使用）；
  - `radio/`：三张本地电台图片，供 FlipView、GridView 与 Image 页使用；这些页面用
    `Path(__file__).resolve().parents[3] / "assets" / "radio"` 定位，Gallery 自包含、不依赖 Minimal 的资产；
  - `GalleryHeaderImage.png`：首页头图；
  - `data/ControlInfoData.json` 与 `LICENSE-WinUI-Gallery.txt`：官方元数据与许可说明。
  [`gallery/theme.py`](../examples/Gallery/gallery/theme.py) 用 `Path(__file__).resolve().parents[1]`
  定义 `GALLERY_ROOT`、`ASSETS_DIR`、`CONTROL_IMAGES_DIR`、`HERO_IMAGE`，其它模块从那里取路径；
  Gallery 的媒体页与集合页展示了本地图片卡片、拉伸模式与圆角用法。
- **自己加图片**：把文件放到对应示例的资产目录，用 `Path(__file__).resolve()` 构造绝对路径。
  不要依赖当前工作目录，也不要手工把中文路径编码成 URI。

## 8. 常见坑

- **`FileNotFoundError: 图片不存在：...`**：本地路径不存在。先检查拼写，再检查是不是相对路径被按了当前工作目录解析；改用 `Path(__file__).resolve()` 的绝对路径。
- **文件存在但图片空白（`SMOKE: image[...] 0x0`）**：文件损坏/格式不支持，或自己把中文路径编码成了 `%E5...`（包括用了 `Path.as_uri()`）。传原始路径字符串即可。
- **直接传 `Path` 对象**：`Image(source=Path(...))` 不是字符串，会被当成原生对象原样设置而失败；用 `str(...)`。
- **`FlipView` 大图不缩放**：给 `FlipView` 设置 `width` / `height` 或 `max_width` / `max_height`，不要让它按图片原始尺寸撑开。
- **`FlipView` 纵向/横向切换异常**：方向在构造时决定；`Vertical` 之后改回 `Horizontal` 不会恢复默认面板。
- **`FlipView` 换 `ItemsStackPanel` 后崩溃**：不要自定义 `items_panel` 为 `ItemsStackPanel`；库已用普通 `StackPanel` 处理纵向。
- **`ItemsRepeater` 改了数据不更新**：修改 `items` / `layout` / `item_template` 后调用 `refresh()`；刷新会重建全部项目，数据多时注意性能。
- **`GridView` 里直接放 `Image`**：每张图片会单独成为一个列表项；要“图片 + 标题”一组时，用 `StackPanel` 把两者包在一项里。

## 下一步

- [09 测试与 Minimal](09-testing-and-minimal.md)：图片解码的冒烟检查与测试命令。
- [03 布局与响应式](03-layout-and-repeaters.md)：`ItemsRepeater` 的布局与响应式细节。
- [04 控件](04-controls.md)：`Image`、`FlipView`、`GridView` 的其它属性与事件。
- [Minimal 的 flip_view.py](../examples/Minimal/collections/flip_view.py)、[grid_view.py](../examples/Minimal/collections/grid_view.py)、[item_repeater.py](../examples/Minimal/collections/item_repeater.py)
- [Gallery 的媒体页](../examples/Gallery/gallery/pages/media/image.py) 与 [Gallery README](../examples/Gallery/README.md)
- 回 [文档首页](README.md)
