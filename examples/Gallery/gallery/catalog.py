"""Gallery 的官方导航数据与当前已移植的页面清单。"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .theme import ASSETS_DIR, CONTROL_IMAGES_DIR

DATA_FILE = ASSETS_DIR / "data" / "ControlInfoData.json"


@dataclass(frozen=True)
class DocLink:
    title: str
    uri: str


@dataclass(frozen=True)
class PageInfo:
    unique_id: str
    title: str
    subtitle: str
    description: str
    tags: tuple[str, ...]
    docs: tuple[DocLink, ...]
    image_file: Path
    group_id: str
    group_title: str


@dataclass(frozen=True)
class CategoryInfo:
    unique_id: str
    title: str
    icon: str
    description: str
    pages: tuple[PageInfo, ...]


# 只展示已经能由 withui3 现有控件直接实现的页面；顺序与官方侧栏一致。
SIDEBAR_CATEGORY_IDS = (
    "BasicInput",
    "Collections",
    "Layout",
    "Media",
    "MenusAndToolbars",
    "Scrolling",
    "Text",
)

IMPLEMENTED_IDS = (
    "Button",
    "DropDownButton",
    "HyperlinkButton",
    "RepeatButton",
    "ToggleButton",
    "SplitButton",
    "ToggleSplitButton",
    "CheckBox",
    "ColorPicker",
    "ComboBox",
    "RadioButton",
    "RatingControl",
    "Slider",
    "ToggleSwitch",
    "FlipView",
    "GridView",
    "ItemsRepeater",
    "Border",
    "Grid",
    "StackPanel",
    "Image",
    "MenuFlyout",
    "ScrollViewer",
    "TextBlock",
    "TextBox",
)

CATEGORY_ICONS = {
    "BasicInput": "☑",
    "Collections": "▦",
    "Layout": "▤",
    "Media": "▣",
    "MenusAndToolbars": "☰",
    "Scrolling": "↕",
    "Text": "T",
}

CATEGORY_GLYPHS = {
    "BasicInput": "\ue8f1",
    "Collections": "\ue8a9",
    "Layout": "\ue8b3",
    "Media": "\ue790",
    "MenusAndToolbars": "\ue8a9",
    "Scrolling": "\ue70d",
    "Text": "\ue8d2",
}

CATEGORY_DESCRIPTIONS = {
    "BasicInput": "按钮、选择项与输入控件，用来响应你的操作。",
    "Collections": "使用灵活的原生布局展示一组内容。",
    "Layout": "用来排列、组合和承载其他元素的容器。",
    "Media": "在应用中显示图像等媒体内容。",
    "MenusAndToolbars": "为常用操作提供上下文命令与菜单。",
    "Scrolling": "浏览超出可视区域内容的滚动容器。",
    "Text": "显示、编辑和排版文本的控件。",
}

CATEGORY_TITLES_ZH = {
    "BasicInput": "基本输入",
    "Collections": "集合",
    "Layout": "布局",
    "Media": "媒体",
    "MenusAndToolbars": "菜单和工具栏",
    "Scrolling": "滚动",
    "Text": "文本",
}

# 官方 ControlInfoData.json 保留英文原文；这里提供 Gallery 展示用的中文文案。
# 键是官方 UniqueId，值是（中文标题、一句话简介、控件页说明）。
PAGE_TEXT_ZH = {
    "Button": (
        "按钮",
        "响应用户输入并在点击时触发事件的控件。",
        "按钮控件提供 Click 事件，用来响应触摸、鼠标、键盘、触控笔或其他输入设备的操作。"
        "按钮内容可以是文本、图标或图像，也可以通过样式改变外观。",
    ),
    "DropDownButton": (
        "下拉按钮",
        "点击后展开选项菜单的按钮。",
        "下拉按钮把一组命令收在按钮后面，点击后会展开附带菜单，适合放置不常用的次要操作。",
    ),
    "HyperlinkButton": (
        "超链接按钮",
        "外观像超链接的按钮，可导航到 URI 或处理 Click 事件。",
        "超链接按钮以链接样式呈现，可以设置 NavigateUri 打开网页，也可以直接处理 Click 事件执行自定义操作。",
    ),
    "RepeatButton": (
        "重复按钮",
        "按住期间会持续触发 Click 事件的按钮。",
        "重复按钮在按住时会按设定的延迟和间隔连续触发 Click 事件，适合做加减计数器这类需要连续操作的功能。",
    ),
    "ToggleButton": (
        "切换按钮",
        "可以在两种状态之间切换的按钮，行为类似复选框。",
        "切换按钮带有选中和未选中状态，点击后状态改变并触发 Checked 或 Unchecked 事件，也可以通过 IsThreeState 支持不确定状态。",
    ),
    "SplitButton": (
        "拆分按钮",
        "分为主体和下拉箭头两部分的按钮，点击箭头会展开菜单。",
        "拆分按钮的主体执行默认操作，右侧箭头只负责展开菜单；两部分可以分别使用不同的事件和菜单项。",
    ),
    "ToggleSplitButton": (
        "切换拆分按钮",
        "主体会在开、关之间切换的拆分按钮。",
        "切换拆分按钮结合了切换按钮与拆分按钮：点击主体切换状态，点击箭头展开菜单，菜单可提供相关的附加操作。",
    ),
    "CheckBox": (
        "复选框",
        "可供用户勾选或取消勾选的复选框。",
        "复选框让用户在选中与未选中之间切换；启用三态后还可以显示不确定状态，适合表示部分选中的父选项。",
    ),
    "ColorPicker": (
        "颜色选择器",
        "显示可选色谱的颜色选择控件。",
        "颜色选择器提供方形或环形色谱，并可选择显示颜色滑块、通道输入、十六进制输入与 Alpha 透明度控件。",
    ),
    "ComboBox": (
        "下拉框",
        "可从下拉列表中选择一项的控件。",
        "下拉框在紧凑的按钮中展示当前选项，点击后展开列表；也可以开启编辑功能，让用户输入列表中没有的值。",
    ),
    "RadioButton": (
        "单选按钮",
        "允许用户在一组互斥选项中选择一项的单选按钮。",
        "单选按钮通常放在 RadioButtons 容器中，同一组的选项互斥；也可以使用 GroupName 将普通面板里的单选按钮分组。",
    ),
    "RatingControl": (
        "评分控件",
        "通过星级进行评分的控件。",
        "评分控件让用户用星级表达评价，可以设置占位星、只读状态、初始评分，并监听评分值的变化。",
    ),
    "Slider": (
        "滑块",
        "沿轨道拖动滑块来选择数值的控件。",
        "滑块适合在连续或分段范围内选择数值，可以设置最小值、最大值、步进、刻度显示方式以及水平或垂直方向。",
    ),
    "ToggleSwitch": (
        "开关",
        "可以在开、关两种状态之间切换的开关。",
        "开关用一个滑动控件表示开与关两种状态，可以设置标题、开/关时显示的内容，并通过 Toggled 事件响应状态变化。",
    ),
    "FlipView": (
        "轮播视图",
        "一次显示一项内容，并可前后翻页的轮播控件。",
        "轮播视图一次展示一项内容，用户可以通过翻页按钮或触摸滑动在多张图片、页面之间切换，也可用代码修改当前索引。",
    ),
    "GridView": (
        "网格视图",
        "按行和列排列项目的网格视图。",
        "网格视图用可换行的网格展示项目，支持单项、多项选择以及代码控制选中项，适合图片和内容卡片列表。",
    ),
    "ItemsRepeater": (
        "项重复器",
        "用于构建数据驱动布局的灵活基础控件。",
        "项重复器根据数据列表和 Python 模板重复创建元素，再交给布局决定排列方式；可组合堆栈、换行、网格等布局。",
    ),
    "Border": (
        "边框",
        "在对象周围绘制边框、背景或同时绘制两者的容器。",
        "边框只能承载一个子元素，但可以通过背景、边框画刷、粗细、内边距和圆角组合出标签、卡片等不同外观。",
    ),
    "Grid": (
        "网格",
        "支持按行和列排列子元素的网格面板。",
        "网格用行定义和列定义划分区域，子元素通过 grid_row、grid_column 等属性定位，还可以跨行、跨列或让多个元素叠在同一格中。",
    ),
    "StackPanel": (
        "堆栈面板",
        "沿单行水平或垂直排列子元素的堆栈面板。",
        "堆栈面板把子元素按水平或垂直方向依次排列，通过间距与对齐方式就能拼出简洁的布局。",
    ),
    "Image": (
        "图像",
        "用于显示图像内容的控件。",
        "图像控件可以显示本地文件或网络图片，通过宽高、拉伸模式和对齐方式控制它在布局中的表现。",
    ),
    "MenuFlyout": (
        "菜单浮出控件",
        "显示一组简单命令或上下文选项的浮出菜单。",
        "菜单浮出控件挂载在按钮等控件上，点击后显示一组命令；菜单项可以带图标、分隔线，并通过 Click 事件执行操作。",
    ),
    "ScrollViewer": (
        "滚动视图",
        "可滚动、平移和缩放其内容的容器控件。",
        "滚动视图把超出可视区域的内容放进滚动区域，可以分别控制横向、纵向滚动条，以及滚动、缩放模式和滚动链。",
    ),
    "TextBlock": (
        "文本块",
        "用于显示少量只读文本的轻量控件。",
        "文本块用来显示标题、正文和说明等只读文字，可以设置字号、颜色、换行、最大行数，并允许用户选中复制。",
    ),
    "TextBox": (
        "文本框",
        "用于输入单行或多行纯文本的文本框。",
        "文本框让用户输入和编辑纯文本，可以设置标题、占位提示、最大长度、只读或禁用状态，并实时响应文本变化。",
    ),
}


def _load() -> tuple[dict[str, PageInfo], list[str], dict[str, dict[str, Any]]]:
    raw = json.loads(DATA_FILE.read_text(encoding="utf-8-sig"))
    pages: dict[str, PageInfo] = {}
    group_order: list[str] = []
    group_raw: dict[str, dict[str, Any]] = {}

    for group in raw["Groups"]:
        group_order.append(group["UniqueId"])
        group_raw[group["UniqueId"]] = group
        for item in group.get("Items", []):
            image_name = Path(item.get("ImagePath", "")).name
            title, subtitle, description = PAGE_TEXT_ZH.get(
                item["UniqueId"],
                (item["Title"], item.get("Subtitle", ""), item.get("Description", "")),
            )
            pages[item["UniqueId"]] = PageInfo(
                unique_id=item["UniqueId"],
                title=title,
                subtitle=subtitle,
                description=description,
                # 中文标题之外保留官方英文名与英文简介，搜索时中英文都能命中。
                tags=tuple(item.get("Tags", ())) + (item["Title"], item.get("Subtitle", "")),
                docs=tuple(
                    DocLink(doc.get("Title", "Documentation"), doc.get("Uri", ""))
                    for doc in item.get("Docs", ())
                    if doc.get("Uri")
                ),
                image_file=CONTROL_IMAGES_DIR / image_name,
                group_id=group["UniqueId"],
                group_title=CATEGORY_TITLES_ZH.get(group["UniqueId"], group["Title"]),
            )

    return pages, group_order, group_raw


_ALL_PAGES, _OFFICIAL_GROUP_ORDER, _GROUPS_RAW = _load()

ALL_PAGES: tuple[PageInfo, ...] = tuple(_ALL_PAGES[key] for key in IMPLEMENTED_IDS)
PAGE_LOOKUP: dict[str, PageInfo] = {page.unique_id: page for page in ALL_PAGES}

CATEGORIES: tuple[CategoryInfo, ...] = tuple(
    CategoryInfo(
        unique_id=group_id,
        title=CATEGORY_TITLES_ZH.get(group_id, _GROUPS_RAW[group_id]["Title"]),
        icon=CATEGORY_ICONS.get(group_id, "•"),
        description=CATEGORY_DESCRIPTIONS.get(group_id, ""),
        pages=tuple(page for page in ALL_PAGES if page.group_id == group_id),
    )
    for group_id in SIDEBAR_CATEGORY_IDS
)

CATEGORY_LOOKUP: dict[str, CategoryInfo] = {
    category.unique_id: category for category in CATEGORIES
}

OFFICIAL_ITEM_COUNT = len(_ALL_PAGES)


def find_pages(query: str) -> list[PageInfo]:
    """在已移植页面里按标题、说明、标签与分类搜索。"""

    needle = query.strip().casefold()
    if not needle:
        return []
    matches: list[PageInfo] = []
    for page in ALL_PAGES:
        haystack = " ".join(
            (
                page.title,
                page.subtitle,
                page.description,
                page.unique_id,
                page.group_title,
                *page.tags,
            )
        ).casefold()
        if needle in haystack:
            matches.append(page)
    return matches


__all__ = [
    "ALL_PAGES",
    "CATEGORIES",
    "CATEGORY_ICONS",
    "CATEGORY_LOOKUP",
    "DATA_FILE",
    "DocLink",
    "CATEGORY_DESCRIPTIONS",
    "CATEGORY_GLYPHS",
    "CATEGORY_TITLES_ZH",
    "CategoryInfo",
    "IMPLEMENTED_IDS",
    "OFFICIAL_ITEM_COUNT",
    "PAGE_TEXT_ZH",
    "PAGE_LOOKUP",
    "PageInfo",
    "SIDEBAR_CATEGORY_IDS",
    "find_pages",
]
