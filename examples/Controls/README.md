# Controls

这个文件夹用来存放支持的所有组件的示例。每个 `.py` 都是一个可以直接运行的
完整小应用：页面用 `with` 搭元素树，最后统一交给 `App` 启动。

```powershell
uv run "examples\Controls\Basic Input\Button\Button.py"
```

示例覆盖的控件与 WinUI 3 Gallery 的 “Basic input” 分类一致：

- Button / RepeatButton / HyperlinkButton / ToggleButton
- DropDownButton / SplitButton / ToggleSplitButton
- CheckBox / RadioButton / RadioButtons
- ComboBox / Slider / ToggleSwitch / RatingControl / ColorPicker
- FlipView / Image / GridView / ItemsRepeater（见 `Collections/`）

看不到窗口时用冒烟模式验证：

```powershell
$env:WITHUI3_SMOKE_EXIT_MS = "900"
$env:WITHUI3_SMOKE_INTERACT = "1"
uv run "examples\Controls\Basic Input\CheckBox.py"
```

或者一次跑完所有示例：

```powershell
uv run python tests\smoke_examples.py
```
