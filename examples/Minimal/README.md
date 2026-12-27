# Minimal

`examples/Minimal` 是给 Agent 用的最小控件示例集，主要用于：

- 冒烟测试（真实窗口启动、退出码、stderr、`SMOKE:` 标记与图片解码）
- 语法优化与代码生成的最小对照样例
- 窗口、组件与库特性的最小验证基线

需要完整、可交互的官方风格集成样例时请看 [Gallery](../Gallery/README.md)；
用户文档索引见 [docs/README.md](../../docs/README.md)，测试说明见
[tests/README.md](../../tests/README.md)。

## 约定

- 每个 `.py` 都是可独立运行的最小应用：页面用 `with` 声明元素树，最后由
  `App(...)` 启动。
- **不写任何注释，也不写模块、函数或类 docstring**；保持最小、清晰、可运行。
- 可以保留中文窗口标题与控件文案；不要加入调试代码或额外抽象。
- 示例不依赖当前工作目录：图片通过
  `Path(__file__).resolve().parents[1] / "assets"` 定位。

## 目录结构

```text
examples/Minimal/
├─ README.md
├─ assets/
│  ├─ 安徽交通广播.jpg
│  ├─ 安徽生活广播.jpg
│  └─ 安徽音乐广播.jpg
├─ basic_input/
│  ├─ button.py
│  ├─ check_box.py
│  ├─ color_picker.py
│  ├─ combo_box.py
│  ├─ drop_down_button.py
│  ├─ hyperlink_button.py
│  ├─ radio_button.py
│  ├─ rating_control.py
│  ├─ repeat_button.py
│  ├─ slider.py
│  ├─ split_button.py
│  ├─ toggle_button.py
│  ├─ toggle_split_button.py
│  └─ toggle_switch.py
└─ collections/
   ├─ flip_view.py
   ├─ grid_view.py
   └─ item_repeater.py
```

## 示例清单（17 个 Python 文件）

| 文件 | 内容 |
| --- | --- |
| `basic_input/button.py` | `Button`：文字/内容、`Accent` 与 `Subtle` 样式、拉伸与尺寸 |
| `basic_input/check_box.py` | `CheckBox`：两态、三态、默认选中与禁用 |
| `basic_input/color_picker.py` | `ColorPicker`：色谱形状、滑块、通道输入、Hex 与 Alpha 选项 |
| `basic_input/combo_box.py` | `ComboBox`：选择、可编辑输入与禁用 |
| `basic_input/drop_down_button.py` | `DropDownButton` 与 `MenuFlyout` |
| `basic_input/hyperlink_button.py` | `HyperlinkButton`：链接与禁用 |
| `basic_input/radio_button.py` | `RadioButton` / `RadioButtons` |
| `basic_input/rating_control.py` | `RatingControl`：评分、占位星、只读与禁用 |
| `basic_input/repeat_button.py` | `RepeatButton`：点击计数与禁用 |
| `basic_input/slider.py` | `Slider`：范围、步进、刻度、垂直方向与禁用 |
| `basic_input/split_button.py` | `SplitButton` 与 `MenuFlyout` |
| `basic_input/toggle_button.py` | `ToggleButton`：默认打开与禁用 |
| `basic_input/toggle_split_button.py` | `ToggleSplitButton` 与 `MenuFlyout` |
| `basic_input/toggle_switch.py` | `ToggleSwitch`：状态输出、开/关内容与禁用 |
| `collections/flip_view.py` | `FlipView`：横向与纵向轮播，使用 `assets/` 图片 |
| `collections/grid_view.py` | `GridView`：图片与标题、选中结果输出 |
| `collections/item_repeater.py` | `ItemsRepeater`：布局切换、长列表、`FlowLayout`、混合类型、嵌套、颜色联动、食谱筛选与排序 |

## 运行

在工作区根目录执行单个文件：

```powershell
uv run "examples\Minimal\basic_input\button.py"
uv run "examples\Minimal\collections\flip_view.py"
```

看不到窗口时，可以手动开启冒烟模式（启动后自动关窗，并用代码触发可交互控件）：

```powershell
$env:WITHUI3_SMOKE_EXIT_MS = "900"
$env:WITHUI3_SMOKE_INTERACT = "1"
uv run "examples\Minimal\basic_input\check_box.py"
```

一次启动并检查全部 17 个 Minimal 示例：

```powershell
uv run python tests\smoke_minimal.py
```

`tests/smoke_minimal.py` 会为每个子进程自动设置 `WITHUI3_SMOKE_EXIT_MS=900` 与
`WITHUI3_SMOKE_INTERACT=1`，并检查退出码为 0、stderr 为空、`SMOKE: launched` /
`SMOKE: activated` / `SMOKE: closed` 标记齐全，以及图片没有出现
`SMOKE: image[...] 0x0` 的解码失败输出。

## 图片资产

`assets/` 下的三张图片是仓库既有的本地素材，不联网下载：

- `assets/安徽交通广播.jpg`
- `assets/安徽生活广播.jpg`
- `assets/安徽音乐广播.jpg`

`collections/flip_view.py` 与 `collections/grid_view.py` 通过
`Path(__file__).resolve().parents[1] / "assets"` 定位这些图片，并把 `str(...)`
传给 `Image` 或 `GridView` 的项数据，因此从任意工作目录启动都能正常加载。
