# 控件树、布局与常用控件

> 先跑 `scripts/env_report.py` 体检；可直接运行的骨架见 `scripts/minimal_app.py`。
> 名字一律用原生投影（`snake_case`），没有别名；写错就是 `AttributeError`。

## 1. 三个动作

```python
panel = StackPanel()            # 创建：无参构造
panel.spacing = 12              # 设属性
panel.children.append(child)    # 追加到父节点的集合属性（单值属性用 = 赋值）
```

单值容器用属性：`Border.child`、`ScrollViewer.content`、`ContentControl.content`、`Window.content`。

## 2. 布局容器

| 容器 | 关键属性 |
|---|---|
| `StackPanel` | `orientation`（`Orientation.HORIZONTAL`/`VERTICAL`）、`spacing` |
| `Grid` | `row_definitions` / `column_definitions` 集合、`row_spacing` / `column_spacing` |
| `Border` | `child`、`padding`、`corner_radius`、`border_thickness`、`background` |
| `ScrollViewer` | `content`、`vertical_scroll_bar_visibility` |
| `RelativePanel` | 子元素用 `RelativePanel.set_below()` 等附加属性 |
| `Canvas` | 子元素用 `Canvas.set_left()` / `set_top()` |

`Thickness` / `CornerRadius` 这类结构体**可以直接给 tuple** `[实测]`：

```python
border.padding = (16, 8)          # 水平, 垂直
border.corner_radius = 8
```

`Grid` 的行列定义（细节 `[未验证]`，先照这个写再按报错调）：

```python
from winrt.microsoft.ui.xaml import GridLength, GridUnitType

grid.column_definitions.append(ColumnDefinition())      # 里面没有 GridLength
grid.column_definitions[0].width = GridLength(1, GridUnitType.STAR)
Grid.set_column(child, 1)                               # 附加属性：静态方法 set_<name>
```

## 3. 常用控件

```python
TextBlock(text="标题", font_size=28)
Button()                       # content 是 object：放控件最省事，放 str 要 box_string
TextBox(placeholder_text="请输入", header="姓名")
CheckBox(is_checked=True)      # IReference<bool>：直接收 True/False/None
Image()                        # source 见 resources-images-theme.md
ProgressRing(is_active=True)
```

四个构造事实 `[实测]`：`TextBlock.text` 直接收 `str`；`Button.content` / `Window.content` 是 `object`/`UIElement`；`CheckBox.is_checked` 不需要装箱；枚举属性只收枚举成员（传 `False` 给枚举属性会失败）。

## 4. 事件

```python
def on_click(sender, args): ...
button.add_click(on_click)      # 返回 EventRegistrationToken
button.remove_click(token)      # 取消
```

handler 固定两个位置参数 `(sender, args)`；想用 `lambda` 就写两个形参。回调在**抛事件的线程**上执行，XAML 事件就是 UI 线程。

## 5. 列表

小数据量直接往 `items` 里塞控件最简单 `[实测]`：

```python
for name in names:
    item = TextBlock(); item.text = name
    list_view.items.append(item)
```

`items_source` 需要一个 WinRT 可绑定集合（C# 侧的对象），**Python 列表不能直接赋值** `[未验证]`；别在这上面浪费时间，先用手动 append。

## 6. 对话框与浮出

```python
from winrt.microsoft.ui.xaml.controls import ContentDialog

dialog = ContentDialog()
dialog.title = "删除？"
dialog.content = TextBlock(text="不可撤销")
dialog.xaml_root = window.content.xaml_root      # 必须给，否则 show_async 报错
dialog.primary_button_text = "删除"
result = dialog.show_async().get()               # 在 UI 线程上调 get() 会 RuntimeError
```

`show_async()` 的返回值要么 `await`（asyncio），要么用 `completed` 回调；`MenuFlyout` 挂到 `button.flyout` 上，菜单项用 `items.append(MenuFlyoutItem(...))`。

## 7. 尺寸单位

XAML 的长度都是 DIP（96 DPI 下的逻辑像素），不是物理像素。窗口尺寸同理，见 `runtime-lifecycle.md` §8。
