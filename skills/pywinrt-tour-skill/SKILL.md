---
name: winflow-pywinrt
description: 用 pywinrt 直接写 WinUI 3 桌面界面（纯代码，不写 .xaml 文件）——Windows App SDK 引导、控件树、事件、线程、资源与图片、打包，以及"看不见窗口"时怎么验证。凡是新建或修改 pywinrt / WinUI 3 应用、排查秒退、空白窗口、按钮不响应、跨线程报错、模块缺失、资源找不到，都先读它。
whenToUse: 写或调试 pywinrt + WinUI 3 代码；从零搭窗口和控件树；加事件/线程/资源/图片；打包；诊断 -1073741189 秒退、RPC_E_WRONG_THREAD、expected a WinRT object。
metadata:
  last-verified: "2026-11-20"
  verified-on: Windows 11 26300 / CPython 3.13 / winrt-runtime 4.1 / Windows App SDK 2.6
---

# pywinrt × WinUI 3（纯代码）

正文全是 **pywinrt 本身**的知识，与具体项目无关；只有末尾 §8 是当前仓库（winflow）的约定。把 §8 删掉、改掉目录名和 `name`，这个 skill 就能搬到任何 Python + WinUI 3 项目。

可信度从高到低：**源码与运行结果 → 本文档 → 网上示例**。结论标了来源：`[文档]` 官方文档、`[实测]` 在本机真跑过、`[未验证]` 别当保证。

## 0. 先查版本漂移

```powershell
uv run scripts/api_drift.py                    # 有差异时 exit=2，并写 .dsh/api-drift-report.md
uv run scripts/api_drift.py --write-baseline   # 确认新版没问题后，刷新基线
```

它用 `uv` 把**最新版 pywinrt** 装进临时环境，拆开每个模块的 `__init__.pyi` 存根，和 `references/api-baseline.json`（skill 验证时的版本）比对：包版本、模块/类/成员的新增与删除。**删除项 = 破坏性变更**，必须按报告里的清单查，因为 skill 里可能正好在用它。基线里的版本就是"已验证版本"，和 frontmatter 的 `last-verified` 对应。

为什么要这步：pywinrt 一个大版本就能改掉模块前缀、异常类型、重载规则；skill 里写的 API 名称会静默过期。靠人记版本不可靠，靠脚本比对才可靠。

## 1. 最小骨架（含依赖，可直接跑）

[scripts/minimal_app.py](scripts/minimal_app.py) 带 PEP 723 依赖声明，`uv` 会自动装环境：

```powershell
uv run scripts/minimal_app.py
$env:PYWINRT_SMOKE_EXIT_MS = "1200"; uv run scripts/minimal_app.py   # 自动关窗 + SMOKE 行
```

它演示的顺序就是正确顺序，**顺序本身是正确性的一部分**：

```python
initialize(options=InitializeOptions.ON_NO_MATCH_SHOW_UI)   # 1. Windows App SDK
Application.start(create_app)                              # 2. 阻塞进消息循环
# on_launched 里：
#   Application.current.resources.merged_dictionaries.append(XamlControlsResources())  # 3.
#   win = Window(); win.content = build_ui()                 # 4. bootstrap 之后才能建 XAML 对象
#   win.activate()                                           # 5.
# shutdown()                                                 # 6.
```

本机实测输出（就是拿来当烟雾测试的）：

```
SMOKE: backdrop
SMOKE: click 1
SMOKE: content set
SMOKE: launched
SMOKE: activated
SMOKE: closed
EXIT=0
```

## 2. 五条硬规则

1. **Bootstrap 之前不碰 XAML。** 可以 `import`，但 `Window()` / `MicaBackdrop()` / `XamlControlsResources()` 这类实例化必须在 `initialize()` 之后，否则 `OSError [WinError -2147221164] 没有注册类` `[实测]`。
2. **UI 线程是 STA，XAML 对象有线程亲和。** 跨线程访问 → `OSError` + `RPC_E_WRONG_THREAD` `[文档]`；一律 `DispatcherQueue.try_enqueue()`；STA 上禁止阻塞式 `get()`/`wait()`。
3. **`object` 属性要装箱，可空值类型不用。** `content`/`tag`/`header` 传 `str` → `TypeError: expected a WinRT object`，用 `box_string()`；`IReference<T>`（如 `is_checked`）直接收 `True/False/None` `[实测]`。
4. **声明 `Object` 的返回值只有默认接口**，要 `.as_(具体类型)`；`Type._from()` 在 4.0 已废弃。
5. **回调异常绝不穿回原生层**，且回调/timer/Application 实例都要**保引用**，否则会被 GC `[实测]`。

