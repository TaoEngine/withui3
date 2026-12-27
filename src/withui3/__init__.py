"""WithUI3：用声明式 Python 代码写 WinUI 3 界面。

    from withui3 import App, Button, StackPanel, TextBlock
    from withui3.enums import Backdrop, Orientation

    def page() -> None:
        with StackPanel(orientation=Orientation.Vertical, spacing=8):
            TextBlock("你好")
            Button("点我")

    app = App(page)
    app.window_backdrop = Backdrop.Mica
    app.run()

控件在 ``with`` 块里自动挂到父元素；属性名沿用 pywinrt 的 snake_case 投影。
"""

from __future__ import annotations

from ._app import App
from .controls import (
    AutoSuggestBox,
    Button,
    CheckBox,
    ColorPicker,
    ComboBox,
    DropDownButton,
    Ellipse,
    Expander,
    FlipView,
    FontIcon,
    GridView,
    HyperlinkButton,
    Image,
    InfoBadge,
    InfoBar,
    ItemsRepeater,
    ListView,
    ListViewItem,
    MenuFlyout,
    MenuFlyoutItem,
    MenuFlyoutSeparator,
    NavigationView,
    NavigationViewItem,
    NavigationViewItemHeader,
    NavigationViewItemSeparator,
    ProgressBar,
    ProgressRing,
    RadioButton,
    RadioButtons,
    RatingControl,
    Rectangle,
    RepeatButton,
    Slider,
    SplitButton,
    TextBlock,
    TextBox,
    TitleBar,
    ToggleButton,
    ToggleSplitButton,
    ToggleSwitch,
)
from .enums import (
    Backdrop,
    ColorSpectrumShape,
    FlowLayoutLineAlignment,
    HorizontalAlignment,
    InfoBarSeverity,
    NavigationViewBackButtonVisible,
    NavigationViewPaneDisplayMode,
    Orientation,
    Placement,
    SelectionMode,
    SliderSnapsTo,
    TickPlacement,
    VerticalAlignment,
)
from .layouts import (
    FlowLayout,
    StackLayout,
    UniformGridLayout,
    VariedImageSizeLayout,
)
from .panels import Border, Grid, ScrollViewer, StackPanel
from .styles import ButtonStyle

__version__ = "0.1.0"

__all__ = [
    "App",
    "AutoSuggestBox",
    "Backdrop",
    "Border",
    "Button",
    "ButtonStyle",
    "CheckBox",
    "ColorPicker",
    "ColorSpectrumShape",
    "ComboBox",
    "DropDownButton",
    "Ellipse",
    "Expander",
    "FlipView",
    "FlowLayout",
    "FlowLayoutLineAlignment",
    "FontIcon",
    "Grid",
    "GridView",
    "HorizontalAlignment",
    "HyperlinkButton",
    "Image",
    "InfoBadge",
    "InfoBar",
    "InfoBarSeverity",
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
    "NavigationViewBackButtonVisible",
    "NavigationViewPaneDisplayMode",
    "Orientation",
    "Placement",
    "ProgressBar",
    "ProgressRing",
    "RadioButton",
    "RadioButtons",
    "RatingControl",
    "Rectangle",
    "RepeatButton",
    "ScrollViewer",
    "SelectionMode",
    "Slider",
    "SliderSnapsTo",
    "SplitButton",
    "StackLayout",
    "StackPanel",
    "TextBlock",
    "TextBox",
    "TitleBar",
    "TickPlacement",
    "ToggleButton",
    "ToggleSplitButton",
    "ToggleSwitch",
    "UniformGridLayout",
    "VariedImageSizeLayout",
    "VerticalAlignment",
]
