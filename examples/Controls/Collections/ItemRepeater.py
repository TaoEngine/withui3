"""ItemsRepeater 示例，对应 WinUI Gallery 的 ItemsRepeater 页面。

覆盖：基础布局与模板切换、虚拟化列表、FlowLayout 换行、混合类型集合、
嵌套 Repeater、颜色内容联动，以及食谱卡片的筛选与排序。
"""

import random
from dataclasses import dataclass

from withui3.layouts import (
    FlowLayout,
    StackLayout,
    UniformGridLayout,
    VariedImageSizeLayout,
)

from withui3 import (
    App,
    Border,
    Button,
    Ellipse,
    Grid,
    ItemsRepeater,
    RadioButtons,
    Rectangle,
    ScrollViewer,
    StackPanel,
    TextBlock,
    TextBox,
)
from withui3.enums import (
    Backdrop,
    FlowLayoutLineAlignment,
    HorizontalAlignment,
    Orientation,
    VerticalAlignment,
)

ACCENT_COLOR = "#0078D4"
CHROME_LOW_COLOR = "#E6E6E6"
SURFACE_COLOR = "#F3F3F3"
BORDER_COLOR = "#CCCCCC"

RNG = random.Random(42)

FRUITS = [
    "Apricots",
    "Bananas",
    "Grapes",
    "Strawberries",
    "Watermelon",
    "Plums",
    "Blueberries",
]
VEGETABLES = [
    "Broccoli",
    "Spinach",
    "Sweet potato",
    "Cauliflower",
    "Onion",
    "Brussels sprouts",
    "Carrots",
]
GRAINS = ["Rice", "Quinoa", "Pasta", "Bread", "Farro", "Oats", "Barley"]
PROTEINS = ["Steak", "Chicken", "Tofu", "Salmon", "Pork", "Chickpeas", "Eggs"]
EXTRAS = [
    "Garlic",
    "Lemon",
    "Butter",
    "Lime",
    "Feta Cheese",
    "Parmesan Cheese",
    "Breadcrumbs",
]


@dataclass
class Bar:
    """基础示例使用的条状数据，与 Gallery 中的 Bar 类对应。"""

    length: float
    max_length: int = 425

    @property
    def height(self) -> float:
        return self.length / 4

    @property
    def max_height(self) -> float:
        return self.max_length / 4

    @property
    def diameter(self) -> float:
        return self.length / 6

    @property
    def max_diameter(self) -> float:
        return self.max_length / 6


@dataclass
class NestedCategory:
    """嵌套 ItemsRepeater 示例中的分类数据。"""

    name: str
    items: list[str]


@dataclass
class FlowLayoutItem:
    """FlowLayout 示例中的项目数据。"""

    label: str


@dataclass
class Recipe:
    """内容密集布局示例中的食谱数据。"""

    num: int
    name: str
    color: str
    ingredients: list[str]

    @property
    def ingredients_text(self) -> str:
        return "\n".join(self.ingredients)


@dataclass
class NamedColor:
    """颜色按钮示例中的名称与颜色值。"""

    name: str
    value: str


NAMED_COLORS = [
    NamedColor("Blue", "#0000FF"),
    NamedColor("BlueViolet", "#8A2BE2"),
    NamedColor("Crimson", "#DC143C"),
    NamedColor("DarkCyan", "#008B8B"),
    NamedColor("DarkGoldenrod", "#B8860B"),
    NamedColor("DarkMagenta", "#8B008B"),
    NamedColor("DarkOliveGreen", "#556B2F"),
    NamedColor("DarkRed", "#8B0000"),
    NamedColor("DarkSlateBlue", "#483D8B"),
    NamedColor("DeepPink", "#FF1493"),
    NamedColor("IndianRed", "#CD5C5C"),
    NamedColor("MediumSlateBlue", "#7B68EE"),
    NamedColor("Maroon", "#800000"),
    NamedColor("MidnightBlue", "#191970"),
    NamedColor("Peru", "#CD853F"),
    NamedColor("SaddleBrown", "#8B4513"),
    NamedColor("SteelBlue", "#4682B4"),
    NamedColor("OrangeRed", "#FF4500"),
    NamedColor("Firebrick", "#B22222"),
    NamedColor("DarkKhaki", "#BDB76B"),
]


def section_title(text: str) -> None:
    TextBlock(text, font_size=20)


# ---------------------------------------------------------------------------
# 各示例使用的数据模板
# ---------------------------------------------------------------------------


def horizontal_bar_template(bar: Bar) -> None:
    """垂直 StackLayout 使用：一根横向的蓝色条。"""

    with Border(width=bar.max_length, background=CHROME_LOW_COLOR):
        Rectangle(
            width=bar.length,
            height=24,
            horizontal_alignment=HorizontalAlignment.Left,
            fill=ACCENT_COLOR,
        )


