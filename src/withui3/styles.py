"""控件主题风格。"""

from __future__ import annotations

from enum import Enum


class ButtonStyle(str, Enum):
    """按钮的预置样式，值就是 WinUI 资源字典里的 key。"""

    Default = "DefaultButtonStyle"
    Accent = "AccentButtonStyle"
    Subtle = "SubtleButtonStyle"


__all__ = ["ButtonStyle"]
