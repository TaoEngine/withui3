"""AppWindowTitleBar 的可空 ``Color`` 写入。

pywinrt 目前还不能把 Python 的 ``Color`` 自动装箱成
``Windows.Foundation.IReference<Color>``，但标题栏按钮颜色只接受这个类型。
这里用 ``ctypes`` 实现最小的 ``IReference<Color>`` COM 对象，并直接调用
``IAppWindowTitleBar`` 的稳定 vtable 槽位，逻辑对齐 Windows App SDK 的
``winrt::box_value`` 与官方 Gallery 的 ``TitleBarHelper``。
"""

from __future__ import annotations

import ctypes
from typing import Any

_HRESULT = ctypes.c_long
_ULONG = ctypes.c_ulong

_S_OK = 0
_E_NOINTERFACE = -2147467262
_E_POINTER = -2147467261

# IReference<T> 的 pinterface IID 由类型签名计算；这里固定为
# Windows.Foundation.IReference`1<Windows.UI.Color> 的 IID。
_IID_UNKNOWN = bytes.fromhex("0000000000000000c000000000000046")
_IID_INSPECTABLE = bytes.fromhex("e0e286af2db16a4c9c5ad7aa65101e90")
_IID_AGILE = bytes.fromhex("942bea94cce9e049c0ffee64ca8f5b90")
_IID_REFERENCE_COLOR = bytes.fromhex("115d8eabc1b0215a95aef16bf3a37624")
_ACCEPTED_IIDS = {
    _IID_UNKNOWN,
    _IID_INSPECTABLE,
    _IID_AGILE,
    _IID_REFERENCE_COLOR,
}

# IAppWindowTitleBar 的 vtable 槽位（IUnknown 0-2、IInspectable 3-5 之后）。
_SLOT_BUTTON_FOREGROUND = 11
_SLOT_BUTTON_HOVER_BACKGROUND = 13
_SLOT_BUTTON_HOVER_FOREGROUND = 15

# IReference 对象在设置后仍可能被 WinUI 持有，必须保持 Python 回调与内存存活。
_KEEP_ALIVE: list[Any] = []


class _Color4(ctypes.Structure):
    # Windows.UI.Color 的 ABI 布局：A、R、G、B 四个字节。
    _fields_ = [
        ("A", ctypes.c_ubyte),
        ("R", ctypes.c_ubyte),
        ("G", ctypes.c_ubyte),
        ("B", ctypes.c_ubyte),
    ]


class _ColorReference(ctypes.Structure):
    _fields_ = [
        ("vtbl", ctypes.c_void_p),
        ("refcount", _ULONG),
        ("color", _Color4),
    ]


_QI = ctypes.WINFUNCTYPE(
    _HRESULT,
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.POINTER(ctypes.c_void_p),
)
_ADDREF = ctypes.WINFUNCTYPE(_ULONG, ctypes.c_void_p)
_RELEASE = ctypes.WINFUNCTYPE(_ULONG, ctypes.c_void_p)
_GET_IIDS = ctypes.WINFUNCTYPE(
    _HRESULT,
    ctypes.c_void_p,
    ctypes.POINTER(_ULONG),
    ctypes.POINTER(ctypes.c_void_p),
)
_GET_CLASS_NAME = ctypes.WINFUNCTYPE(
    _HRESULT,
    ctypes.c_void_p,
    ctypes.POINTER(ctypes.c_void_p),
)
_GET_TRUST_LEVEL = ctypes.WINFUNCTYPE(
    _HRESULT,
    ctypes.c_void_p,
    ctypes.POINTER(ctypes.c_int),
)
_GET_VALUE = ctypes.WINFUNCTYPE(
    _HRESULT,
    ctypes.c_void_p,
    ctypes.POINTER(_Color4),
)


def _new_color_reference(alpha: int, red: int, green: int, blue: int) -> int:
    """创建只读的 IReference<Color>，返回其接口指针供 COM 调用方使用。"""

    obj = _ColorReference()
    obj.refcount = 1
    obj.color = _Color4(alpha, red, green, blue)
    vtable = (ctypes.c_void_p * 7)()

    @_QI
    def query(this: int, iid: int, out: Any) -> int:
        if not iid or not out:
            return _E_POINTER
        if ctypes.string_at(iid, 16) not in _ACCEPTED_IIDS:
            out[0] = None
            return _E_NOINTERFACE
        obj.refcount += 1
        out[0] = this
        return _S_OK

    @_ADDREF
    def addref(_this: int) -> int:
        obj.refcount += 1
        return obj.refcount

    @_RELEASE
    def release(_this: int) -> int:
        if obj.refcount:
            obj.refcount -= 1
        return obj.refcount

    @_GET_IIDS
    def get_iids(_this: int, count: Any, iids: Any) -> int:
        if not count or not iids:
            return _E_POINTER
        count[0] = 0
        iids[0] = None
        return _S_OK

    @_GET_CLASS_NAME
    def get_class_name(_this: int, name: Any) -> int:
        if not name:
            return _E_POINTER
        name[0] = None
        return _S_OK

    @_GET_TRUST_LEVEL
    def get_trust_level(_this: int, level: Any) -> int:
        if not level:
            return _E_POINTER
        level[0] = 0
        return _S_OK

    @_GET_VALUE
    def get_value(_this: int, out: Any) -> int:
        if not out:
            return _E_POINTER
        out[0] = obj.color
        return _S_OK

    callbacks = (
        query,
        addref,
        release,
        get_iids,
        get_class_name,
        get_trust_level,
        get_value,
    )
    for index, callback in enumerate(callbacks):
        vtable[index] = ctypes.cast(callback, ctypes.c_void_p).value
    obj.vtbl = ctypes.cast(vtable, ctypes.c_void_p).value
    _KEEP_ALIVE.append((obj, vtable, callbacks))
    return ctypes.addressof(obj)


def _set_color(title_bar_ptr: int, vtable: Any, slot: int, rgba: tuple[int, int, int, int]) -> None:
    reference = _new_color_reference(*rgba)
    setter_type = ctypes.WINFUNCTYPE(_HRESULT, ctypes.c_void_p, ctypes.c_void_p)
    setter = setter_type(vtable[slot])
    result = setter(ctypes.c_void_p(title_bar_ptr), ctypes.c_void_p(reference))
    if result < 0:
        raise OSError(
            f"设置标题栏颜色失败（槽位 {slot}，HRESULT 0x{result & 0xFFFFFFFF:08X}）"
        )


def set_button_colors(title_bar: Any, dark: bool) -> None:
    """设置标题栏按钮的前景色、悬停前景色与悬停背景色。

    与官方 Gallery 的 TitleBarHelper 一致：深色主题为白字 + 24/255 不透明度的
    白色悬停底，浅色主题为黑字 + 24/255 不透明度的黑色悬停底。
    """

    from winrt._winrt import interface_pointer

    raw = interface_pointer(title_bar)
    vtable = ctypes.cast(
        ctypes.c_void_p.from_address(raw).value,
        ctypes.POINTER(ctypes.c_void_p),
    )
    foreground = (255, 255, 255, 255) if dark else (255, 0, 0, 0)
    hover_background = (24, 255, 255, 255) if dark else (24, 0, 0, 0)
    _set_color(raw, vtable, _SLOT_BUTTON_FOREGROUND, foreground)
    _set_color(raw, vtable, _SLOT_BUTTON_HOVER_BACKGROUND, hover_background)
    _set_color(raw, vtable, _SLOT_BUTTON_HOVER_FOREGROUND, foreground)


__all__ = ["set_button_colors"]
