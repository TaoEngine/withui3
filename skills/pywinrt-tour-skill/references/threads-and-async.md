# 线程、apartment 与异步

> 开工前先跑 `scripts/env_report.py`。注意本文 §4 的异步部分有一条 `[未验证]`，别把它当保证。

两条规则决定了这个文件里 90% 的内容：**回调在谁抛事件的线程上跑**，**UI 线程是 STA 且不能阻塞**。

## 目录

- [1. 线程规则](#1-线程规则)
- [2. DispatcherQueue](#2-dispatcherqueue)
- [3. 跨线程更新的三种写法](#3-跨线程更新的三种写法)
- [4. 异步操作](#4-异步操作)
- [5. 回调异常](#5-回调异常)
- [6. GC 陷阱](#6-gc-陷阱)

## 1. 线程规则

`[文档]`

- 每个 WinRT 线程都在一个 COM apartment 里。没有 UI 的线程懒进 MTA；跑界面的线程必须显式 `init_apartment(ApartmentType.SINGLE_THREADED)`。
- WinRT 在**抛出事件的那个线程**上调用 handler。XAML 事件在 UI 线程抛，所以 XAML 的 handler 天然在 UI 线程；大部分设备/网络 API 在 WinRT 线程池线程上抛。
- XAML 元素属于创建它的线程，其它线程访问 → `OSError` + `RPC_E_WRONG_THREAD`。
- 线程池线程上的 `threading.local` / `contextvars` 会在**不相关的回调之间残留**——池线程复用时，上一个 handler 留下的东西下一个 handler 能看到。别把状态挂在池线程上。
- 每线程的 Python 状态（GIL 释放/重取）意味着高频小调用多线程反而更慢，不是 pywinrt 的问题，是 GIL 的成本。

`[实测]` 判断"是否在 UI 线程"最直接的办法：`DispatcherQueue.get_for_current_thread()` 在非 UI 线程返回 `None`；也可以自己记 `threading.get_ident()`。

## 2. DispatcherQueue

`[文档]` + `[实测]`

```python
from winrt.microsoft.ui.dispatching import DispatcherQueue

dq = DispatcherQueue.get_for_current_thread()   # 非 UI 线程 → None
dq.try_enqueue(fn)                              # 返回 bool；队列关闭时 False
timer = dq.create_timer()
timer.interval = timedelta(milliseconds=1500)
timer.is_repeating = False
timer.add_tick(on_tick)
timer.start()
```

要点：

- `get_for_current_thread()` 必须在 UI 线程、`Application.start` 之后拿。
- `try_enqueue` 返回 `False` 表示队列已关闭（窗口/应用正在退），此时不要重试，直接放弃并记录。
- timer 和它的 handler 都要**保引用**，否则可能在触发前被 GC `[实测]`（模板存在 `self._timer` 上）。

## 3. 跨线程更新

| 场景 | 写法 |
|---|---|
| 拿到 `DispatcherQueue` | `queue.try_enqueue(fn)`；返回 `False` 说明队列已关，放弃即可 |
| 需要"已在 UI 线程就立即执行" | 自己封装：`if queue is None or on_ui_thread: fn() else: queue.try_enqueue(fn)` |
| 一堆函数都要切回 UI 线程 | 写个装饰器包住 `fn`，别在每个调用点手写 |

"已在 UI 线程立即执行"很重要：它让回调里的同步顺序可预测，不会因为多绕一轮队列而让 UI 短暂显示旧值。

反模式：后台线程里直接 `label.text = "x"`。轻则 `OSError`，重则界面状态错乱。创建控件同样只能在 UI 线程，别在后台线程 `Button()`。

## 4. 异步操作

`[文档]`

- `await async_op` 是首选；`asyncio` 下用 `loop.call_soon_threadsafe()` 把结果转回事件循环。
- `get()` 同步阻塞取结果，`wait()` 同步阻塞等完成——**两者在 STA 线程上都抛 `RuntimeError`**（会把界面冻住）。
- 设置 `completed` 回调：`op.completed = fn`，签名 `fn(op, status)`，`status` 是 `Windows.Foundation.AsyncStatus`。
- `[实测]` 4.1.0 上：赋值不报错、已完成的操作会立刻回调；但**读回 `op.completed` 是 `None`**（投影不保留 getter），别用读回值判断是否订阅。
- `[未验证]` 真正"pending → 完成"的时序没测过。要基于 `ContentDialog.show_async()` 这类操作做流程之前，先自己验一遍。
- `[文档]` 4.0 起已完成的 operation 再次 await 会重新返回结果；没人等待的 operation 出错会报给事件循环。

`[实测]` 一个反直觉的点：`ContentDialog.show_async()`、`CalendarView` 这类"必须切线程"的操作里，别在 handler 里再 `get()`。用 `completed` 回调或 `then()`。

## 5. 回调异常

`[文档]` handler 抛出的异常如果没有处理，会穿回原生层。本项目一律不冒险：

- 事件订阅时包装成原生需要的 `(sender, args)` 形式，内部 `try/except BaseException` → `report_error(exc, context)`（`_props._make_handler`）。
- timer tick、`completed` 回调、`on_launched` 里的构建异常同样各自包一层。
- 构建期错误（属性名不存在、类型不对、在非 UI 线程建控件）**直接抛**给调用者，不要吞掉。

`[文档]` 4.0 起把 `async def` 函数当 handler 传会 `TypeError`（返回 coroutine，原生层无法等待），传 `None` 也 `TypeError`。

`[未验证]` 异常真的穿回原生层会不会直接杀进程。因为到处都 try/except，没有实测数据；别为了"验证"故意制造它。

## 6. GC 陷阱

pywinrt 的对象生命周期由引用计数 + Python GC 共同决定。`[实测]` 掉过的坑：

| 对象 | 症状 | 做法 |
|---|---|---|
| Application 实例 | 启动后行为异常 / 崩溃 | `holder.append(app)` 保引用 |
| `DispatcherQueueTimer` | 冒烟定时器不触发 | 存实例属性（`self._timer`） |
| 事件 wrapper | 偶发不触发（原生侧只持弱引用时） | 在 Python 侧保存订阅记录，退出时统一取消 |
| `Shutdown` | 运行时不关闭 / `RuntimeWarning` | 显式调用它，或用 `with initialize(...)` |

通用规则：**凡是"原生侧持有 Python 对象"的地方，都在 Python 侧留一个强引用**；`dispose` / `off` 时两边同时释放，避免引用环。
