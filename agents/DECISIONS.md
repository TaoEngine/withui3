# 关键取舍

记录已经做出的重要决定，避免后续 Agent 反复试错；保持短小，新决定追加。细节见 [ARCHITECTURE.md](ARCHITECTURE.md) 与 [NOTES.md](NOTES.md)。

1. **薄包装、无 XAML、无渲染层**：控件、属性、事件直接沿用 pywinrt 的 snake_case 投影；库只把“建对象 → 设属性 → 挂父元素”压缩为 `with` + 关键字参数，不生成 `.xaml`，不维护渲染层。
2. **Minimal 与 Gallery 分离**：`examples/Minimal` 是 Agent 的最小可运行示例集（Python 文件内零注释、零 docstring，17 个脚本，用于冒烟、语法与特性验证）；`examples/Gallery` 是面向用户的仿官方 Gallery（中文 UI、详细中文注释、主题资源、响应式、最小窗口）。两者的注释与布局风格不混用。
3. **docs 属于用户**：`docs/` 是可编辑的用户手册与风格来源，用户会改它来定义自己更喜欢的写法；开发时以 docs 现有风格为准，不未经要求大改。`agents/` 是内部档案，根 `AGENTS.md` 只做索引。
4. **测试放根目录 `tests/`**：与示例解耦；`tests/README.md` 是命令入口，真窗口冒烟为最终验证。不在 `examples/` 里放测试。
5. **向原生/官方看齐的窗口与布局**：`Backdrop.Mica` + 原生 `TitleBar`（搜索框在标题栏中、汉堡按钮切换 `NavigationView.is_pane_open`）；`NavigationView` 用 `Auto` 且 `compact_mode_threshold_width=600`，让 640×500 DIP 的最小窗口仍保留图标栏；内容区与核心布局用 `Stretch` 自适应，少用固定宽度（Gallery 窗口最小 `640×500` DIP、`control_grid` 最小项宽 274、标题栏搜索 160–620 自适应）。
6. **主题资源与强调色分离**：页面颜色优先用 `theme.py` 的 `@ThemeBrushName`；`ACCENT` 只用于文字/强调，实心强调填充用 `ACCENT_FILL`，其上的文字（以及 `ACCENT_SOFT` 等强调填充上的文字）用 `TEXT_ON_ACCENT`；浅色 pastel 块显式配深色文字；源码面板固定深色。主题画刷在控件构造时解析、Hero 配色在页面构建时读取，运行中实时切换主题不保证已建控件立即更新。
7. **标题栏按钮颜色用 ctypes COM workaround**：pywinrt 目前不能把 `Color` 自动装箱成可空 `Windows.Foundation.IReference<Color>`，因此 `src/withui3/_titlebar.py` 用最小 COM 引用 + `IAppWindowTitleBar` 稳定 vtable 槽位写入；配色必须在 `SetTitleBar` 与 `window.activate()` 之后应用，并由冒烟脚本回读（`LIB3: caption-colors-ok`）。不声称超出实现的实时换色。
8. **ItemsRepeater 用 Python 模板 + 原生面板近似**：`ItemsRepeater` 不做原生虚拟化，`FlowLayout`/`VariedImageSizeLayout` 为 Python 侧近似；优先保证声明式写法可用、示例真实可运行，限制在 docs/agents 中如实写明。
