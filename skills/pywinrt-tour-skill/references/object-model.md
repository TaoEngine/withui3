# WinRT 类型在 Python 里长什么样

> 开工前先跑 `scripts/env_report.py` 确认装了哪些模块。投影规则以本地 `.pyi` 存根为准。

来源以官方类型系统文档为主（https://pywinrt.readthedocs.io/en/latest/types/），标 `[实测]` 的是在真实 WinUI 环境里验证过的。

## 目录

- [1. 命名规则](#1-命名规则)
- [2. Object 包装](#2-object-包装)
- [3. 接口与自省](#3-接口与自省)
- [4. 子类化可组合类](#4-子类化可组合类)
- [5. 结构体](#5-结构体)
- [6. 枚举](#6-枚举)
- [7. 集合](#7-集合)
- [8. 数组](#8-数组)
- [9. 装箱与拆箱](#9-装箱与拆箱)
- [10. 日期与时间](#10-日期与时间)
- [11. 异常对照表](#11-异常对照表)

## 1. 命名规则

`[文档]`

| WinRT | Python |
|---|---|
| 类型 `PascalCase` | 不变 |
| 枚举成员 | `UPPER_CASE_WITH_UNDERSCORES` |
| 命名空间 | 全小写无下划线 |
| 成员（属性/方法/事件/字段） | `lower_case_with_underscores` |
| 与 Python 关键字冲突 | 末尾加 `_` |
| 可覆写 / 受保护成员 | **前导下划线**，如 `_on_launched`、`_default_style_key` |

这一条直接解释了为什么事件订阅是 `add_click`、为什么覆写的是 `_on_launched`。也是为什么调用时只能用原生名：投影没有别名，任何"更 Pythonic"的改写都会变成 `AttributeError`。

## 2. Object 包装

`[文档]`

- 每个 runtime class 实例都是 `winrt.system.Object` 的包装；包装不是对象本身。
- 同一个 WinRT 对象读两次得到**两个包装**：`==` 和 `hash()` 相等，`is` 不等。
- 包装**不能被 weakref**（对象还活着而包装已死会出问题）；Python 子类实例、Python 实现的接口可以。
- null 返回 `None`。类型注解标了 `| None` 的地方可靠，没标的也可能给 `None`。
- 实现 `IStringable` 的对象 `str()` 得到字符串。
- 实现 `IClosable` 的对象是**上下文管理器**：`with obj:` 自动关闭。
- `[文档]` 4.0 起 `_runtime_class_name_` 给出运行时类名，`_iids_` 给出实现的接口 IID 数组——排查"这到底是什么类型"最有用。

## 3. 接口与自省

`[文档]` 方法签名声明的类型只是它拿到的那一个接口。签名写 `Object` 时，包装上**没有**具体类的成员，必须再 QueryInterface：

```python
style = resources.lookup(box_string("AccentButtonStyle")).as_(Style)
```

- `obj.as_(Type)`：接受 runtime class 或接口；对象没实现 → `OSError`；传的不是类型 → `TypeError`。
- `Type._from(obj)` 在 4.0 已废弃（`DeprecationWarning`），写 `as_`。
- `isinstance()` 会真的去查询接口，不抛异常；`issubclass()` 对投影类和它实现的接口都成立。
- 接口类型不能实例化：`IStringable()` → `TypeError`。
- 4.0 起不再每次调用前查 `ApiInformation`：当前 Windows 版本没有的成员，**调用时**抛 `AttributeError` 并点名。

## 4. 子类化可组合类

`[文档]`

- 只有 WinRT 声明为 composable 的类能被 Python 继承，其余 `TypeError`。
- 子类除基类外只能加 **WinRT 接口**；mixin / 第二个 runtime class / `typing.Generic` 都 `TypeError`。
- 4.0 起可以继承构造器受保护的类（`Panel`、`Control`），但只能通过子类创建。
- `__init__` 里调用 `super().__init__()` 之前，实例没有任何 WinRT 成员（用了 `RuntimeError`）。
- 常见用法：继承 `Application` 覆写 `_on_launched`；或者写 Python 类实现 WinRT 接口（如 `IValueConverter`）。

## 5. 结构体

`[文档]`

- 投影是不可变、`@final` 的类，行为像 `NamedTuple`；字段名 snake_case。
- 修改用 `copy.replace(struct, x=200)`；`copy.copy` / `deepcopy` 返回自身。
- **可以直接传 tuple**：`window.move_and_resize((x, y, w, h))`、`Thickness(1, 2, 3, 4)` 这种位置参数都收 tuple。
- `.unpack()` 转成 tuple。
- 按字段可哈希，有 `__match_args__`（能位置匹配）。
- 不能 pickle。
- `[实测]` "结构体收 tuple"很实用：需要 `Thickness` / `CornerRadius` 之类的地方可以直接给 `(a, b, c, d)`。

## 6. 枚举

`[文档]`

- 普通枚举是 `enum.IntEnum`，带 `[Flags]` 的是 `enum.IntFlag`。
- 新版 Windows 返回的、投影里没有的值**仍是枚举实例**：等于它的数字、名字是数字字符串（如 `"99"`），但不在成员里，也不会被迭代到。用 int 构造时同理，**不抛 `ValueError`**。
- 枚举数组用枚举类型本身命名：`Array(SomeEnum, 3)`。

`[实测]` 反例值得记住：`is_back_button_visible` 的原生类型是枚举 `NavigationViewBackButtonVisible`，传 `False` 会失败。枚举属性只收枚举成员，不收 bool，也没有隐式转换。

## 7. 集合

`[文档]`

- 投影集合继承对应的 `collections.abc` 类型：`IVector` → `MutableSequence`，`IVectorView` → `Sequence`，`IMap` → `MutableMapping`。
- 4.0 起：负索引从末尾算，越界抛 `IndexError`；步长为 1 的切片可以赋值和删除；map 按内容比较，所以**不可哈希**。
- 集合还保留 WinRT 自己的方法名（`insert_at` / `remove_at` / `append` / `clear`），两种写法都能用。

`[实测]` 在 4.1.0 上验证过：

```python
panel.children.append(child)      # len 3
panel.children.insert_at(1, x)    # len 4
panel.children.remove_at(1)       # len 3
panel.children.clear()            # len 0
len(panel.children)               # 可用
```

需要按索引精确增删时用 `insert_at` / `remove_at` / `clear` 这一组。

## 8. 数组

`[文档]`

- `Array(element_type, initializer)`，元素类型传投影类型或 `winrt.system` 的标量别名；传格式字符串（`"I"`）已废弃。
- 4.0 起是带**赋值能力**的 `Sequence`：没有 `insert()`、不能 `del`；切片得到新 `Array`；两个 `Array` 按值比较；`repr()` 打印元素。
- `initializer` 可以是 int 长度、可迭代对象，或布局匹配的 buffer。

多数 UI 代码用不到数组；遇到 `Array` 参数的 API（部分设备/图形 API）照上面构造。

## 9. 装箱与拆箱

`[实测]` 这是 pywinrt 最容易让人卡住的地方，两种类型行为完全不同：

**`object` 类型属性（`content` / `tag` / `header` / 资源 key）必须手动装箱：**

```python
from winrt.system import box_string, unbox_string

button.content = box_string("文本")     # 直接传 str → TypeError
unbox_string(button.content)            # -> "文本"
```

`winrt.system` 提供 `box_boolean/int8..uint64/single/double/char16/string/guid/date_time/time_span`，以及对应的 `unbox_*`。`[文档]` 本质是 `PropertyValue.create_*`；`unbox_*` 要求装箱类型**完全一致**，否则 `TypeError`（4.0 之前是 `OSError`），需要数值互转时走 `IPropertyValue` 的 `get_int32()` 等。

**`IReference<T>`（可空值类型，如 `is_checked`）不需要装箱：**

`[实测]` `True / False / None` 直接赋给 `CheckBox.is_checked` 都正常，读回来也是原生 `bool` / `None`。

`[实测]` 资源字典的 key 也要装箱：

```python
resources.lookup(box_string("AccentButtonStyle"))
```

## 10. 日期与时间

`[实测]`

- `Windows.Foundation.DateTime` ↔ `datetime.datetime`（可空，`None` 表示未选择，无需装箱）。
- **写入按本地时间解释，读回是带 UTC 时区的 datetime**：

```python
picker.date = datetime(2026, 11, 14, 13, 45)      # 本机 UTC+8
picker.date                                        # 2026-11-14 05:45+00:00  ← 差 8 小时
picker.date == datetime(2026, 11, 14, 13, 45)     # False
```

比较前先统一时区（`x.astimezone(timezone.utc)`）。做双向绑定的防回声时必须按这个规则比较，否则每次同步都判定"不相等"，无限写回。

- `Windows.Foundation.TimeSpan` ↔ `datetime.timedelta`，原样往返。

## 11. 异常对照表

| 异常 | 常见含义 | 处理 |
|---|---|---|
| `OSError` + HRESULT | WinRT 调用失败（含 `RPC_E_WRONG_THREAD`、`没有注册类`、接口不存在） | 看 HRESULT；线程问题切回 UI 线程，注册类问题查 Bootstrap 时序 |
| `TypeError: expected a WinRT object, not 'str'` | `object` 属性没装箱 | `box_string` / `box_int32` |
| `AttributeError: ... has no attribute 'xxx'` | 当前 Windows 版本没有该成员；或事件名拼错（`add_` 不存在） | 查版本、查原生事件名 |
| `ModuleNotFoundError: No module named 'winrt.windows.xxx'` | 该命名空间的投影包没装 | 按错误里的提示装（4.0 会点名包名） |
| `RuntimeError` | STA 上阻塞等待异步结果；或包装尚未初始化 | `await` / `completed`；检查 `super().__init__()` |
| `ValueError` | 无符号整数收到负数；`Char16` 收到非 BMP 字符 | 4.0 起的新行为，修正取值范围 |
| `BufferError` | 数组/buffer 布局与元素类型不符 | 用匹配格式的 buffer |

`[文档]` 4.0 起尽量抛 Python 自己会抛的异常，所以 3.x 时代"`OSError` 兜底一切 WinRT 错误"的经验不再成立。