def vertical_bar_template(bar: Bar) -> None:
    """水平 StackLayout 使用：一根纵向的蓝色条。"""

    with Border(height=bar.max_height, background=CHROME_LOW_COLOR):
        Rectangle(
            width=48,
            height=bar.height,
            vertical_alignment=VerticalAlignment.Top,
            fill=ACCENT_COLOR,
        )


def circular_template(bar: Bar) -> None:
    """UniformGridLayout 使用：大小不同的同心圆。"""

    with Grid():
        Ellipse(
            width=bar.max_diameter,
            height=bar.max_diameter,
            horizontal_alignment=HorizontalAlignment.Center,
            vertical_alignment=VerticalAlignment.Center,
            fill=CHROME_LOW_COLOR,
        )
        Ellipse(
            width=bar.diameter,
            height=bar.diameter,
            horizontal_alignment=HorizontalAlignment.Center,
            vertical_alignment=VerticalAlignment.Center,
            fill=ACCENT_COLOR,
        )


def number_template(value: int) -> None:
    """虚拟化列表使用：奇数项为强调色，偶数项为普通色。"""

    is_accent = value % 2 == 1
    with Button(
        background=ACCENT_COLOR if is_accent else CHROME_LOW_COLOR,
        foreground="white" if is_accent else "black",
        horizontal_alignment=HorizontalAlignment.Stretch,
        vertical_alignment=VerticalAlignment.Stretch,
    ):
        TextBlock(
            str(value),
            foreground="white" if is_accent else "black",
        )


def flow_item_template(item: FlowLayoutItem) -> None:
    """FlowLayout 使用的 96×64 卡片。"""

    with Border(
        width=96,
        height=64,
        background=SURFACE_COLOR,
        border_brush=BORDER_COLOR,
        border_thickness=1,
        corner_radius=4,
    ):
        TextBlock(
            item.label,
            horizontal_alignment=HorizontalAlignment.Center,
            vertical_alignment=VerticalAlignment.Center,
        )


def mixed_type_template(item: int | str) -> None:
    """根据项目类型选择不同外观：字符串为蓝色说明块，整数为数字块。"""

    if isinstance(item, str):
        with Border(margin=10, background=ACCENT_COLOR):
            TextBlock(
                item,
                padding=10,
                foreground="white",
                horizontal_alignment=HorizontalAlignment.Center,
                vertical_alignment=VerticalAlignment.Center,
                text_wrapping=True,
            )
    else:
        with Border(margin=10, background=CHROME_LOW_COLOR):
            TextBlock(
                str(item),
                padding=10,
                font_size=28,
                horizontal_alignment=HorizontalAlignment.Center,
                vertical_alignment=VerticalAlignment.Center,
            )


def category_item_template(value: str) -> None:
    """嵌套示例内层 Repeater 使用的项目模板。"""

    with Border(margin=8, background=ACCENT_COLOR):
        TextBlock(
            value,
            padding=10,
            foreground="white",
            horizontal_alignment=HorizontalAlignment.Center,
            vertical_alignment=VerticalAlignment.Center,
            text_wrapping=True,
        )


def category_template(category: NestedCategory) -> None:
    """嵌套示例外层 Repeater 使用的分类模板。"""

    with StackPanel(orientation=Orientation.Vertical, spacing=4):
        TextBlock(category.name, padding=8, font_size=18)
        ItemsRepeater(
            items=category.items,
            item_template=category_item_template,
            layout=StackLayout(orientation=Orientation.Horizontal, spacing=8),
        )


def recipe_template(recipe: Recipe) -> None:
    """内容密集示例使用的食谱卡片。"""

    with StackPanel(
        margin=5,
        background=SURFACE_COLOR,
        border_brush=BORDER_COLOR,
        border_thickness=1,
    ):
        with Border(
            height=75,
            margin=8,
            background=recipe.color,
            opacity=0.8,
        ):
            TextBlock(
                str(recipe.num),
                padding=12,
                font_size=35,
                foreground="white",
                horizontal_alignment=HorizontalAlignment.Center,
            )
        TextBlock(recipe.name, margin=15, font_size=18, text_wrapping=True)
        TextBlock(recipe.ingredients_text, margin=15, text_wrapping=True)


# ---------------------------------------------------------------------------
# 1. 基础 ItemsRepeater：切换布局、添加和移除项目
# ---------------------------------------------------------------------------


