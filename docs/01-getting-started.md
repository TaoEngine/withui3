# 01 · 入门：安装、第一个窗口与运行

## 本章目标

从零把 WithUI3 跑起来：准备 Windows 环境、安装依赖、写出并运行“你好 WithUI3”，学会用冒烟模式自动关窗，知道 Minimal 与 Gallery 都在哪里、怎么运行。读完本章，你手上会有一个能响应点击的窗口，并知道下一步学什么。

## 你将学会

- 检查 Windows、Python ≥ 3.13、uv 与仓库环境，并用 `uv sync` 安装依赖；
- 新建 `hello.py`，用 `App(page)`、`StackPanel`、`TextBlock`、`Button` 写出第一个窗口；
- 设置窗口标题、初始尺寸和 Mica 背景；
- 用 `WITHUI3_SMOKE_EXIT_MS` 让窗口自动关闭，做一次快速验证；
- 运行 `examples/Minimal` 里的示例与 `examples/Gallery/Gallery.py`；
- 认识仓库目录，知道遇到问题去哪一章查。

## 1. 准备环境

本手册以**源码仓库**的形式使用 withui3：在包含 `src/withui3`、`examples/`、`docs/` 的仓库根目录工作。

| 需要 | 说明 |
| --- | --- |
| Windows | Windows 10 1809+ / Windows 11；Mica 需要支持它的系统（如 Windows 11），不支持时库会静默忽略背景材质 |
| Python ≥ 3.13 | 版本要求见 [`pyproject.toml`](../pyproject.toml) 的 `requires-python` |
| [uv](https://docs.astral.sh/uv/) | 管理虚拟环境与依赖；本书所有命令都用 `uv` |
| Windows App Runtime | 由 pywinrt 依赖 `winrt-microsoft-windowsappruntime-bootstrap` 在 `App.run()` 时自动引导；缺少运行时会在启动时弹出安装提示（`ON_NO_MATCH_SHOW_UI`） |
| 仓库 | 打开 PowerShell，进入仓库根目录（下文写作“仓库根”） |

`uv sync` 会按 `uv.lock` 创建 `.venv`，并把仓库的 `src/withui3` 以可编辑方式放进这个环境。所以只要用 `uv run ...` 运行脚本，`import withui3` 和所有 `winrt-*` 依赖就都可用，不需要手动设置 `PYTHONPATH`。

```powershell
cd D:\withui3
uv sync
```

同步完成后可以确认版本号（应输出 `0.1.0` 或更新版本）：

```powershell
uv run python -c "import withui3; print(withui3.__version__)"
```

## 2. 第一个窗口：你好 WithUI3

在仓库根**新建一个 `hello.py`**（它是你的临时练习脚本，不属于仓库内容，用完可以删掉），写入：

```python
from withui3 import App, Button, StackPanel, TextBlock
from withui3.enums import Backdrop, HorizontalAlignment, Orientation


def page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=12):
        TextBlock("你好，WithUI3！", font_size=28)
        TextBlock(
            "这是用纯 Python 声明的原生 WinUI 3 窗口。",
            foreground="@TextFillColorSecondaryBrush",
            text_wrapping=True,
        )
        status = TextBlock("准备就绪", foreground="@TextFillColorSecondaryBrush")

        def clicked(_sender, _args) -> None:
            status.text = "你点击了按钮！"

        Button(
            "点我",
            on_click=clicked,
            horizontal_alignment=HorizontalAlignment.Left,
        )


if __name__ == "__main__":
    app = App(page)
    app.window_title = "你好 WithUI3"
    app.window_size = (520, 320)
    app.window_backdrop = Backdrop.Mica
    app.run()
```

保存后在仓库根运行：

```powershell
uv run hello.py
```

应该会弹出一个 520×320 的窗口：上方是标题与说明文字，中间有一行状态文字，下面是一个“点我”按钮；点击按钮，状态文字变成“你点击了按钮！”。关闭窗口，脚本结束。

逐段看发生了什么：

- **`page()` 是页面构建函数**。`App.run()` 会先引导 Windows App SDK、创建窗口，再调用 `page()` 来搭建界面。你不需要手动“显示”控件：在 `page()` 里构造的控件会自动进入窗口。
- **`with StackPanel(...)` 打开了父容器上下文**。缩进里的 `TextBlock`、`Button` 在创建的那一刻自动成为这个 `StackPanel` 的子元素，并按从上到下的顺序排列；`spacing=12` 是相邻子元素的间距。
- **`status` 保存的是控件包装对象**。它既已经在界面里，也能在 Python 里继续访问。点击“点我”触发 `clicked`，回调里改 `status.text`，界面立即更新。这是 withui3 最简单的状态更新方式（更多见 [06 事件与状态](06-events-and-state.md)）。
- **`App(page)` 是应用对象**。默认标题是 `"WithUI3"`、初始尺寸 800×600、无背景材质；默认还会把页面包进一层可纵向滚动的 `ScrollViewer`，并加 16 DIP 内边距（后面会用到这点）。我们在 `run()` 之前改了标题、初始尺寸和 Mica 背景。
- **`app.run()` 会阻塞**，直到窗口关闭才返回；关闭窗口后脚本结束。启动或构页失败时，库会打印 traceback 并以退出码 1 结束。

> 第一次运行若窗口没有出现、或者一点就闪退，先看 [11 排错与已知限制](11-troubleshooting.md) 的“环境与启动”。

## 3. 窗口外观：标题、尺寸与 Mica

窗口外观全部由 `App` 实例的属性控制，**并且要在 `app.run()` 之前设置**。把上面的 `hello.py` 换成更小的“只调外观”版本，也可以单独运行：

```python
from withui3 import App, StackPanel, TextBlock
from withui3.enums import Backdrop, Orientation


def page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        TextBlock("窗口外观由 App 的属性决定。")
        TextBlock(
            "标题、初始尺寸和背景都可以在 run() 之前设置。",
            text_wrapping=True,
        )


if __name__ == "__main__":
    app = App(page)
    app.window_title = "我的第一个 WinUI 3 窗口"
    app.window_size = (480, 300)          # 初始尺寸：宽 x 高，单位 DIP
    app.window_backdrop = Backdrop.Mica   # Windows 11 的云母材质
    app.run()
```

`App` 上常用的窗口属性：

| 属性 | 默认值 | 说明 |
| --- | --- | --- |
| `window_title` | `"WithUI3"` | 窗口标题文字 |
| `window_size` | `(800, 600)` | 初始窗口尺寸（宽, 高），单位是 DIP；设置后会按屏幕 DPI 换算成物理像素 |
| `window_backdrop` | `None` | `Backdrop.Mica`、`Backdrop.Acrylic` 或 `Backdrop.Default`（不使用材质）；Mica 需要支持的 Windows 版本，不支持时会静默忽略 |
| `window_min_size` | `None` | 最小窗口尺寸（宽, 高）DIP；`None` 表示不限制，例如 `(640, 500)` |

要让 Mica 透出来，**不要让页面根元素盖上一整块不透明背景**。上面的 `StackPanel` 没有设置 `background`，所以是透明的；用了 `background="#FFFFFF"` 的根元素会把材质完全遮住。使用主题画刷（`@CardBackgroundFillColorDefaultBrush` 等）或部分透明背景是常见做法，详见 [07 窗口、标题栏与应用](07-windows-titlebar-and-app.md) 与 [05 颜色、主题与样式](05-colors-theme-and-styles.md)。

`App` 还有三个关键字参数，决定页面外面套什么容器：

| 参数 | 默认值 | 作用 |
| --- | --- | --- |
| `scrollable` | `True` | 自动把页面根元素放进一个只能纵向滚动的 `ScrollViewer`；设为 `False` 时根元素直接铺满窗口，由页面自己安排滚动（固定外壳、导航应用常用） |
| `content_padding` | `16` | 只作用于自动添加的 `ScrollViewer` 的内边距，接受数字、1/2/4 元组 |
| `extends_content_into_title_bar` | `False` | 让页面里的原生 `TitleBar` 成为窗口标题栏，见 [07 窗口、标题栏与应用](07-windows-titlebar-and-app.md) |

现在只需要记住：`App(page)` 默认会给你一层带 16 DIP 内边距的纵向滚动容器。这是为什么第一章的窗口四周有一点空白，也是为什么后面的布局示例通常不需要自己再加页面级滚动。做“标题栏 + 导航 + 内容”这种固定外壳时，会用 `App(page, scrollable=False, ...)`，那是第七章的内容。

## 4. 用冒烟模式自动关窗

调试时不想每次都手动点关闭按钮？设置环境变量 `WITHUI3_SMOKE_EXIT_MS`（毫秒）：

```powershell
$env:WITHUI3_SMOKE_EXIT_MS = "1200"
uv run hello.py
Remove-Item Env:\WITHUI3_SMOKE_EXIT_MS
```

窗口会正常打开，大约 1.2 秒后自动关闭，终端里会多出几行标记：

```text
SMOKE: launched
SMOKE: activated
SMOKE: closed
```

- 值为正整数毫秒时启用；不设置、为 `0` 或无法解析为整数时按普通模式运行（窗口一直开着直到你关闭）。
- 还可以设置 `$env:WITHUI3_SMOKE_INTERACT = "1"`：库会在首帧后用代码触发页面里的第一批交互控件（例如第一个带 `on_click` 的 `Button`），并打印 `SMOKE: interact ...` 和各 `TextBlock` 的文本。它用于自动化验证事件绑定，平时不必设置。
- 测试脚本依赖三条 `SMOKE:` 标记、退出码为 0 和空 stderr 来判定成功；页面含 `Image` 时，还会在关窗前打印 `SMOKE: image[i] WxH`（例如 `SMOKE: image[3] 3000x3000`），`0x0` 表示图片解码失败。详见 [09 测试与 Minimal](09-testing-and-minimal.md)。

> 冒烟环境变量会留在当前 PowerShell 会话里。如果下一次运行窗口“自己一闪而过”，先执行 `Remove-Item Env:\WITHUI3_SMOKE_EXIT_MS -ErrorAction SilentlyContinue` 和 `Remove-Item Env:\WITHUI3_SMOKE_INTERACT -ErrorAction SilentlyContinue`。

## 5. 运行仓库里的示例

不需要先自己写代码：仓库自带两类示例，都可以直接运行。

### Minimal：最小可运行示例

[`examples/Minimal`](../examples/Minimal/README.md) 是给 Agent 与用户对照用的最小示例集（冒烟、语法基准、特性验证）。Python 文件里**不写注释、不写 docstring**，只保留能跑的最小代码。例如：

```powershell
uv run "examples\Minimal\basic_input\button.py"
```

它的页面函数大致长这样（下面的代码本身也可以保存为 `.py` 用 `uv run` 运行）：

```python
from withui3 import App, Button, StackPanel, TextBlock
from withui3.enums import Backdrop, HorizontalAlignment, Orientation
from withui3.styles import ButtonStyle


def example_page() -> None:
    with StackPanel(orientation=Orientation.Vertical, spacing=8):
        Button("最简单的按钮")
        Button("显眼的按钮", style=ButtonStyle.Accent)
        Button("低调的按钮", style=ButtonStyle.Subtle)
        Button(
            "覆盖纵向布局的按钮",
            horizontal_alignment=HorizontalAlignment.Stretch,
        )


if __name__ == "__main__":
    app = App(example_page)
    app.window_title = "按钮展示"
    app.window_size = (480, 320)
    app.window_backdrop = Backdrop.Mica
    app.run()
```

> 为了便于阅读，这里做了精简；实际文件是 `examples/Minimal/basic_input/button.py`，以它为准。这里提前出现了 `ButtonStyle` 与 `HorizontalAlignment`，第 02、04、05 章会解释。

### Gallery：仿官方 Gallery 的完整演示

[`examples/Gallery`](../examples/Gallery/README.md) 是仿微软 WinUI Gallery 的中文控件库（25 个控件页、示例实时预览、底部“源代码”折叠栏、Mica 与系统深浅主题、响应式布局）。它代码里有详细中文注释，是学习完整写法的最佳参考：

```powershell
uv run "examples\Gallery\Gallery.py"
```

想直接打开某个控件页，可以设置启动页（页面 UniqueId）：

```powershell
$env:WITHUI3_GALLERY_START_PAGE = "Button"
uv run "examples\Gallery\Gallery.py"
Remove-Item Env:\WITHUI3_GALLERY_START_PAGE
```

可用取值与 Gallery 的完整结构见 [Gallery README](../examples/Gallery/README.md)。

### 一次运行全部 Minimal 示例

```powershell
uv run python tests\smoke_minimal.py
```

`tests/smoke_minimal.py` 会自动为每个 Minimal 示例设置冒烟环境变量并逐个启动，检查退出码、stderr、`SMOKE:` 标记和图片解码，最后汇总通过数量。运行前不需要手动设置环境变量（细节见 [09 测试与 Minimal](09-testing-and-minimal.md) 与 [`tests/README.md`](../tests/README.md)）。

## 6. 仓库地图

```text
withui3/
├─ src/withui3/      # 库本体：App、Element、控件、布局、枚举、样式（唯一需要 import 的包）
├─ examples/
│  ├─ Minimal/       # 最小可运行示例（Agent 发烟与语法基准；Python 文件无注释、无 docstring）
│  └─ Gallery/       # 仿官方 WinUI Gallery 的中文完整示例（详细注释、Mica、响应式）
├─ docs/             # 你正在读的用户手册（README + 01–11 章），可直接编辑
├─ agents/           # 开发 Agent 的内部档案：架构、规范、技术坑、取舍；不是用户教程
├─ tests/            # 冒烟与约定检查脚本（smoke_minimal.py、smoke_gallery.py、check_conventions.py 等）
├─ pyproject.toml    # 项目依赖、Python 版本要求与构建配置
├─ uv.lock           # 锁定的依赖版本
└─ README.md         # 仓库短入口：定位、安装、最短示例
```

各类材料的分工与风格约定，[文档首页](README.md) 里有一张完整对照表。记住：**Minimal 求最小、Gallery 求完整、docs 讲清楚、agents 记内部、tests 做验证**。

## 7. 常见坑

- **控件必须在页面函数里创建。** `page()` 由 `App.run()` 在 Windows App SDK 引导完成之后调用；不要在模块顶层实例化控件（例如 `label = TextBlock("你好")` 写在 `def page` 外面）。模块顶层只放 `import`、常量、纯 Python 数据和函数定义。否则启动时可能抛出“没有注册类”并退出；`@` 主题画刷也需要在应用启动后才能解析。
- **用 `uv run`（或项目虚拟环境）运行脚本。** 全局 Python 里通常没有 `winrt-*` 依赖，也找不到 `withui3`。所有命令都在仓库根执行。
- **窗口一闪而过。** 通常是当前终端还留着 `WITHUI3_SMOKE_EXIT_MS` 或 `WITHUI3_SMOKE_INTERACT`，按上一节的方法清除。
- **`App.run()` 之前设置窗口属性。** `window_title`、`window_size`、`window_min_size`、`window_backdrop` 在 `run()` 时读取；`run()` 之后再改不会影响已经创建的窗口。
- **Mica 没效果。** 确认系统支持（如 Windows 11）且页面根元素没有盖不透明背景；在不支持的 Windows 版本上，库会静默忽略 Mica。
- **只支持 Windows。** 在非 Windows 平台上 `App.run()` 会直接抛出 `RuntimeError("withui3 只支持 Windows")`。
- **页面不能为空。** `page()` 至少创建一个顶层控件，否则启动时报错“页面没有创建任何元素”。

## 下一步

现在你已经能运行窗口了。下一章拆开 `with` 的语法：[02 声明式语法](02-declarative-syntax.md)。

## 相关文档

- [02 声明式语法](02-declarative-syntax.md)
- [07 窗口、标题栏与应用](07-windows-titlebar-and-app.md)
- [09 测试与 Minimal](09-testing-and-minimal.md)
- [11 排错与已知限制](11-troubleshooting.md)
- [Minimal README](../examples/Minimal/README.md) · [Gallery README](../examples/Gallery/README.md) · [文档首页](README.md)
