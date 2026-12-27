"""页面注册表。

控件页按需导入；增加一个官方条目时，只需在这里登记模块路径与构建函数名。
"""

from __future__ import annotations

from importlib import import_module
from typing import Callable

from .home import build_home

PAGE_SPECS: dict[str, tuple[str, str]] = {
    "Button": (".basic_input.button", "build_button_page"),
    "DropDownButton": (".basic_input.drop_down_button", "build_drop_down_button_page"),
    "HyperlinkButton": (".basic_input.hyperlink_button", "build_hyperlink_button_page"),
    "RepeatButton": (".basic_input.repeat_button", "build_repeat_button_page"),
    "ToggleButton": (".basic_input.toggle_button", "build_toggle_button_page"),
    "SplitButton": (".basic_input.split_button", "build_split_button_page"),
    "ToggleSplitButton": (".basic_input.toggle_split_button", "build_toggle_split_button_page"),
    "CheckBox": (".basic_input.checkbox", "build_checkbox_page"),
    "ColorPicker": (".basic_input.color_picker", "build_color_picker_page"),
    "ComboBox": (".basic_input.combo_box", "build_combo_box_page"),
    "RadioButton": (".basic_input.radio_button", "build_radio_button_page"),
    "RatingControl": (".basic_input.rating_control", "build_rating_control_page"),
    "Slider": (".basic_input.slider", "build_slider_page"),
    "ToggleSwitch": (".basic_input.toggle_switch", "build_toggle_switch_page"),
    "FlipView": (".collections.flip_view", "build_flip_view_page"),
    "GridView": (".collections.grid_view", "build_grid_view_page"),
    "ItemsRepeater": (".collections.items_repeater", "build_items_repeater_page"),
    "Border": (".layout.border", "build_border_page"),
    "Grid": (".layout.grid", "build_grid_page"),
    "StackPanel": (".layout.stack_panel", "build_stack_panel_page"),
    "Image": (".media.image", "build_image_page"),
    "MenuFlyout": (".menus.menu_flyout", "build_menu_flyout_page"),
    "ScrollViewer": (".scrolling.scroll_viewer", "build_scroll_viewer_page"),
    "TextBlock": (".text.text_block", "build_text_block_page"),
    "TextBox": (".text.text_box", "build_text_box_page"),
}


def get_page_builder(key: str) -> Callable[[Callable[[str], None]], None] | None:
    spec = PAGE_SPECS.get(key)
    if spec is None:
        return None
    try:
        module = import_module(spec[0], __package__)
    except ModuleNotFoundError as exc:
        # 页面文件尚未创建时返回 None，由外壳展示占位页；其它导入错误照常抛出。
        missing = exc.name or ""
        resolved = f"{__package__}{spec[0]}"
        if missing and (resolved == missing or resolved.startswith(missing + ".")):
            return None
        raise
    return getattr(module, spec[1])


__all__ = ["PAGE_SPECS", "build_home", "get_page_builder"]
