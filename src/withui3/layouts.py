"""ItemsRepeater 的布局声明。

WinUI 原生只有 ``StackLayout`` 和 ``UniformGridLayout``；这里的
``FlowLayout`` / ``VariedImageSizeLayout`` 是 Python 侧的近似实现
（非虚拟化），用原生面板完成排列。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from winrt.microsoft.ui.xaml import GridLength, GridUnitType
from winrt.microsoft.ui.xaml.controls import (
    ColumnDefinition,
    Grid,
    Orientation as NativeOrientation,
    StackPanel,
    VariableSizedWrapGrid,
)

from .enums import Orientation as OrientationFacade


@dataclass
class StackLayout:
    orientation: Any = OrientationFacade.Vertical
    spacing: float = 0.0


@dataclass
class UniformGridLayout:
    min_item_width: float = 120.0
    min_item_height: float = 120.0
    min_row_spacing: float = 0.0
    min_column_spacing: float = 0.0


@dataclass
class FlowLayout:
    orientation: Any = OrientationFacade.Horizontal
    line_alignment: Any = None
    min_item_spacing: float = 0.0
    line_spacing: float = 0.0


@dataclass
class VariedImageSizeLayout:
    width: float = 200.0
    columns: int = 2
    spacing: float = 10.0


class LayoutHost:
    """把布局声明翻译成原生面板，并负责追加子元素。"""

    def __init__(self, layout: Any) -> None:
        self.layout = layout
        self.panel = self._make_panel()

    def _make_panel(self) -> Any:
        raise NotImplementedError

    def add(self, element: Any) -> None:
        self.panel.children.append(element)


class _StackHost(LayoutHost):
    def _make_panel(self) -> Any:
        panel = StackPanel()
        panel.orientation = self.layout.orientation
        panel.spacing = float(self.layout.spacing)
        return panel

    def add(self, element: Any) -> None:
        self.panel.children.append(element)


class _UniformHost(LayoutHost):
    def _make_panel(self) -> Any:
        panel = VariableSizedWrapGrid()
        panel.orientation = NativeOrientation.HORIZONTAL
        panel.item_width = float(self.layout.min_item_width)
        panel.item_height = float(self.layout.min_item_height)
        return panel

    def add(self, element: Any) -> None:
        margin = element.margin
        left = float(self.layout.min_column_spacing) / 2
        top = float(self.layout.min_row_spacing) / 2
        element.margin = (
            margin.left + left,
            margin.top + top,
            margin.right + left,
            margin.bottom + top,
        )
        self.panel.children.append(element)


class _FlowHost(LayoutHost):
    def _make_panel(self) -> Any:
        panel = VariableSizedWrapGrid()
        panel.orientation = NativeOrientation.HORIZONTAL
        # ItemWidth/ItemHeight 留默认 NaN，由第一个子元素的尺寸决定。
        return panel

    def add(self, element: Any) -> None:
        margin = element.margin
        half = float(self.layout.min_item_spacing) / 2
        element.margin = (
            margin.left + half,
            margin.top + half,
            margin.right + half,
            margin.bottom + half,
        )
        self.panel.children.append(element)


class _ColumnsHost(LayoutHost):
    def _make_panel(self) -> Any:
        grid = Grid()
        grid.column_spacing = float(self.layout.spacing)
        self.columns: list[Any] = []
        for index in range(max(1, int(self.layout.columns))):
            definition = ColumnDefinition()
            definition.width = GridLength(float(self.layout.width), GridUnitType.PIXEL)
            grid.column_definitions.append(definition)

            column = StackPanel()
            column.spacing = float(self.layout.spacing)
            Grid.set_column(column, index)
            grid.children.append(column)
            self.columns.append(column)
        return grid

    def add(self, element: Any) -> None:
        index = sum(len(column.children) for column in self.columns) % len(self.columns)
        self.columns[index].children.append(element)


def make_host(layout: Any) -> LayoutHost:
    if isinstance(layout, StackLayout):
        return _StackHost(layout)
    if isinstance(layout, UniformGridLayout):
        return _UniformHost(layout)
    if isinstance(layout, FlowLayout):
        return _FlowHost(layout)
    if isinstance(layout, VariedImageSizeLayout):
        return _ColumnsHost(layout)
    # 没有布局时按纵向排列，避免直接报错。
    return _StackHost(StackLayout())


__all__ = [
    "FlowLayout",
    "StackLayout",
    "UniformGridLayout",
    "VariedImageSizeLayout",
    "make_host",
]