## 3. 故障对照

| 症状 | 原因 | 修法 |
|---|---|---|
| `OSError -2147221164 没有注册类` | Bootstrap 之前建 XAML 对象 | 挪进 `on_launched` |
| `TypeError: expected a WinRT object, not 'str'` | `object` 属性/资源 key 没装箱 | `box_string()` |
| `OSError ... RPC_E_WRONG_THREAD` | 后台线程碰控件 | `DispatcherQueue.try_enqueue` |
| STA 上 `RuntimeError` | 阻塞等待异步结果 | `await` 或 `completed` 回调 |
| 覆写的 `on_launched` 不生效 | 可覆写成员**带前导下划线** | `def _on_launched(self, args)` |
| 控件"没样式" | 没合并 `XamlControlsResources`/缺 `IXamlMetadataProvider` | 见骨架 |
| 图片不显示且无异常 | 未打包应用用了 `ms-appx:///` | `file:///` 绝对路径或 http |
| 读回对象缺成员 | 只拿到默认接口 | `obj.as_(Type)` |
| 回调偶尔不执行 | Python 对象被 GC | 模块级/实例属性保引用 |
| 秒退、退出码 `-1073741189` | 原生层异常/C++ 崩溃 | 见 [verification](references/verification-and-packaging.md) |

## 4. 搭控件树的三个动作

```python
panel = StackPanel(); panel.spacing = 12        # 1. 创建（无参构造）
button = Button(); button.content = TextBlock()  # 2. 设属性（名字 = snake_case 原生名）
panel.children.append(button)                    # 3. 追加到父节点的集合属性
Grid.set_row(button, 0)                          # 附加属性：静态方法 set_<name>(目标, 值)
```

控件名、属性名、枚举成员都直接用原生投影的名字，没有别名；写错时 `AttributeError` 就是提示。布局、表单、列表、对话框的完整写法见 [references/controls-and-layout.md](references/controls-and-layout.md)。

## 5. 按任务读细节

| 你要做的事 | 文件 |
|---|---|
| 启动、Application 子类、窗口、尺寸/DPI、Mica、退出 | [references/runtime-lifecycle.md](references/runtime-lifecycle.md) |
| 布局、表单、列表、对话框、导航 | [references/controls-and-layout.md](references/controls-and-layout.md) |
| `as_`、结构体、枚举、集合、装箱、日期时间 | [references/object-model.md](references/object-model.md) |
| 事件、线程、DispatcherQueue、异步、GC | [references/threads-and-async.md](references/threads-and-async.md) |
| 主题资源、画刷、样式、图片/URI | [references/xaml-resources-and-media.md](references/xaml-resources-and-media.md) |
| API 在哪个模块/包，怎么自省 | [references/api-map.md](references/api-map.md) |
| 验证、诊断秒退、打包成 exe | [references/verification-and-packaging.md](references/verification-and-packaging.md) |

## 6. 验证（看不见窗口也要有证据）

GUI 一律**后台起、重定向到文件**，判定三条：进程按预期退出 + 退出码符合 + stderr 为空，外加 stdout 的标记行。别用截图或"应该对了"。

```powershell
$env:PYWINRT_SMOKE_EXIT_MS = "1500"
Start-Process python -ArgumentList scripts\minimal_app.py -RedirectStandardOutput out.txt -RedirectStandardError err.txt
# 断言：out.txt 有 SMOKE: launched/activated/closed；err.txt 为空
```

`uv run` 首次会在 stderr 打印 `Installed N packages`——那是 uv 的日志，别当成程序错误。CI/受限环境的坑见 [references/verification-and-packaging.md](references/verification-and-packaging.md)。

## 7. 版本与维护

- WinUI 3 模块前缀：3.x 是 `winui3.*`，4.0 起是 `winrt.*`；3.x 的包不能被 4.x 运行时加载 `[文档]`。
- `Type._from` → `as_`；重载恢复单名；负数传无符号抛 `ValueError`；缺成员在调用时 `AttributeError` `[文档]`。
- 基线与验证范围：`references/api-baseline.json` 里的包版本 = skill 已验证的版本。确认新版可用后跑 `--write-baseline` 刷新，并把 `last-verified` 改成当天。
- 脚本约定：诊断/进度用 `logging` 输出到 stderr；stdout 只放结果路径或 `SMOKE:` 协议行，方便被脚本或测试消费。
- 新结论先验证再写进来；验证不了标 `[未验证]`；被推翻的结论直接改掉，不要并列保留。
