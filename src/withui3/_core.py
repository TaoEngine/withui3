"""声明式元素树的核心：上下文栈、属性映射、事件绑定。

这里只处理“Python 侧怎么写”，所有原生类型仍由 pywinrt 提供。
元素在构造时完成三件事：

1. 创建原生控件；
2. 设置位置参数与关键字参数（snake_case 直接对应原生属性名）；
3. 如果当前有 ``with`` 上下文，就自动挂到父元素上。
"""

from __future__ import annotations

import traceback
from contextlib import contextmanager
from enum import Enum
from typing import Any

from winrt.system import box_string, unbox_string

# Grid 的附加属性：声明时直接写成 grid_row=1、grid_column=0。
_GRID_ATTACHED = {
    "grid_row": "set_row",
    "grid_column": "set_column",
    "grid_row_span": "set_row_span",
    "grid_column_span": "set_column_span",
}

# 当前正在构建的父元素栈（with 块）。
_stack: list[Element] = []
# 页面构建期间没有父元素的顶层元素。
_roots: list[Element] = []
# 本页面创建过的全部元素，用来保引用，避免 Python 包装被 GC。
_live: list[Element] = []
# 模板函数调用期间的临时顶层元素收集器（ItemsRepeater 用）。
_capture_stack: list[list[Element]] = []


