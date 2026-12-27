# 测试总览

所有测试脚本都在项目根目录的 `tests/`，不放进 `examples/`。在项目根运行，
推荐使用虚拟环境（或 `uv run`；如果 `uv` 缓存被占用，可直接用
`.venv\Scripts\python.exe -B tests\<脚本>.py`）：

```powershell
$env:PYTHONDONTWRITEBYTECODE = "1"
uv run python tests\check_conventions.py
uv run python tests\smoke_minimal.py
uv run python tests\smoke_gallery.py
```

## 脚本列表

| 脚本 | 检查内容 | 自动关闭窗口 | 典型耗时 |
|---|---|---|---|
| [`check_conventions.py`](check_conventions.py) | 不启动 UI：`examples/` 顶层、Minimal 零注释/零 docstring、入口文件、AGENTS.md 的源码索引、Markdown 本地链接 | 不需要 | 数秒 |
| [`smoke_minimal.py`](smoke_minimal.py) | 递归启动 `examples/Minimal` 的全部 17 个控件示例；检查退出码、stderr、`SMOKE: launched/activated/closed` 和图片解码 | 脚本内部设置 `WITHUI3_SMOKE_EXIT_MS=900`、`WITHUI3_SMOKE_INTERACT=1` | 约 30–60 秒 |
| [`smoke_gallery.py`](smoke_gallery.py) | 首页、全部控件、7 个分类、25 个控件页，共 34 个目标；检查交互后页面重建、标记、退出码、stderr 与图片 | 脚本内部设置 `WITHUI3_SMOKE_EXIT_MS=2200` | 约 2–3 分钟 |
| [`smoke_library_features.py`](smoke_library_features.py) | 库基础能力：Grid 行列与附加属性、非滚动 App、NavigationView / AutoSuggestBox / InfoBar、StackPanel.children 等；标记 `LIB:` | 需先设 `WITHUI3_SMOKE_EXIT_MS=1800` | 数秒 |
| [`smoke_library_controls.py`](smoke_library_controls.py) | 第二批库控件：ProgressBar、ProgressRing、InfoBadge、Expander、ListView、MenuFlyoutSeparator；标记 `LIB2:` | 需先设 `WITHUI3_SMOKE_EXIT_MS=1800` | 数秒 |
| [`smoke_library_window.py`](smoke_library_window.py) | 原生 TitleBar、Mica、`@ThemeBrushName` 主题画刷、标题栏按钮配色、窗口最小尺寸；标记 `LIB3:`（含 `caption-colors-ok`、`min-size-ok`） | 需先设 `WITHUI3_SMOKE_EXIT_MS=1600` | 数秒 |

> `smoke_library_*` 是直接在真窗口中运行的脚本，不会自己设置关窗时间；
> 不设置环境变量会导致窗口一直开着。Minimal 与 Gallery 的总入口会为子进程设置环境变量。

## 运行库测试

```powershell
$env:WITHUI3_SMOKE_EXIT_MS = "1800"
uv run python tests\smoke_library_features.py
uv run python tests\smoke_library_controls.py
$env:WITHUI3_SMOKE_EXIT_MS = "1600"
uv run python tests\smoke_library_window.py
```

## 判定标准

- 进程退出码为 `0`；
- stderr 为空（事件回调里的异常会被 withui3 捕获并打印，因此也会被测试发现）；
- stdout 里出现对应脚本期望的 `SMOKE:` / `LIB:` / `LIB2:` / `LIB3:` 标记；
- 有图片的页面不出现 `SMOKE: image[...] 0x0`。

Minimal 与 Gallery 脚本会自动汇总为 `N/N 通过`。Gallery 脚本使用 Gallery
目录的官方元数据来发现目标，所以页面清单变化会自动反映到测试里。

## 源码索引与文档

- 结构约定的变化请同步 [`tests/check_conventions.py`](check_conventions.py) 与
  [AGENTS.md](../AGENTS.md)。
- 手把手说明见 [docs/09-testing-and-minimal.md](../docs/09-testing-and-minimal.md)。
- Minimal 的用途与文件清单见 [examples/Minimal/README.md](../examples/Minimal/README.md)。
- Gallery 的全量测试、页面结构与验收细节见
  [examples/Gallery/README.md](../examples/Gallery/README.md)。
