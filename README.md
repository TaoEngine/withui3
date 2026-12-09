# WithUI3

用声明式方式在 Python 中编写 WinUI3 界面

## 快速入门

```python
from withui3 import App

app = App()
app.window_backdrop = Backdrop.Mica
app.window_title = "你好 WithUI3"
app.window_size = (480, 320)

app.run()
```