class Element:
    """所有声明式控件的基类。"""

    _native_type: type | None = None
    #: 位置参数对应的属性，例如 TextBlock 的 ``text``、Button 的 ``content``。
    _primary_attr: str | None = None
    #: 单值内容属性，例如 ContentControl 的 ``content``。
    _content_attr: str | None = None
    #: 子元素集合属性，例如 Panel 的 ``children``、ComboBox 的 ``items``。
    _children_attr: str | None = None
    #: 图标属性，目前只有 MenuFlyoutItem 用。
    _icon_attr: str | None = None
    #: 是否支持 ``flyout``。
    _supports_flyout = False
    #: 是否为浮出控件（MenuFlyout）。
    _is_flyout = False
    #: 是否为图标元素（FontIcon）。
    _is_icon = False
    #: 需要装箱成 ``object`` 的字符串属性。
    _object_props: frozenset[str] = frozenset()

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        if self._native_type is None:
            raise TypeError(f"{type(self).__name__} 没有绑定原生类型")
        if len(args) > 1:
            raise TypeError(f"{type(self).__name__} 最多接受一个位置参数")

        native = self._create_native()
        object.__setattr__(self, "native", native)
        object.__setattr__(self, "_content_value", None)
        object.__setattr__(self, "_handlers", [])
        object.__setattr__(self, "_events", set())

        if args:
            self._apply_primary(args[0])

        # 先绑事件，再设属性：is_checked=True 这类初始值也可能触发 Checked。
        # 只有原生真的存在 add_<名字> 时才当成事件，避免 on_content 被误判。
        events: list[tuple[str, Any]] = []
        props: list[tuple[str, Any]] = []
        for name, value in kwargs.items():
            event = name[3:]
            if name.startswith("on_") and hasattr(native, "add_" + event):
                events.append((event, value))
            else:
                props.append((name, value))
        for event, value in events:
            self._bind(event, value)
        for name, value in props:
            self._set_prop(name, value)

        parent = _stack[-1] if _stack else None
        if parent is not None:
            parent._add_child(self)
        elif _capture_stack:
            _capture_stack[-1].append(self)
        else:
            _roots.append(self)
        _live.append(self)

    # ------------------------------------------------------------------ 构建

    def _create_native(self) -> Any:
        return self._native_type()

    def _apply_primary(self, value: Any) -> None:
        if self._primary_attr == "text":
            if not isinstance(value, str):
                raise TypeError(f"{type(self).__name__} 的位置参数必须是字符串")
            self.native.text = value
        elif self._primary_attr == "content":
            self._set_content(value)
        else:
            raise TypeError(f"{type(self).__name__} 不接受位置参数")

    def _set_prop(self, name: str, value: Any) -> None:
        if name in _GRID_ATTACHED:
            self._set_grid_attached(name, value)
            return
        if name == "content" or (
            self._content_attr is not None and name == self._content_attr
        ):
            self._set_content(value)
            return
        if name == "items":
            self._set_items(value)
            return
        if name == "style":
            value = _resolve_style(value)
        elif name == "navigate_uri" and isinstance(value, str):
            value = _make_uri(value)
        elif isinstance(value, Element):
            # 非 content 的对象属性也可以直接传包装元素，例如 icon、header。
            value = value.native
        else:
            if (
                name == "background"
                and isinstance(value, str)
                and not value.strip().startswith("@")
                and _is_light(value)
            ):
                # 浅色卡片上的默认文字在深色主题里是白色，会看不见；
                # 让这个元素改用浅色主题，子元素会继承。
                from winrt.microsoft.ui.xaml import ElementTheme

                self.native.requested_theme = ElementTheme.LIGHT
            value = _coerce_value(name, value)

        if isinstance(value, str) and name in self._object_props:
            value = box_string(value)
        try:
            setattr(self.native, name, value)
        except TypeError:
            # 兜底：object 属性传了 str，投影要求装箱。
            if isinstance(value, str):
                setattr(self.native, name, box_string(value))
            else:
                raise

    def _set_grid_attached(self, name: str, value: Any) -> None:
        from winrt.microsoft.ui.xaml.controls import Grid as NativeGrid

        setter = getattr(NativeGrid, _GRID_ATTACHED[name])
        setter(self.native, int(value))

    def _set_content(self, value: Any) -> None:
        if self._content_attr is None:
            raise TypeError(f"{type(self).__name__} 不接受内容")
        if isinstance(value, Element):
            setattr(self.native, self._content_attr, value.native)
        elif isinstance(value, str):
            setattr(self.native, self._content_attr, box_string(value))
        else:
            setattr(self.native, self._content_attr, value)
        object.__setattr__(self, "_content_value", value)

    def _set_items(self, values: Any) -> None:
        collection = self.native.items
        try:
            collection.clear()
        except Exception:  # noqa: BLE001 - 集合可能只读，交给 append 报错
            pass
        for item in values:
            collection.append(_as_object(item))

    def _add_child(self, child: Element) -> None:
        if child._is_flyout:
            if not self._supports_flyout:
                raise TypeError(f"{type(self).__name__} 不接受 flyout")
            self.native.flyout = child.native
            return
        if child._is_icon:
            if self._icon_attr is not None:
                setattr(self.native, self._icon_attr, child.native)
                return
            # 已经有文字内容时，把图标和文字并排组合，例如
            # ``with DropDownButton("带图案的下拉按钮"): FontIcon(...)``。
            if self._content_attr is not None and isinstance(
                self.__dict__.get("_content_value"), str
            ):
                self._compose_icon_text(child)
                return
        if self._children_attr is not None:
            getattr(self.native, self._children_attr).append(child.native)
            return
        if self._content_attr is not None:
            self._set_content(child)
            return
        raise TypeError(f"{type(self).__name__} 不能包含子元素 {type(child).__name__}")

    def _compose_icon_text(self, icon: Element) -> None:
        from winrt.microsoft.ui.xaml.controls import Orientation, StackPanel, TextBlock

        panel = StackPanel()
        panel.orientation = Orientation.HORIZONTAL
        panel.spacing = 8
        panel.children.append(icon.native)

        label = TextBlock()
        label.text = self._content_value
        panel.children.append(label)
        setattr(self.native, self._content_attr, panel)

    # ------------------------------------------------------------------ 事件

    def _bind(self, event: str, handler: Any) -> None:
        add = getattr(self.native, "add_" + event, None)
        if add is None:
            raise AttributeError(f"{type(self).__name__} 不支持事件 {event!r}")
        if not callable(handler):
            raise TypeError(f"on_{event} 必须是可调用对象")

        def wrapper(_sender: Any, args: Any, _handler=handler, _self=self) -> None:
            # 回调异常绝不能穿回原生层。
            try:
                _handler(_self, args)
            except BaseException:  # noqa: BLE001
                traceback.print_exc()

        add(wrapper)
        self._handlers.append(wrapper)
        self._events.add(event)

    # ------------------------------------------------------------------ 读取

    def __getattr__(self, name: str) -> Any:
        native = self.__dict__.get("native")
        if native is None:
            raise AttributeError(name)
        return getattr(native, name)

    def __setattr__(self, name: str, value: Any) -> None:
        # 属性写回原生对象：``color_preview.fill = ...`` 这类写法要真的生效。
        if name.startswith("_") or name == "native" or "native" not in self.__dict__:
            object.__setattr__(self, name, value)
            return
        if hasattr(type(self), name):
            object.__setattr__(self, name, value)
            return
        try:
            self._set_prop(name, value)
        except AttributeError:
            # 原生控件没有这个属性：当作普通 Python 属性保存。
            object.__setattr__(self, name, value)

    @property
    def content(self) -> Any:
        if self._content_attr is None:
            raise AttributeError(f"{type(self).__name__} 没有 content")
        return self.__dict__.get("_content_value")

    @content.setter
    def content(self, value: Any) -> None:
        self._set_content(value)

    @property
    def text(self) -> str:
        return self.native.text

    @text.setter
    def text(self, value: str) -> None:
        self.native.text = value

    @property
    def selected_item(self) -> Any:
        raw = self.native.selected_item
        # 字符串选项是常见路径，先拆箱，避免在历史元素里逐个探测接口。
        if isinstance(raw, str):
            return raw
        try:
            return unbox_string(raw)
        except TypeError:
            pass
        wrapper = _find_wrapper(raw)
        if wrapper is not None:
            return wrapper
        return raw

    @property
    def tag(self) -> Any:
        """NavigationViewItem 等控件的标签；字符串会自动拆箱。"""

        raw = self.native.tag
        try:
            return unbox_string(raw)
        except TypeError:
            return raw

    @tag.setter
    def tag(self, value: Any) -> None:
        self._set_prop("tag", value)

    # ------------------------------------------------------------------ 上下文

    def __enter__(self) -> Element:
        _stack.append(self)
        return self

    def __exit__(self, *exc_info: Any) -> bool:
        if _stack and _stack[-1] is self:
            _stack.pop()
        elif self in _stack:
            _stack.remove(self)
        return False


