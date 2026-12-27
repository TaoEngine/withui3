"""Gallery 冒烟测试：首页、全部分类与每个控件页都真实启动一次。

    uv run python tests/smoke_gallery.py

每个页面先由 ``WITHUI3_GALLERY_START_PAGE`` 直接打开，
再让 withui3 的冒烟交互自动点击侧栏的 Home，验证页面切换与事件绑定。
判定与 tests/smoke_examples.py 一致：退出码 0、stderr 为空、冒烟标记齐全。
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from examples.Gallery.gallery.catalog import ALL_PAGES, CATEGORIES  # noqa: E402
from examples.Gallery.gallery.pages import PAGE_SPECS, get_page_builder  # noqa: E402

ENTRY = ROOT / "examples" / "Gallery" / "Gallery.py"
REQUIRED = ("SMOKE: launched", "SMOKE: activated", "SMOKE: closed")


def discover() -> list[str]:
    return [
        "home",
        "all",
        *(category.unique_id for category in CATEGORIES),
        *(page.unique_id for page in ALL_PAGES),
    ]


def run_one(key: str) -> tuple[bool, str]:
    env = os.environ.copy()
    # Gallery 的卡片与图片多于单控件示例；给点击后重建的新页面留足解码时间。
    env["WITHUI3_SMOKE_EXIT_MS"] = "2200"
    env["WITHUI3_SMOKE_INTERACT"] = "1"
    env["WITHUI3_GALLERY_START_PAGE"] = key
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONDONTWRITEBYTECODE"] = "1"

    try:
        result = subprocess.run(
            [sys.executable, "-B", str(ENTRY)],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )
    except subprocess.TimeoutExpired:
        return False, "超时：窗口没有自动关闭"

    problems: list[str] = []
    if result.returncode != 0:
        problems.append(f"退出码 {result.returncode}")
    if result.stderr.strip():
        problems.append("stderr 不为空")
    for marker in REQUIRED:
        if marker not in result.stdout:
            problems.append(f"缺少 {marker}")
    for line in result.stdout.splitlines():
        if line.startswith("SMOKE: image[") and line.endswith(" 0x0"):
            problems.append(f"图片没有解码：{line}")
    if problems:
        detail = "\n".join(problems)
        return False, (
            f"{detail}\n--- stdout ---\n{result.stdout}\n"
            f"--- stderr ---\n{result.stderr}"
        )
    return True, result.stdout


def main() -> int:
    if sys.platform != "win32":
        print("SKIP: 只在 Windows 上运行")
        return 0

    registered = set(PAGE_SPECS)
    expected = {page.unique_id for page in ALL_PAGES}
    if registered != expected:
        print("页面注册表与 catalog 不一致：")
        print("  缺少:", sorted(expected - registered))
        print("  多余:", sorted(registered - expected))
        return 1
    for page in ALL_PAGES:
        if get_page_builder(page.unique_id) is None:
            print(f"FAIL  {page.unique_id}: 页面模块或构建函数尚未实现")
            return 1

    keys = discover()
    failed = 0
    for key in keys:
        ok, detail = run_one(key)
        print(f"{'PASS' if ok else 'FAIL'}  {key}")
        if not ok:
            failed += 1
            print(detail)

    print(f"\n{len(keys) - failed}/{len(keys)} 通过")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
