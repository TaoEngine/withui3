"""控件封装。

类名与原生控件一一对应；没有额外的命名转换，属性名就是 pywinrt 的
snake_case 投影名。每个类只声明“内容怎么挂、子元素往哪放”。
"""

from __future__ import annotations

from winrt.microsoft.ui.xaml.controls import (
    AutoSuggestBox as _AutoSuggestBox,
    Button as _Button,
    CheckBox as _CheckBox,
    ColorPicker as _ColorPicker,
    ComboBox as _ComboBox,
    DropDownButton as _DropDownButton,
    Expander as _Expander,
    FlipView as _FlipView,
    FontIcon as _FontIcon,
    Grid as _NativeGrid,
    GridView as _GridView,
    HyperlinkButton as _HyperlinkButton,
    Image as _Image,
    InfoBadge as _InfoBadge,
    InfoBar as _InfoBar,
    ListView as _ListView,
    ListViewItem as _ListViewItem,
    MenuFlyout as _MenuFlyout,
    MenuFlyoutItem as _MenuFlyoutItem,
    MenuFlyoutSeparator as _MenuFlyoutSeparator,
    NavigationView as _NavigationView,
    NavigationViewItem as _NavigationViewItem,
    NavigationViewItemHeader as _NavigationViewItemHeader,
    NavigationViewItemSeparator as _NavigationViewItemSeparator,
    ProgressBar as _ProgressBar,
    ProgressRing as _ProgressRing,
    RadioButton as _RadioButton,
    RadioButtons as _RadioButtons,
    RatingControl as _RatingControl,
    Slider as _Slider,
    SplitButton as _SplitButton,
    TextBlock as _TextBlock,
    TextBox as _TextBox,
    TitleBar as _TitleBar,
    ToggleSplitButton as _ToggleSplitButton,
    ToggleSwitch as _ToggleSwitch,
)
from winrt.microsoft.ui.xaml.controls.primitives import (
    RepeatButton as _RepeatButton,
    ToggleButton as _ToggleButton,
)
from winrt.microsoft.ui.xaml.shapes import (
    Ellipse as _Ellipse,
    Rectangle as _Rectangle,
)

from ._core import Element, capture_elements
from .layouts import StackLayout, make_host


# ---------------------------------------------------------------------- 文本


class TextBlock(Element):
    _native_type = _TextBlock
    _primary_attr = "text"


# ---------------------------------------------------------------------- 按钮


class Button(Element):
    _native_type = _Button
    _primary_attr = "content"
    _content_attr = "content"
    _supports_flyout = True


class RepeatButton(Button):
    _native_type = _RepeatButton


class HyperlinkButton(Button):
    _native_type = _HyperlinkButton


class DropDownButton(Button):
    _native_type = _DropDownButton


class SplitButton(Element):
    _native_type = _SplitButton
    _primary_attr = "content"
    _content_attr = "content"
    _supports_flyout = True


class ToggleSplitButton(SplitButton):
    _native_type = _ToggleSplitButton


class ToggleButton(Element):
    _native_type = _ToggleButton
    _primary_attr = "content"
    _content_attr = "content"


class CheckBox(ToggleButton):
    _native_type = _CheckBox


class RadioButton(ToggleButton):
    _native_type = _RadioButton


class ToggleSwitch(Element):
    _native_type = _ToggleSwitch
    _object_props = frozenset({"header", "on_content", "off_content"})


# ---------------------------------------------------------------------- 输入


class ComboBox(Element):
    _native_type = _ComboBox
    _children_attr = "items"
    _object_props = frozenset({"header"})


class RadioButtons(Element):
    _native_type = _RadioButtons
    _children_attr = "items"
    _object_props = frozenset({"header"})


class Slider(Element):
    _native_type = _Slider
    _object_props = frozenset({"header"})


class RatingControl(Element):
    _native_type = _RatingControl


class ColorPicker(Element):
    _native_type = _ColorPicker


class TextBox(Element):
    _native_type = _TextBox
    _object_props = frozenset({"header"})


# ---------------------------------------------------------------------- 形状


class Rectangle(Element):
    _native_type = _Rectangle


class Ellipse(Element):
    _native_type = _Ellipse


# ---------------------------------------------------------------------- 集合与媒体