# ---------------------------------------------------------------------- 工具


def _as_object(value: Any) -> Any:
    if isinstance(value, Element):
        return value.native
    if isinstance(value, str):
        return box_string(value)
    return value


def _find_wrapper(native: Any) -> Element | None:
    """把原生选中项还原成创建它的包装元素；不是包装元素时返回 None。"""

    if native is None:
        return None
    native_type = type(native)
    # 快速路径：选中项大多是控件，先只看相同运行类型的候选。
    for element in reversed(_live):
        candidate = element.native
        if type(candidate) is not native_type:
            continue
        if candidate is native:
            return element
        try:
            if candidate == native:
                return element
        except Exception:  # noqa: BLE001 - 某些 WinRT 对象不支持相等比较
            pass
    # 兼容投影返回了不同接口类型的情况，再回退到完整匹配。
    for element in reversed(_live):
        candidate = element.native
        if candidate is native:
            return element
        try:
            if candidate == native:
                return element
        except Exception:  # noqa: BLE001 - 某些 WinRT 对象不支持相等比较
            pass
        try:
            if native.as_(type(candidate)) == candidate:
                return element
        except Exception:  # noqa: BLE001 - 不是同一种接口时继续
            pass
    return None


def _make_uri(value: str) -> Any:
    from winrt.windows.foundation import Uri

    return Uri(value)


def _resolve_style(value: Any) -> Any:
    from winrt.microsoft.ui.xaml import Application, Style

    if isinstance(value, Style):
        return value
    key = value.value if isinstance(value, Enum) else str(value)
    found = Application.current.resources.lookup(box_string(key))
    return found.as_(Style)


# ---------------------------------------------------------------------- 值转换


_BRUSH_PROPS = frozenset({"background", "foreground", "fill", "stroke", "border_brush"})
_THICKNESS_PROPS = frozenset({"margin", "padding", "border_thickness"})
_CORNER_PROPS = frozenset({"corner_radius"})

_NAMED_COLORS = {
    "black": (255, 0, 0, 0),
    "white": (255, 255, 255, 255),
    "red": (255, 255, 0, 0),
    "green": (255, 0, 128, 0),
    "blue": (255, 0, 0, 255),
    "yellow": (255, 255, 255, 0),
    "orange": (255, 255, 165, 0),
    "purple": (255, 128, 0, 128),
    "gray": (255, 128, 128, 128),
    "grey": (255, 128, 128, 128),
    "lightgray": (255, 211, 211, 211),
    "lightgrey": (255, 211, 211, 211),
    "darkgray": (255, 169, 169, 169),
    "darkgrey": (255, 169, 169, 169),
    "silver": (255, 192, 192, 192),
    "transparent": (0, 0, 0, 0),
}
_BRUSH_CACHE: dict[str, Any] = {}