def basic_sample() -> None:
    section_title("基础 ItemsRepeater：非交互项目")
    TextBlock(
        "用 StackLayout 或 UniformGridLayout 排列 Bar 数据，可添加、移除项目并切换布局。",
        text_wrapping=True,
    )

    bar_items = [Bar(300), Bar(25), Bar(175)]

    with StackPanel(orientation=Orientation.Horizontal, spacing=16):
        with ScrollViewer(max_height=320, max_width=460):
            basic_repeater = ItemsRepeater(
                items=bar_items,
                item_template=horizontal_bar_template,
                layout=StackLayout(orientation=Orientation.Vertical, spacing=8),
                max_width=437,
            )

        with StackPanel(orientation=Orientation.Vertical, spacing=12):

            def add_bar(sender, args) -> None:
                bar_items.append(Bar(RNG.randint(0, 425)))
                basic_repeater.refresh()

            def remove_bar(sender, args) -> None:
                if bar_items:
                    bar_items.pop(0)
                basic_repeater.refresh()

            def change_layout(sender, args) -> None:
                choice = sender.selected_item
                if choice == "垂直 StackLayout":
                    basic_repeater.layout = StackLayout(
                        orientation=Orientation.Vertical, spacing=8
                    )
                    basic_repeater.item_template = horizontal_bar_template
                elif choice == "水平 StackLayout":
                    basic_repeater.layout = StackLayout(
                        orientation=Orientation.Horizontal, spacing=8
                    )
                    basic_repeater.item_template = vertical_bar_template
                else:
                    basic_repeater.layout = UniformGridLayout(
                        min_row_spacing=8, min_column_spacing=8
                    )
                    basic_repeater.item_template = circular_template
                basic_repeater.refresh()

            Button("添加项目", on_click=add_bar)
            Button("移除项目", on_click=remove_bar)
            RadioButtons(
                header="布局",
                items=["垂直 StackLayout", "水平 StackLayout", "UniformGridLayout"],
                selected_index=0,
                on_selection_changed=change_layout,
            )


# ---------------------------------------------------------------------------
# 2. 虚拟化、可滚动的项目列表
# ---------------------------------------------------------------------------


def virtualized_list_sample() -> None:
    section_title("虚拟化、可滚动的项目列表")
    TextBlock(
        "500 个数字项。滚动时 ItemsRepeater 只创建并回收视口附近的元素。"
        "Gallery 还可切换到自定义 ActivityFeedLayout，这里使用内置的 UniformGridLayout。",
        text_wrapping=True,
    )

    numbers = list(range(500))
    with ScrollViewer(height=320, max_width=620):
        ItemsRepeater(
            items=numbers,
            item_template=number_template,
            layout=UniformGridLayout(
                min_item_width=108,
                min_item_height=108,
                min_row_spacing=12,
                min_column_spacing=12,
            ),
        )


# ---------------------------------------------------------------------------
# 3. FlowLayout：自动换行并虚拟化大型集合
# ---------------------------------------------------------------------------


def flow_layout_sample() -> None:
    section_title("用 FlowLayout 让大型集合自动换行并虚拟化")
    TextBlock(
        "500 个 96×64 的项目在 520×320 的滚动区域内换行排列。"
        "Gallery 还可切换方向、行对齐和间距，这里使用默认值。",
        text_wrapping=True,
    )

    flow_items = [FlowLayoutItem(f"Item {index}") for index in range(1, 501)]
    with ScrollViewer(
        width=520,
        height=320,
        horizontal_alignment=HorizontalAlignment.Left,
    ):
        ItemsRepeater(
            items=flow_items,
            item_template=flow_item_template,
            layout=FlowLayout(
                orientation=Orientation.Horizontal,
                line_alignment=FlowLayoutLineAlignment.Start,
                min_item_spacing=8,
                line_spacing=8,
            ),
        )


# ---------------------------------------------------------------------------
# 4. 混合类型集合
# ---------------------------------------------------------------------------


def mixed_type_sample() -> None:
    section_title("混合类型集合")
    TextBlock(
        "整数和字符串共用同一个 ItemsRepeater，模板根据项目类型选择不同外观。",
        text_wrapping=True,
    )

    mixed_items: list[int | str] = [
        64,
        "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do "
        "eiusmod tempor incididunt ut labore et dolore magna aliqua.",
        128,
        "Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris "
        "nisi ut aliquip ex ea commodo consequat.",
        256,
        "Duis aute irure dolor in reprehenderit in voluptate velit esse cillum "
        "dolore eu fugiat nulla pariatur.",
        512,
        "Excepteur sint occaecat cupidatat non proident, sunt in culpa qui "
        "officia deserunt mollit anim id est laborum.",
        1024,
    ]

    ItemsRepeater(
        items=mixed_items,
        item_template=mixed_type_template,
        layout=UniformGridLayout(min_item_width=200, min_item_height=200),
    )


# ---------------------------------------------------------------------------
# 5. 嵌套 ItemsRepeater
# ---------------------------------------------------------------------------


