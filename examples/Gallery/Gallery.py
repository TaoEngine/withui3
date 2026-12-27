r"""启动声明式 Python 版 WinUI Gallery。

    uv run "examples\Gallery\Gallery.py"

也可以直接运行其它页面预览：

    $env:WITHUI3_GALLERY_START_PAGE = "Button"
    uv run "examples\Gallery\Gallery.py"
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from examples.Gallery.gallery import run


if __name__ == "__main__":
    run()
