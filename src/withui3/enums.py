"""枚举。

pywinrt 的枚举成员是全大写（``Orientation.VERTICAL``），而示例代码按 WinUI
Gallery 的写法使用 PascalCase。这里用一层轻量门面包成
``Orientation.Vertical``，值仍是原生枚举成员，传给属性时不需要再转换。
"""

from __future__ import annotations

from enum import Enum

from winrt.microsoft.ui.xaml import (
    HorizontalAlignment as _HorizontalAlignment,
    VerticalAlignment as _VerticalAlignment,
)
from winrt.microsoft.ui.xaml.controls import (
    ColorSpectrumShape as _ColorSpectrumShape,
    InfoBarSeverity as _InfoBarSeverity,
    ListViewSelectionMode as _ListViewSelectionMode,
    NavigationViewBackButtonVisible as _NavigationViewBackButtonVisible,
    NavigationViewPaneDisplayMode as _NavigationViewPaneDisplayMode,
    Orientation as _Orientation,
)
from winrt.microsoft.ui.xaml.controls.primitives import (
    FlyoutPlacementMode as _FlyoutPlacementMode,
    SliderSnapsTo as _SliderSnapsTo,
    TickPlacement as _TickPlacement,
)


class HorizontalAlignment:
    Left = _HorizontalAlignment.LEFT
    Center = _HorizontalAlignment.CENTER
    Right = _HorizontalAlignment.RIGHT
    Stretch = _HorizontalAlignment.STRETCH


class VerticalAlignment:
    Top = _VerticalAlignment.TOP
    Center = _VerticalAlignment.CENTER
    Bottom = _VerticalAlignment.BOTTOM
    Stretch = _VerticalAlignment.STRETCH


class Orientation:
    Vertical = _Orientation.VERTICAL
    Horizontal = _Orientation.HORIZONTAL


class Placement:
    """浮出控件的展开方向（原生类型 FlyoutPlacementMode）。"""

    Top = _FlyoutPlacementMode.TOP
    Bottom = _FlyoutPlacementMode.BOTTOM
    Left = _FlyoutPlacementMode.LEFT
    Right = _FlyoutPlacementMode.RIGHT
    Full = _FlyoutPlacementMode.FULL
    TopEdgeAlignedLeft = _FlyoutPlacementMode.TOP_EDGE_ALIGNED_LEFT
    TopEdgeAlignedRight = _FlyoutPlacementMode.TOP_EDGE_ALIGNED_RIGHT
    BottomEdgeAlignedLeft = _FlyoutPlacementMode.BOTTOM_EDGE_ALIGNED_LEFT
    BottomEdgeAlignedRight = _FlyoutPlacementMode.BOTTOM_EDGE_ALIGNED_RIGHT
    LeftEdgeAlignedTop = _FlyoutPlacementMode.LEFT_EDGE_ALIGNED_TOP
    LeftEdgeAlignedBottom = _FlyoutPlacementMode.LEFT_EDGE_ALIGNED_BOTTOM
    RightEdgeAlignedTop = _FlyoutPlacementMode.RIGHT_EDGE_ALIGNED_TOP
    RightEdgeAlignedBottom = _FlyoutPlacementMode.RIGHT_EDGE_ALIGNED_BOTTOM
    Auto = _FlyoutPlacementMode.AUTO


class ColorSpectrumShape:
    Box = _ColorSpectrumShape.BOX
    Ring = _ColorSpectrumShape.RING


class SliderSnapsTo:
    StepValues = _SliderSnapsTo.STEP_VALUES
    Ticks = _SliderSnapsTo.TICKS


class SelectionMode:
    """列表/网格的选择模式（原生类型 ListViewSelectionMode）。"""

    None_ = _ListViewSelectionMode.NONE
    Single = _ListViewSelectionMode.SINGLE
    Multiple = _ListViewSelectionMode.MULTIPLE
    Extended = _ListViewSelectionMode.EXTENDED


class NavigationViewPaneDisplayMode:
    """NavigationView 的导航栏展示方式。"""

    Auto = _NavigationViewPaneDisplayMode.AUTO
    Left = _NavigationViewPaneDisplayMode.LEFT
    Top = _NavigationViewPaneDisplayMode.TOP
    LeftCompact = _NavigationViewPaneDisplayMode.LEFT_COMPACT
    LeftMinimal = _NavigationViewPaneDisplayMode.LEFT_MINIMAL


class NavigationViewBackButtonVisible:
    """NavigationView 返回按钮的显示策略。"""

    Auto = _NavigationViewBackButtonVisible.AUTO
    Visible = _NavigationViewBackButtonVisible.VISIBLE
    Collapsed = _NavigationViewBackButtonVisible.COLLAPSED


class InfoBarSeverity:
    """InfoBar 的提示级别。"""

    Informational = _InfoBarSeverity.INFORMATIONAL
    Success = _InfoBarSeverity.SUCCESS
    Warning = _InfoBarSeverity.WARNING
    Error = _InfoBarSeverity.ERROR


class FlowLayoutLineAlignment:
    """FlowLayout 的行对齐方式。"""

    Start = 0
    Center = 1
    End = 2
    SpaceBetween = 3
    SpaceAround = 4
    SpaceEvenly = 5


class TickPlacement:
    None_ = _TickPlacement.NONE
    TopLeft = _TickPlacement.TOP_LEFT
    BottomRight = _TickPlacement.BOTTOM_RIGHT
    Outside = _TickPlacement.OUTSIDE
    Inline = _TickPlacement.INLINE


class Backdrop(str, Enum):
    """窗口背景材质。"""

    Mica = "mica"
    Acrylic = "acrylic"
    Default = "none"


__all__ = [
    "Backdrop",
    "ColorSpectrumShape",
    "FlowLayoutLineAlignment",
    "HorizontalAlignment",
    "InfoBarSeverity",
    "NavigationViewPaneDisplayMode",
    "NavigationViewBackButtonVisible",
    "Orientation",
    "Placement",
    "SelectionMode",
    "SliderSnapsTo",
    "TickPlacement",
    "VerticalAlignment",
]
