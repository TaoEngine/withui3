# 架构

WithUI3 只做一件事：把 pywinrt 的命令式控件树包装成声明式 Python 代码。所有
控件、属性、事件仍然是 WinRT 投影本身，库不生成 XAML，也不维护自己的渲染层。

## 1. 元素模型

`withui3._core.Element` 是所有控件的基类。子类只声明四类元数据：

| 元数据 | 含义 | 例子 |
|---|---|---|
| `_native_type` | 对应的 pywinrt 原生类 | `StackPanel` |
| `_primary_attr` | 位置参数写到哪 | `Button` → `content`，`TextBlock` → `text` |
| `_content_attr` | 单值内容属性 | `content` |
| `_children_attr` | 子元素集合属性 | `children`、`items` |
| `_icon_attr` | 图标属性 | `MenuFlyoutItem.icon` |
| `_supports_flyout` | 是否接受 `MenuFlyout` | `Button`、`SplitButton` |

构造顺序：

```
创建原生控件
  → 位置参数（content / text）
  → 绑事件（只有原生存在 add_<event> 才算事件）
  → 设关键字属性（items/style 等有专门处理，其余直接 setattr）
  → 挂到当前 with 父元素；没有父元素就记为顶层元素
```

事件先于属性绑定，是为了让 `is_checked=True`、`value=800` 这类初始值触发的
事件也能进入用户回调。

## 2. with 上下文

模块级 `_stack` 保存当前父元素。`Element.__enter__` 入栈、`__exit__` 出栈；
元素构造时读取 `_stack[-1]` 并调用父元素的 `_add_child`。挂载规则按优先级：

1. `MenuFlyout` → 父元素的 `flyout`；
2. `FontIcon`：父元素有 `_icon_attr` 时写入 `icon`；父元素已有字符串
   `content` 时，把图标和文字组合进一个横向 `StackPanel` 再作为内容；
3. 父元素有 `_children_attr` → 追加到集合；
4. 父元素有 `_content_attr` → 赋给 `content`；
5. 否则抛 `TypeError`。

`_live` 保存页面创建过的全部包装对象，防止 Python 侧被 GC 后事件回调丢失。
`_roots` 收集顶层元素，页面结束后由 `App` 合并成窗口内容。

## 3. 属性与装箱

- 属性名直接使用 pywinrt 的 snake_case；写错就是原生 `AttributeError`。
- 原生 `object` 属性（`content`、`header`、`on_content` 等）收到 `str` 时用
  `box_string()` 装箱；`items` 里的字符串同理。
- 枚举属性只接受原生枚举成员。`withui3.enums` 用 PascalCase 门面暴露
  `Orientation.Vertical` 这类名字，值仍是原生成员。
- `style=ButtonStyle.Accent` 会去 `Application.current.resources` 查
  `AccentButtonStyle`，再 `as_(Style)` 赋给控件。

### 图片与 FlipView

- `Image.source` 收到字符串时：带 scheme 的 URI 直接交给 `BitmapImage`；本地
  路径按当前工作目录解析后转成 `file:///` 字符串。**保留 Unicode、不做百分号
  编码**：实测 WinUI 加载 `%E5%AE%89...` 形式的中文路径会 `ImageFailed`。
- 原生 `FlipView` 没有 `Orientation` 属性。`orientation=Orientation.Vertical`
  时把 `items_panel` 换成纵向 `StackPanel`；换 `ItemsStackPanel` 会让 FlipView
  在首帧布局时原生崩溃（`-1073741189`），所以用普通 `StackPanel`。
- FlipView 的 item 容器默认按内容自然尺寸布局，`FlipView.__init__` 会把
  `HorizontalContentAlignment`/`VerticalContentAlignment` 设成 Stretch，
  否则 3000px 的图片不会缩到 400×270 的视口里。

### ItemsRepeater 与布局

原生 `ItemsRepeater.ItemTemplate` 需要 `DataTemplate`/`IElementFactory`，而
pywinrt 没有 `IElementFactory` 投影，Python 模板无法直接挂上去。因此
`withui3.ItemsRepeater` 是 Python 侧实现：

- 原生根元素是一个 `Grid`；`layouts.make_host(layout)` 决定内部面板：
  `StackPanel`（StackLayout）、`VariableSizedWrapGrid`（UniformGrid/Flow）、
  两列 `StackPanel`（VariedImageSizeLayout）
