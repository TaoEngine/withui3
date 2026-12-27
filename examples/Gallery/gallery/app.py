"""Gallery 外壳：原生 NavigationView 侧栏、AutoSuggestBox 搜索与页面分发。"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

from winrt.microsoft.ui.xaml.controls import ScrollBarVisibility
from winrt.system import unbox_string
from withui3 import (
    App,
    AutoSuggestBox,
    FontIcon,
    Grid,
    NavigationView,
    NavigationViewItem,
    NavigationViewItemHeader,
    ScrollViewer,
    StackPanel,
    TitleBar,
)
from withui3.enums import (
    Backdrop,
    HorizontalAlignment,
    NavigationViewBackButtonVisible,
    NavigationViewPaneDisplayMode,
    Orientation,
    VerticalAlignment,
)

from . import ui, views
from .catalog import (
    CATEGORIES,
    CATEGORY_GLYPHS,
    CATEGORY_LOOKUP,
    PAGE_LOOKUP,
    find_pages,
)
from .pages import build_home, get_page_builder
from .theme import (
    CANVAS,
    MIN_WINDOW_SIZE,
    WINDOW_SIZE,
)

TITLE_LOOKUP = {page.title.casefold(): page for page in PAGE_LOOKUP.values()}


@dataclass
class GalleryState:
    """窗口共享的轻量状态；导航、搜索与页面内容都在同一个原生窗口里切换。"""

    content_host: StackPanel | None = None
    content_scroll: ScrollViewer | None = None
    search_box: AutoSuggestBox | None = None
    navigation: NavigationView | None = None
    nav_items: dict[str, NavigationViewItem] = field(default_factory=dict)
    current_key: str = "home"
    query: str = ""
    visited: list[str] = field(default_factory=list)
    syncing_search: bool = False
    syncing_navigation: bool = False

    # ------------------------------------------------------------------ 导航状态

    def start(self, initial_key: str) -> None:
        self.current_key = initial_key if (
            initial_key in ("home", "all")
            or initial_key in CATEGORY_LOOKUP
            or initial_key in PAGE_LOOKUP
        ) else "home"
        if self.current_key in PAGE_LOOKUP:
            self._remember(self.current_key)
        self._select_navigation()
        self.render()

    def _remember(self, key: str) -> None:
        if key not in PAGE_LOOKUP:
            return
        if key in self.visited:
            self.visited.remove(key)
        self.visited.insert(0, key)
        del self.visited[6:]

    def navigate(self, key: str, *, from_nav: bool = False) -> None:
        if not (
            key in ("home", "all")
            or key in CATEGORY_LOOKUP
            or key in PAGE_LOOKUP
        ):
            return
        if key in PAGE_LOOKUP:
            self._remember(key)
        self.current_key = key
        self.query = ""
        self._clear_search()
        if not from_nav:
            self._select_navigation()
        self.render()

    def _clear_search(self) -> None:
        box = self.search_box
        if box is None:
            return
        self.syncing_search = True
        try:
            if box.text:
                box.text = ""
            if len(box.native.items):
                box.items = []
        finally:
            self.syncing_search = False

    def _select_navigation(self) -> None:
        nav = self.navigation
        if nav is None:
            return
        target = None if self.query else self.nav_items.get(self.current_key)
        if target is not None:
            if self.current_key in PAGE_LOOKUP:
                parent = self.nav_items.get(PAGE_LOOKUP[self.current_key].group_id)
                if parent is not None:
                    parent.is_expanded = True
            elif self.current_key in CATEGORY_LOOKUP:
                target.is_expanded = True

        self.syncing_navigation = True
        try:
            nav.native.selected_item = target.native if target is not None else None
        finally:
            self.syncing_navigation = False

    def on_navigation_selected(self, sender, _args) -> None:
        if self.syncing_navigation:
            return
        item = sender.selected_item
        if not isinstance(item, NavigationViewItem):
            return
        key = item.tag
        if not isinstance(key, str):
            try:
                key = unbox_string(key)
            except TypeError:
                return
        if key != self.current_key or self.query:
            self.navigate(key, from_nav=True)

    # ------------------------------------------------------------------ 搜索

    def on_search_changed(self, sender, _args) -> None:
        if self.syncing_search:
            return
        query = sender.text.strip()
        self.query = query
        matches = find_pages(query) if query else []
        sender.items = [page.title for page in matches[:8]]
        self._select_navigation()
        self.render()

    def on_suggestion_chosen(self, _sender, args) -> None:
        title = args.selected_item
        if not isinstance(title, str):
            try:
                title = unbox_string(title)
            except TypeError:
                return
        page = TITLE_LOOKUP.get(title.casefold())
        if page is not None:
            self.navigate(page.unique_id)

    def on_query_submitted(self, sender, args) -> None:
        query = args.query_text.strip()
        if not query:
            query = sender.text.strip()
        page = TITLE_LOOKUP.get(query.casefold())
        if page is None:
            matches = find_pages(query)
            page = matches[0] if matches else None
        if page is not None:
            self.navigate(page.unique_id)

    # ------------------------------------------------------------------ 渲染

    def render(self) -> None:
        if self.content_host is None:
            return
        self.content_host.native.children.clear()
        with self.content_host:
            if self.query:
                views.build_search_page(self.navigate, self.query)
            else:
                self._build_current()
        if self.content_scroll is not None:
            try:
                # 第三项是缩放倍率；保持 1.0，只把滚动位置归零。
                self.content_scroll.change_view(0.0, 0.0, 1.0)
            except Exception:  # noqa: BLE001 - 滚动归位失败不影响页面
                pass

    def _build_current(self) -> None:
        key = self.current_key
        if key == "home":
            build_home(self.navigate, list(self.visited))
            return
        if key == "all":
            views.build_all_controls_page(self.navigate)
            return
        category = CATEGORY_LOOKUP.get(key)
        if category is not None:
            views.build_category_page(self.navigate, category)
            return
        page = PAGE_LOOKUP.get(key)
        if page is None:
            build_home(self.navigate, list(self.visited))
            return
        builder = get_page_builder(key)
        if builder is None:
            views.build_missing_page(page)
        else:
            builder(self.navigate)


# ---------------------------------------------------------------------- 顶部栏


def build_topbar(state: GalleryState) -> None:
    """使用原生 TitleBar 承载搜索框，让标题栏也融入 Mica 与主题。"""

    search_box: AutoSuggestBox | None = None

    def fit_search(width: float) -> None:
        if search_box is not None:
            # 为标题文字、汉堡按钮和右侧系统按钮留出空间，窄窗口时自动收缩。
            search_box.width = max(160.0, min(620.0, width - 420.0))

    def titlebar_size_changed(sender, args) -> None:
        try:
            fit_search(float(args.new_size.width))
        except (AttributeError, TypeError, ValueError):
            fit_search(float(sender.actual_width))

    def toggle_pane(_sender, _args) -> None:
        nav = state.navigation
        if nav is not None:
            nav.is_pane_open = not nav.is_pane_open

    def search_changed(sender, args) -> None:
        state.on_search_changed(sender, args)

    def suggestion_chosen(sender, args) -> None:
        state.on_suggestion_chosen(sender, args)

    def query_submitted(sender, args) -> None:
        state.on_query_submitted(sender, args)

    with TitleBar(
        title="WinUI 3 控件库",
        is_pane_toggle_button_visible=True,
        is_back_button_visible=False,
        on_pane_toggle_requested=toggle_pane,
        on_size_changed=titlebar_size_changed,
        grid_row=0,
    ):
        search_box = AutoSuggestBox(
            placeholder_text="搜索控件和示例...",
            width=620,
            max_width=620,
            horizontal_alignment=HorizontalAlignment.Center,
            vertical_alignment=VerticalAlignment.Center,
            on_text_changed=search_changed,
            on_suggestion_chosen=suggestion_chosen,
            on_query_submitted=query_submitted,
        )
        fit_search(float(WINDOW_SIZE[0]))
        state.search_box = search_box


# ---------------------------------------------------------------------- 导航


def build_navigation(state: GalleryState) -> None:
    def selection_changed(sender, args) -> None:
        state.on_navigation_selected(sender, args)

    with NavigationView(
        grid_row=1,
        grid_column=0,
        is_settings_visible=False,
        is_pane_toggle_button_visible=False,
        is_back_button_visible=NavigationViewBackButtonVisible.Collapsed,
        always_show_header=False,
        # Auto：宽窗口展开为左侧栏，变窄时先收为图标栏，再收为最小形态（对齐官方）。
        pane_display_mode=NavigationViewPaneDisplayMode.Auto,
        # 官方最小宽度 640 DIP 下刚好略低于默认 641 阈值；略降阈值让最小窗口也
        # 保留一列可点击的图标栏（与官方窄窗口截图一致），而不是完全隐藏导航。
        compact_mode_threshold_width=600,
        open_pane_length=256,
        on_selection_changed=selection_changed,
    ) as nav:
        state.navigation = nav

        with NavigationViewItem("首页", tag="home") as home_item:
            state.nav_items["home"] = home_item
            FontIcon(glyph="\ue80f")
        with NavigationViewItem("全部控件", tag="all") as all_item:
            state.nav_items["all"] = all_item
            FontIcon(glyph="\ue8a9")

        NavigationViewItemHeader("分类")

        for category in CATEGORIES:
            with NavigationViewItem(
                category.title,
                tag=category.unique_id,
            ) as category_item:
                state.nav_items[category.unique_id] = category_item
                FontIcon(glyph=CATEGORY_GLYPHS.get(category.unique_id, "\ue8f1"))
                for page in category.pages:
                    state.nav_items[page.unique_id] = NavigationViewItem(
                        page.title,
                        tag=page.unique_id,
                    )

        with ScrollViewer(
            margin=(20, 8, 0, 8),
            horizontal_alignment=HorizontalAlignment.Stretch,
            vertical_alignment=VerticalAlignment.Stretch,
            vertical_scroll_bar_visibility=ScrollBarVisibility.AUTO,
            horizontal_scroll_bar_visibility=ScrollBarVisibility.DISABLED,
        ) as content_scroll:
            with StackPanel(
                orientation=Orientation.Vertical,
                spacing=22,
                margin=(0, 0, 24, 0),
                horizontal_alignment=HorizontalAlignment.Stretch,
            ) as content_host:
                state.content_scroll = content_scroll
                state.content_host = content_host


# ---------------------------------------------------------------------- 入口


def build_gallery(initial_key: str = "home") -> None:
    state = GalleryState()
    with Grid(
        rows=("Auto", "*"),
        background=CANVAS,
    ):
        build_topbar(state)
        build_navigation(state)
    state.start(initial_key)


def run(initial_key: str | None = None) -> None:
    """启动 Gallery；可用环境变量直接打开某个页面用于预览或冒烟验证。"""

    key = initial_key or os.environ.get("WITHUI3_GALLERY_START_PAGE", "home")
    app = App(
        lambda: build_gallery(key),
        scrollable=False,
        extends_content_into_title_bar=True,
    )
    app.window_backdrop = Backdrop.Mica
    app.window_title = "WinUI 3 控件库"
    app.window_size = WINDOW_SIZE
    app.window_min_size = MIN_WINDOW_SIZE
    app.run()


__all__ = ["GalleryState", "build_gallery", "build_navigation", "build_topbar", "run"]