class FlipView(Element):
    _native_type = _FlipView
    _children_attr = "items"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from winrt.microsoft.ui.xaml import HorizontalAlignment, VerticalAlignment

        # FlipViewItem 默认按内容自然尺寸布局，图片会撑到原始像素；
        # 让容器跟随 FlipView 的宽高，Image 才能按 Uniform 缩放。
        if "horizontal_content_alignment" not in kwargs:
            self.native.horizontal_content_alignment = HorizontalAlignment.STRETCH
        if "vertical_content_alignment" not in kwargs:
            self.native.vertical_content_alignment = VerticalAlignment.STRETCH

    def _set_prop(self, name, value):
        if name == "orientation":
            _apply_flipview_orientation(self.native, value)
            return
        super()._set_prop(name, value)


class Image(Element):
    _native_type = _Image

    def _set_prop(self, name, value):
        if name == "source":
            setattr(self.native, "source", _image_source(value))
            return
        super()._set_prop(name, value)


class GridView(Element):
    _native_type = _GridView
    _children_attr = "items"


class ItemsRepeater(Element):
    """数据驱动的重复器：Python 列表 + Python 模板 → 原生面板。"""

    _native_type = _NativeGrid

    def __init__(self, *args, **kwargs) -> None:
        object.__setattr__(self, "items", [])
        object.__setattr__(self, "item_template", None)
        object.__setattr__(self, "layout", None)
        super().__init__(*args, **kwargs)
        self.refresh()

    def _set_prop(self, name, value) -> None:
        if name in ("items", "item_template", "layout"):
            object.__setattr__(self, name, value)
            return
        super()._set_prop(name, value)

    def refresh(self) -> None:
        self.native.children.clear()
        host = make_host(self.layout if self.layout is not None else StackLayout())
        self.native.children.append(host.panel)

        template = self.item_template
        if template is None:
            return
        for item in list(self.items):
            with capture_elements() as created:
                template(item)
            if not created:
                continue
            if len(created) == 1:
                host.add(created[0].native)
            else:
                from winrt.microsoft.ui.xaml.controls import (
                    StackPanel as NativeStackPanel,
                )

                panel = NativeStackPanel()
                for extra in created:
                    panel.children.append(extra.native)
                host.add(panel)


# ---------------------------------------------------------------------- 菜单


class MenuFlyout(Element):
    _native_type = _MenuFlyout
    _is_flyout = True
    _children_attr = "items"


class MenuFlyoutItem(Element):
    _native_type = _MenuFlyoutItem
    _primary_attr = "text"
    _icon_attr = "icon"


class MenuFlyoutSeparator(Element):
    """菜单项之间的分隔线；可放进 MenuFlyout 的 items。"""

    _native_type = _MenuFlyoutSeparator


class FontIcon(Element):
    _native_type = _FontIcon
    _is_icon = True


# ---------------------------------------------------------------------- 导航与反馈


class AutoSuggestBox(Element):
    """带建议下拉的搜索框；建议项通过 ``items=[...]`` 提供。"""

    _native_type = _AutoSuggestBox
    _children_attr = "items"
    _object_props = frozenset({"header"})


class NavigationViewItem(Element):
    """NavigationView 的导航项；可嵌套子项并使用 FontIcon 作为图标。"""

    _native_type = _NavigationViewItem
    _primary_attr = "content"
    _content_attr = "content"
    _icon_attr = "icon"
    _children_attr = "menu_items"
    _object_props = frozenset({"tag"})


class NavigationViewItemHeader(Element):
    """导航菜单里的分组标题。"""

    _native_type = _NavigationViewItemHeader
    _primary_attr = "content"
    _content_attr = "content"


class NavigationViewItemSeparator(Element):
    """导航菜单里的分隔线。"""

    _native_type = _NavigationViewItemSeparator


class NavigationView(Element):
    """WinUI 原生导航外壳：左侧菜单 + 右侧内容。

    在 ``with NavigationView():`` 中，NavigationViewItem / Header / Separator
    进入 ``menu_items``，其它元素成为内容区域。
    """

    _native_type = _NavigationView
    _content_attr = "content"

    def _add_child(self, child: Element) -> None:
        if isinstance(
            child,
            (NavigationViewItem, NavigationViewItemHeader, NavigationViewItemSeparator),
        ):
            self.native.menu_items.append(child.native)
            return
        if child._is_flyout:
            raise TypeError("NavigationView 不接受 flyout 子元素")
        self._set_content(child)


class InfoBar(Element):
    """页面内状态提示条；用 title / message / severity 声明。"""

    _native_type = _InfoBar
    _primary_attr = "content"
    _content_attr = "content"


# ---------------------------------------------------------------------- 标题栏


