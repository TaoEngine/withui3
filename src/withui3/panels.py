"""布局容器。"""

from __future__ import annotations

from winrt.microsoft.ui.xaml.controls import (
    Border as _Border,
    Grid as _Grid,
    ScrollViewer as _ScrollViewer,
    StackPanel as _StackPanel,
)

from ._core import Element

# WinUI 3 原生 StackPanel 本身也支持边框/圆角属性；withui3 仍保留统一的装饰型
# 包装规则：只要传入这些边框参数，就把原生根换成 Border(child=内层 StackPanel)。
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

    @property
    def children(self):
        """带边框的 StackPanel 实际把子元素放在内层 Panel，这里统一暴露。"""

        return self._inner.children if self._decorated else self.native.children


class Grid(Element):
    """网格布局：支持 ``rows`` / ``columns`` 定义与子元素附加属性。

    ``columns=("*", "Auto")`` 与 ``rows=(200, "*")`` 是简写：
    数字表示像素，``"*"`` / ``"2*"`` 表示比例，``"Auto"`` 表示自适应。
    子元素直接写 ``grid_row=0, grid_column=1`` 即可。
    """

    _native_type = _Grid
    _children_attr = "children"

    def __init__(self, *args, **kwargs) -> None:
        columns = kwargs.pop("columns", None)
        rows = kwargs.pop("rows", None)
        super().__init__(*args, **kwargs)
        if columns is not None:
            self._set_track_definitions(self.native.column_definitions, columns, False)
        if rows is not None:
            self._set_track_definitions(self.native.row_definitions, rows, True)

    def _set_track_definitions(self, collection, specs, is_row: bool) -> None:
        from winrt.microsoft.ui.xaml import GridLength
        from winrt.microsoft.ui.xaml.controls import ColumnDefinition, RowDefinition

        if isinstance(specs, (str, int, float, GridLength)):
            specs = (specs,)
        for spec in specs:
            if is_row:
                definition = RowDefinition()
                definition.height = _grid_length(spec)
            else:
                definition = ColumnDefinition()
                definition.width = _grid_length(spec)
            collection.append(definition)


class Border(Element):
    """单子元素的边框容器。"""

    _native_type = _Border
    _content_attr = "child"


class ScrollViewer(Element):
    """可滚动的内容容器。"""

    _native_type = _ScrollViewer
    _content_attr = "content"


def _grid_length(spec):
    """把 200 / "*" / "2*" / "Auto" 转成原生 GridLength。"""

    from winrt.microsoft.ui.xaml import GridLength, GridUnitType

    if isinstance(spec, GridLength):
        return spec
    if isinstance(spec, (int, float)) and not isinstance(spec, bool):
        return GridLength(float(spec), GridUnitType.PIXEL)
    if spec is None:
        return GridLength(1.0, GridUnitType.STAR)
    if isinstance(spec, str):
        text = spec.strip().lower()
        if text == "auto":
            return GridLength(1.0, GridUnitType.AUTO)
        if text.endswith("*"):
            factor = text[:-1].strip()
            return GridLength(float(factor) if factor else 1.0, GridUnitType.STAR)
        return GridLength(float(text), GridUnitType.PIXEL)
    raise TypeError(f"无法识别的 Grid 尺寸：{spec!r}")


__all__ = ["Border", "Grid", "ScrollViewer", "StackPanel"]