- 每个数据项在 `capture_elements()` 里调用模板函数：临时清空 `with` 栈，把模板
  创建的顶层元素收进 bucket，再挂到布局面板
- `refresh()` 清空面板后重建；当前没有虚拟化/回收，所有项目都是一次性创建

### 值转换

- 颜色字符串（`#RRGGBB` / 颜色名）→ `SolidColorBrush`；浅色 `background` 会把
  该元素的 `RequestedTheme` 设为 `Light`
- `margin` / `padding` / `border_thickness` / `corner_radius` 的数字简写 →
  四边一致的 `Thickness` / `CornerRadius`
- `text_wrapping` 的 bool → `TextWrapping`
- `Element.__setattr__` 会把非下划线、非类属性的赋值转发到原生属性，
  所以 `preview.fill = brush` 这类代码真的生效
- `StackPanel` 的 `border_*` 通过内部套一层 `Border` 实现

## 4. 事件适配

`on_<event>` 映射到原生 `add_<event>`。订阅时包一层：

```python
def wrapper(_sender, args, handler=handler, element=self):
    try:
        handler(element, args)     # sender 是包装对象，不是裸 WinRT 对象
    except BaseException:
        traceback.print_exc()      # 绝不穿回原生层
```

包装对象提供 `content`、`text`、`selected_item` 的 Python 值视图；其余属性通过
`__getattr__` 转发到 `self.native`。需要原生对象时用 `element.native`。

## 5. 应用生命周期

`App` 构造只保存配置，不创建任何 XAML 对象。`run()` 的顺序：

```
SetProcessDpiAwarenessContext(-4)
initialize(ON_NO_MATCH_SHOW_UI)
Application.start(...)                 # 阻塞
  _on_launched:
    合并 XamlControlsResources
    Window() → title → system_backdrop
    构建页面（用户 page 函数）
    win.content = ScrollViewer(content=根元素)
    activate
    SetWindowPos（必须在 activate 之后）
    冒烟定时器（可选）
  窗口关闭 → Application.current.exit()
shutdown()
```

`Application` 子类同时实现 `IXamlMetadataProvider`，三个方法转发给
`XamlControlsXamlMetaDataProvider`，否则控件模板/资源解析不可用。

### 窗口尺寸

`Window.bounds` 在首次 `activate()` 时会被 WinUI 重置为默认大小，activate 之前的
`SetWindowPos` 会被覆盖。因此尺寸在 activate 之后设置。查找 HWND 时按“当前进程
+ `WinUIDesktopWin32WindowClass` + 标题”枚举窗口，避免误抓同类的其它 WinUI 窗口。

尺寸按 DIP 传入，用 `GetDpiForWindow()` 换算成物理像素后 `SetWindowPos`。

### 页面容器

页面根元素外面固定套一个 `ScrollViewer`：小窗口内容超长时可以滚动，并给页面
默认 16 DIP 内边距（WinUI Gallery 的页面也是这么做的）。这层容器不暴露给用户，
`win.content` 是 ScrollViewer，页面元素仍是它的 content。

## 6. 冒烟协议

`WITHUI3_SMOKE_EXIT_MS` 打开冒烟模式：启动后打印 `SMOKE: launched/activated`，
可选 `WITHUI3_SMOKE_INTERACT=1` 用代码触发第一个可交互控件，然后定时关窗并打印
`SMOKE: closed`。`tests/smoke_examples.py` 依赖这些标记、退出码和空 stderr 判定
示例是否正常。

冒烟交互包括：按钮 automation peer invoke、CheckBox 勾选、ToggleSwitch 切换、
Slider/RatingControl 赋值、ComboBox/RadioButtons 改选中项，最后打印所有
`TextBlock` 的文本，用来确认事件回调真的改了界面。

有 `Image` 时还会在关窗前的 60% 时间点打印 `SMOKE: image[i] WxH`；`0x0`
说明 `ImageFailed`，`tests/smoke_examples.py` 会把它判为失败。

## 7. 已知取舍

- 页面构建必须在 `Application.start` 的回调里；提前实例化控件会
  `OSError -2147221164`（没有注册类）。
- UI 线程是 STA，跨线程访问控件会 `RPC_E_WRONG_THREAD`；库本身不做线程调度。
- 回调异常一律捕获并打印，因为异常穿回原生层会让进程直接退出（实测）。
- 目前只实现了 `examples/Controls` 需要的控件；新增控件只需补元数据。