class TitleBar(Element):
    """窗口标题栏控件：放入页面并配合 App(extends_content_into_title_bar=True)。"""

    _native_type = _TitleBar
    _content_attr = "content"
    _is_title_bar = True


# ---------------------------------------------------------------------- 进度与状态


class ProgressBar(Element):
    """进度条；minimum、maximum、value、show_error、show_paused 等均为原生属性。"""

    _native_type = _ProgressBar


class ProgressRing(Element):
    """进度环；用 is_active 启停动画，用 is_indeterminate 切换确定/不确定模式。"""

    _native_type = _ProgressRing


class InfoBadge(Element):
    """信息徽标；用 value 显示数字，或通过原生 icon_source 设置图标。"""

    _native_type = _InfoBadge


# ---------------------------------------------------------------------- 展开与列表


class Expander(Element):
    """可展开容器：header 是可见标题，content 是展开后显示的内容。"""

    _native_type = _Expander
    _primary_attr = "content"
    _content_attr = "content"
    _object_props = frozenset({"header"})


class ListView(Element):
    """原生列表视图；子 ListViewItem 进入 items，选择属性与事件照常透传。"""

    _native_type = _ListView
    _children_attr = "items"


class ListViewItem(Element):
    """ListView 的列表项；内容通过 content 声明，原生没有 Icon 属性。"""

    _native_type = _ListViewItem
    _primary_attr = "content"
    _content_attr = "content"


# ---------------------------------------------------------------------- 转换


def _image_source(value):
    """把相对路径 / URL 转成 ImageSource；原生对象原样返回。"""
    from pathlib import Path

    from winrt.microsoft.ui.xaml.media.imaging import BitmapImage
    from winrt.windows.foundation import Uri

    if not isinstance(value, str):
        return value
    if "://" in value or value.startswith(("ms-appx:", "ms-appdata:", "data:")):
        return BitmapImage(Uri(value))

    path = Path(value).expanduser()
    if not path.is_absolute():
        path = Path.cwd() / path
    path = path.resolve()
    if not path.exists():
        raise FileNotFoundError(f"图片不存在：{path}")
    # 注意：Windows App SDK 读不了百分号编码过的中文路径（BitmapImage 会
    # ImageFailed），所以这里保留原始 Unicode，只把反斜杠换成正斜杠。
    return BitmapImage(Uri("file:///" + path.as_posix()))


_VERTICAL_PANEL = None


def _vertical_items_panel_template():
    """FlipView 没有 Orientation 属性，垂直方向要换 ItemsPanel。"""
    global _VERTICAL_PANEL
    if _VERTICAL_PANEL is None:
        from winrt.microsoft.ui.xaml.controls import ItemsPanelTemplate
        from winrt.microsoft.ui.xaml.markup import XamlReader

        xaml = (
            '<ItemsPanelTemplate '
            'xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation" '
            'xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml">'
            '<StackPanel Orientation="Vertical"/>'
            "</ItemsPanelTemplate>"
        )
        _VERTICAL_PANEL = XamlReader.load(xaml).as_(ItemsPanelTemplate)
    return _VERTICAL_PANEL


def _apply_flipview_orientation(native, value):
    from winrt.microsoft.ui.xaml.controls import Orientation as NativeOrientation

    if value == NativeOrientation.VERTICAL:
        native.items_panel = _vertical_items_panel_template()
    elif value == NativeOrientation.HORIZONTAL:
        return
    else:
        raise TypeError(f"FlipView orientation 只接受 Orientation，收到 {value!r}")


__all__ = [
    "AutoSuggestBox",
    "Button",
    "CheckBox",
    "ColorPicker",
    "ComboBox",
    "DropDownButton",
    "Ellipse",
    "Expander",
    "FlipView",
    "FontIcon",
    "GridView",
    "HyperlinkButton",
    "Image",
    "InfoBadge",
    "InfoBar",
    "ItemsRepeater",
    "ListView",
    "ListViewItem",
    "MenuFlyout",
    "MenuFlyoutItem",
    "MenuFlyoutSeparator",
    "NavigationView",
    "NavigationViewItem",
    "NavigationViewItemHeader",
    "NavigationViewItemSeparator",
    "ProgressBar",
    "ProgressRing",
    "RadioButton",
    "RadioButtons",
    "RatingControl",
    "Rectangle",
    "RepeatButton",
    "Slider",
    "SplitButton",
    "TextBlock",
    "TextBox",
    "TitleBar",
    "ToggleButton",
    "ToggleSplitButton",
    "ToggleSwitch",
]