def nested_sample() -> None:
    section_title("嵌套 ItemsRepeater")
    TextBlock(
        "外层 Repeater 按分类纵向排列，内层 Repeater 横向排列每个分类中的项目。",
        text_wrapping=True,
    )

    categories = [
        NestedCategory("Fruits", FRUITS),
        NestedCategory("Vegetables", VEGETABLES),
        NestedCategory("Grains", GRAINS),
        NestedCategory("Proteins", PROTEINS),
    ]

    ItemsRepeater(
        items=categories,
        item_template=category_template,
        layout=StackLayout(orientation=Orientation.Vertical, spacing=8),
        vertical_alignment=VerticalAlignment.Top,
    )


# ---------------------------------------------------------------------------
# 6. 滚动动画与内容展示
# ---------------------------------------------------------------------------


def animated_sample() -> None:
    section_title("滚动动画与内容展示")
    TextBlock(
        "点击颜色按钮会更新右侧的矩形。Gallery 还会让项目按距视口中心的距离缩放，"
        "这里演示颜色内容的联动。",
        text_wrapping=True,
    )

    color_preview: Rectangle | None = None

    def color_clicked(sender, args) -> None:
        if color_preview is not None:
            color_preview.fill = sender.background

    def color_button_template(color: NamedColor) -> None:
        Button(
            content=color.name,
            background=color.value,
            foreground="white",
            horizontal_alignment=HorizontalAlignment.Stretch,
            on_click=color_clicked,
        )

    with StackPanel(orientation=Orientation.Horizontal, spacing=16):
        with ScrollViewer(width=250, height=220):
            ItemsRepeater(
                items=NAMED_COLORS,
                item_template=color_button_template,
            )
        color_preview = Rectangle(
            width=150,
            height=150,
            stroke="black",
            stroke_thickness=1,
        )


# ---------------------------------------------------------------------------
# 7. 虚拟化的内容密集布局：筛选与排序
# ---------------------------------------------------------------------------


def make_recipes(count: int) -> list[Recipe]:
    recipe_colors = [color.value for color in NAMED_COLORS]
    recipes: list[Recipe] = []

    for num in range(count):
        ingredients = [
            RNG.choice(FRUITS),
            RNG.choice(VEGETABLES),
            RNG.choice(GRAINS),
            RNG.choice(PROTEINS),
        ]
        for extra in RNG.sample(EXTRAS, RNG.randint(0, 3)):
            if extra not in ingredients:
                ingredients.append(extra)

        recipes.append(
            Recipe(
                num=num,
                name=f"Recipe {num}",
                color=recipe_colors[num % len(recipe_colors)],
                ingredients=ingredients,
            )
        )

    return recipes


def recipes_sample() -> None:
    section_title("虚拟化的内容密集布局：筛选与排序")
    TextBlock(
        "高度不一的食谱卡片使用 VariedImageSizeLayout。"
        "上方文本框按食材筛选，按钮按食材数量排序。",
        text_wrapping=True,
    )

    all_recipes = make_recipes(200)

    with StackPanel(orientation=Orientation.Horizontal, spacing=16):
        with ScrollViewer(height=480, width=440):
            recipe_repeater = ItemsRepeater(
                items=all_recipes,
                item_template=recipe_template,
                layout=VariedImageSizeLayout(width=200),
            )

        with StackPanel(orientation=Orientation.Vertical, spacing=8):
            result_text = TextBlock(f"{len(all_recipes)} 个食谱")
            descending = False

            def update_recipes(keyword: str) -> None:
                keyword = keyword.lower()
                filtered = [
                    recipe
                    for recipe in all_recipes
                    if keyword in recipe.ingredients_text.lower()
                ]
                filtered.sort(
                    key=lambda recipe: len(recipe.ingredients),
                    reverse=descending,
                )
                recipe_repeater.items = filtered
                recipe_repeater.refresh()
                result_text.text = f"{len(filtered)} 个食谱"

            def recipe_filter_changed(sender, args) -> None:
                update_recipes(sender.text)

            filter_box = TextBox(
                header="按食材筛选…",
                width=200,
                on_text_changed=recipe_filter_changed,
            )

            def sort_ascending(sender, args) -> None:
                nonlocal descending
                descending = False
                update_recipes(filter_box.text)

            def sort_descending(sender, args) -> None:
                nonlocal descending
                descending = True
                update_recipes(filter_box.text)

            Button("食材由少到多", on_click=sort_ascending)
            Button("食材由多到少", on_click=sort_descending)


def example_page() -> None:
    with ScrollViewer(), StackPanel(orientation=Orientation.Vertical, spacing=24):
        basic_sample()
        virtualized_list_sample()
        flow_layout_sample()
        mixed_type_sample()
        nested_sample()
        animated_sample()
        recipes_sample()


if __name__ == "__main__":
    app = App(example_page)
    app.window_backdrop = Backdrop.Mica
    app.window_title = "ItemsRepeater 展示"
    app.window_size = (1000, 800)

    app.run()