def _parse_color(text: str) -> tuple[int, int, int, int]:
    """返回 (a, r, g, b)。"""
    key = text.strip().lower()
    if key in _NAMED_COLORS:
        return _NAMED_COLORS[key]
    if not key.startswith("#"):
        raise ValueError(f"无法识别的颜色：{text!r}")

    digits = key[1:]
    if len(digits) == 3:
        digits = "".join(ch * 2 for ch in digits)
    if len(digits) == 6:
        alpha = 255
        red, green, blue = (int(digits[i : i + 2], 16) for i in (0, 2, 4))
    elif len(digits) == 8:
        alpha, red, green, blue = (int(digits[i : i + 2], 16) for i in (0, 2, 4, 6))
    else:
        raise ValueError(f"无法识别的颜色：{text!r}")
    return alpha, red, green, blue


def _brush(value: str) -> Any:
    raw = value.strip()
    if raw.startswith("@"):
        # 主题资源画刷：@TextFillColorPrimaryBrush 等，由当前主题自动解析。
        from winrt.microsoft.ui.xaml import Application
        from winrt.microsoft.ui.xaml.media import Brush

        found = Application.current.resources.lookup(box_string(raw[1:]))
        return found.as_(Brush)

    key = raw.lower()
    cached = _BRUSH_CACHE.get(key)
    if cached is not None:
        return cached

    from winrt.microsoft.ui.xaml.media import SolidColorBrush
    from winrt.windows.ui import Color

    alpha, red, green, blue = _parse_color(key)
    brush = SolidColorBrush()
    brush.color = Color(alpha, red, green, blue)
    _BRUSH_CACHE[key] = brush
    return brush


def _is_light(value: str) -> bool:
    alpha, red, green, blue = _parse_color(value)
    if alpha == 0:
        return False
    luma = (0.299 * red + 0.587 * green + 0.114 * blue) / 255.0
    return luma > 0.72


def _coerce_value(name: str, value: Any) -> Any:
    """把声明式写法里常用的简写转换成原生类型。"""
    if name in _BRUSH_PROPS and isinstance(value, str):
        return _brush(value)
    if (
        name in _THICKNESS_PROPS
        and isinstance(value, (int, float))
        and not isinstance(value, bool)
    ):
        return (float(value),) * 4
    if name in _THICKNESS_PROPS and isinstance(value, (tuple, list)):
        parts = tuple(float(part) for part in value)
        if len(parts) == 1:
            return parts * 4
        if len(parts) == 2:
            # 与 XAML 的 "水平,垂直" 写法一致。
            return (parts[0], parts[1], parts[0], parts[1])
        if len(parts) == 4:
            return parts
        raise ValueError(f"{name} 需要 1、2 或 4 个数值，收到 {value!r}")
    if (
        name in _CORNER_PROPS
        and isinstance(value, (int, float))
        and not isinstance(value, bool)
    ):
        return (float(value),) * 4
    if name == "text_wrapping" and isinstance(value, bool):
        from winrt.microsoft.ui.xaml import TextWrapping

        return TextWrapping.WRAP if value else TextWrapping.NO_WRAP
    return value


# ---------------------------------------------------------------------- 模板捕获


@contextmanager
def capture_elements():
    """在模板函数执行期间收集顶层元素，同时隔离当前 with 栈。

    ItemsRepeater 用：模板函数里的 ``with Border(...)`` 不应该挂到页面根上，
    而应该成为当前数据项的可视元素。
    """
    bucket: list[Element] = []
    _capture_stack.append(bucket)
    saved = _stack[:]
    _stack.clear()
    try:
        yield bucket
    finally:
        _stack[:] = saved
        if _capture_stack and _capture_stack[-1] is bucket:
            _capture_stack.pop()
        else:
            _capture_stack.remove(bucket)


def begin_page() -> None:
    _stack.clear()
    _roots.clear()
    _live.clear()
    _capture_stack.clear()


def end_page() -> list[Element]:
    _stack.clear()
    roots = list(_roots)
    _roots.clear()
    return roots


def live_elements() -> list[Element]:
    return list(_live)


__all__ = ["Element", "begin_page", "capture_elements", "end_page", "live_elements"]
