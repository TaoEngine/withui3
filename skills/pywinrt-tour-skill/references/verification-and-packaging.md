# 验证、诊断与打包

看不见窗口时，唯一的证据是**可机读的输出**。本文件给出一套固定做法，以及秒退/打包的排查顺序。

## 1. 判定标准

三条同时满足才算过：

1. 进程按预期退出（不是超时被杀）；
2. 退出码符合预期（正常 0）；
3. **stderr 为空**，且 stdout 里有预期的标记行（如 `SMOKE: launched/activated/closed`）。

第 3 条最关键：stderr 非空通常说明有降级路径悄悄生效（尺寸没设上、材质没应用、某个 API 抛了被吞掉）。所以设计上要求：**设计好的降级不打印**，真失败才打印。

## 2. 后台跑，重定向到文件

GUI 前台跑会占住终端；直接 `capture_output=True` 在受限沙箱里可能 `EPERM`。稳妥做法是重定向到文件：

```powershell
$env:PYWINRT_SMOKE_EXIT_MS = "1500"
Start-Process -FilePath uv `
  -ArgumentList 'run', 'scripts/minimal_app.py' `
  -RedirectStandardOutput out.txt -RedirectStandardError err.txt `
  -PassThru -WindowStyle Hidden | Wait-Process
# Windows 上 Start-Process -PassThru 的 ExitCode 有时读不到：
# 需要退出码时，套一层子 shell 在 stdout 末尾写 EXIT=$LASTEXITCODE
```

拿到 `.txt` 后断言：

```python
out = open("out.txt", encoding="utf-8", errors="replace").read()
err = open("err.txt", encoding="utf-8", errors="replace").read()
assert "SMOKE: launched" in out and "SMOKE: closed" in out
assert err.strip() == ""
```

`uv run` 首次会在 **stderr** 打印 `Installed N packages`——那是 uv 的日志，不是程序错误。要么预热一次，要么在断言里过滤掉这行。

## 3. 标记法

在应用里加一个环境变量开关，把关键状态打印成 `SMOKE:` 行（`scripts/minimal_app.py` 已经内置）：

```python
SMOKE_MS = int(os.environ.get("PYWINRT_SMOKE_EXIT_MS", "0") or 0)

def smoke(msg):
    if SMOKE_MS:
        print(f"SMOKE: {msg}", flush=True)
```

设了 `PYWINRT_SMOKE_EXIT_MS` 时，模板会：自动点一次按钮（`ButtonAutomationPeer.invoke()`，不需要鼠标）→ 打印标记 → N 毫秒后关窗。这样"事件链路通不通""窗口能不能干净退出"都变成了可断言的东西。

**要打印的是能读到的值**，不是"看起来对"：`window.visible`、`window.bounds`、`content` 是否非空、`actual_theme`、实际尺寸。

## 4. 秒退 / 崩溃排查顺序

退出码 `-1073741189`（`0xC000027B`）通常是 XAML/COM 侧异常。按这个顺序查：

1. **Bootstrap 顺序**：是不是在 `initialize()` 之前就建了 XAML 对象？（`OSError -2147221164` 是同一原因的另一表现）
2. **`IXamlMetadataProvider`**：Application 子类没有同时实现它，资源/类型解析会失败。
3. **`XamlControlsResources`**：没合并就建控件，控件没有模板，可能直接崩。
4. **`on_launched` 里的异常**：必须 `try/except` 打 traceback 再 `exit()`，否则看不到任何信息。
5. **版本组合**：`winrt-runtime` 与投影包不同代（3.x 包 + 4.x runtime）会 `AttributeError: _C_API`；App SDK 的 7 个组件要同版本。
6. **位数/运行时**：Python 位数与投影包一致；机器装了匹配的 Windows App SDK Runtime。
7. **日志兜底**：用 `python app.py` 前台跑一次看 traceback；打包后用 `pythonw` 时 stderr 会丢，改回 `python` 或写日志文件。

## 5. 打包成 exe

`[文档]` pywinrt 4.0 的投影包是**数据**：每个命名空间的 `__init__.py` 旁边有一个 `_table.pywinrt`，冻结时必须一起带上。

- PyInstaller：`winrt-runtime` 自带 hook，用 `--collect-data winrt` 之类通常够了；具体选项见官方 <https://pywinrt.readthedocs.io/en/latest/freezing/>。
- Nuitka/cx_Freeze：按文档手动包含 `_table.pywinrt`。
- `[未验证]` 本机没有打包实测；先按上面的顺序试，失败就对照官方 freezing 文档。

## 6. 分发时的两个前提

- **Windows App SDK Runtime** 必须装在目标机器上（或用 `ON_NO_MATCH_SHOW_UI` 引导用户装）。这不是 pip 依赖。
- **未打包应用**不能用 `ms-appx:///`：图片一律 `file:///` 绝对路径或 `http(s)`，见 `xaml-resources-and-media.md` §5。
