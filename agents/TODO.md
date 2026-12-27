# 待办与后续方向

只列当前真实、可执行的方向；“触发”是开始前的条件。完成后请删除对应条目，保持清单短小。实现前先读 [ARCHITECTURE.md](ARCHITECTURE.md)、[CONVENTIONS.md](CONVENTIONS.md) 与相关 docs。

## 高优先级

- [ ] **Gallery 继续补齐官方控件页（当前 25 / 127 个条目，7 个分类）**
  - 现状：`src/withui3` 已封装第二批控件（`AutoSuggestBox`、`NavigationView`、`InfoBar`、`Expander`、`ListView`/`ListViewItem`、`ProgressBar`、`ProgressRing`、`InfoBadge` 等），但 `examples/Gallery` 只登记了 25 个官方条目，这批控件尚未出现为 Gallery 页面。
  - 下一步：优先挑选官方 `ControlInfoData.json` 中已有条目、库已能实现的控件补页面（如 AutoSuggestBox、NavigationView、InfoBar、Expander、ListView、ProgressBar、ProgressRing、InfoBadge）。每个页面沿用 Gallery 规范（中文 UI、详细注释、主题资源、响应式），并按 README 步骤登记 `PAGE_TEXT_ZH`、`IMPLEMENTED_IDS`、`PAGE_SPECS`、图标与页面统计（页数/卡片数/`25 / 127` 徽标会变化，需同步 README 与 docs）。
  - 触发：扩充 Gallery 覆盖范围或用户要求某个官方页面时。
- [ ] **Minimal 与库能力保持同步**
  - 现状：`examples/Minimal` 只有 14 个 `basic_input/` + 3 个 `collections/` 最小示例（17 个 `.py`），不包含库新增的第二批控件、导航/标题栏/窗口与主题特性示例。
  - 下一步：评估在遵守“最小、无注释、无 docstring”的前提下，为新增封装或窗口特性补最小示例（或明确由 `tests/` 承担对应验证），并让 `tests/smoke_minimal.py` 覆盖新文件。
  - 触发：新增 wrapper、或 Agent 需要用 Minimal 验证语法/特性时。
- [ ] **文档随 API 与结构同步**
  - 现状：`docs/` 章节（`README` + `01`–`11`）、根 `README.md`、`AGENTS.md`、`tests/README.md`、`examples/*/README.md` 与 `agents/` 已随 Minimal/Gallery 迁移同步。
  - 下一步：任何公共导出、行为、路径、测试命令、示例数量/目录变化后，同步上述文档与索引；`tests/check_conventions.py` 会检查入口文件和本地链接，但无法检查语义过期。
  - 触发：改动 `src/withui3` 公共 API/行为、测试命令、目录或示例清单时。

## 中优先级

- [ ] **更多库控件 wrapper**
  - 现状：库已封装 40 余个控件/容器，覆盖 Minimal 与 Gallery 当前页面；对照官方 127 个条目仍有大量常用控件未封装（例如官方清单中的 `NumberBox`、`DatePicker`、`CalendarView`、`ToolTip`、`TabView`、`TreeView`、`TeachingTip` 等）。
  - 下一步：按 Gallery 下一批页面或用户需求逐个薄封装——先核对 pywinrt 的类、属性、事件与内容挂载语义（写清在 `_core.py`/`controls.py` 的最小适配），导出后补冒烟或最小示例。
  - 触发：需要新增对应 Gallery 页面或用户明确需要时；不要一次铺开。
- [ ] **主题实时切换**
  - 现状：`@ThemeBrushName` 在控件构造时解析；Gallery 的 `hero_background()`/`hero_image_opacity()`/`hero_overlay()` 在页面构建时读取 `Application.current.requested_theme`；标题栏按钮配色在启动时写入一次。运行中切换系统主题不保证已建控件即时更新。
  - 方向：评估监听 `ActualThemeChanged` 等时机、重建/刷新页面或重新应用标题栏配色的可行性，并用浅色/深色截图或冒烟验证；在做到之前保持现状并在 docs 中说明“重开最稳妥”。
  - 触发：用户要求实时主题切换或可访问性验收时。
- [ ] **测试覆盖与自动化**
  - 现状：真实窗口冒烟已覆盖 Minimal、Gallery（34 个目标）与库特性/控件/窗口（`tests/smoke_library_*.py`，含标题栏颜色回读与最小窗口读取）；`tests/check_conventions.py` 已接入结构、零注释、索引与本地链接检查，并登记在 `tests/README.md`。纯逻辑回归（如 `catalog.find_pages()`、中文映射/页面注册一致性、`theme.py` 色值与常量）和深浅/宽窄视觉回归仍主要靠人工。
  - 方向：补充不依赖窗口的纯函数测试，并考虑在 CI 中按 `check_conventions → smoke_minimal → smoke_gallery → smoke_library_*` 的顺序运行；保持真窗口冒烟作为最终门槛。
  - 触发：CI 落地、重复回归、或页面/控件数量增长时。
- [ ] **深色/窄窗口视觉回归清单**
  - 现状：深色对比度依赖主题资源、`ACCENT_FILL` 与 pastel 显式深色文字；窄窗口、Pane 折叠、标题栏搜索收缩、Hero 分层等靠人/Lead 实机验证，尚无固定检查清单或截图对照。
  - 方向：把验证要点固化为清单（浅/深主题 × 宽/窄窗口 × Pane 展开/图标栏/最小形态），至少覆盖 Gallery 首页、一个控件页、窗口最小尺寸与标题栏按钮悬停配色。
  - 触发：主题、布局或标题栏改动时。

## 低优先级

- [ ] **FlowLayout / VariedImageSizeLayout 行为完善**：当前为 Python 侧近似实现且无虚拟化；可评估更贴近原生布局的间距/对齐细节与性能提示，必要时在 docs 与 Gallery 中补充说明。触发：ItemsRepeater 使用反馈增加或示例数据量变大时。
- [ ] **窗口最小尺寸与窄布局细节**：当前最小窗口 640×500 DIP、标题栏搜索 160–620、NavigationView `Auto` + 阈值 600；后续可检查高 DPI/长标题/多语言下标题栏与卡片网格表现。触发：用户反馈或新增界面语言时。
