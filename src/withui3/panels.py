"""布局容器。"""

from __future__ import annotations

from winrt.microsoft.ui.xaml.controls import (
    Border as _Border,
    Grid as _Grid,
    ScrollViewer as _ScrollViewer,
    StackPanel as _StackPanel,
)

from ._core import Element

# StackPanel 原生没有边框属性；带这些参数时自动套一层 Border。
_BORDER_PROPS = frozenset({"border_brush", "border_thickness", "corner_radius"})


class StackPanel(Element):
    """按方向依次排列子元素；支持直接写 Border 的边框参数。"""

    _native_type = _StackPanel
    _children_attr = "children"

    def __init__(self, *args, **kwargs):
        decorated = any(key in kwargs for key in _BORDER_PROPS)
        object.__setattr__(self, "_decorated", decorated)
        if decorated:
            object.__setattr__(self, "_inner", _StackPanel())
        super().__init__(*args, **kwargs)

    def _create_native(self):
        if self._decorated:
            border = _Border()
            border.child = self._inner
            return border
        return _StackPanel()

    def _add_child(self, child: Element) -> None:
        if self._decorated:
            self._inner.children.append(child.native)
            return
        super()._add_child(child)

    def _set_prop(self, name, value) -> None:
        if self._decorated and name in ("orientation", "spacing"):
            setattr(self._inner, name, value)
            return
        super()._set_prop(name, value)


class Grid(Element):
    """子元素叠放的 Grid。"""

    _native_type = _Grid
    _children_attr = "children"


class Border(Element):
    """单子元素的边框容器。"""

    _native_type = _Border
    _content_attr = "child"


class ScrollViewer(Element):
    """可滚动的内容容器。"""

    _native_type = _ScrollViewer
    _content_attr = "content"


__all__ = ["Border", "Grid", "ScrollViewer", "StackPanel"]
