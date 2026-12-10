"""Examples 冒烟测试：每个示例都真的启动一次窗口，再自动关掉。

    uv run python tests/smoke_examples.py

判定标准（与 pywinrt 技能的建议一致）：
1. 进程退出码为 0；
2. stderr 为空；
3. stdout 里出现 SMOKE: launched / activated / closed。
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples" / "Controls"
REQUIRED = ("SMOKE: launched", "SMOKE: activated", "SMOKE: closed")


def discover() -> list[Path]:
    return sorted(EXAMPLES.rglob("*.py"))


def run_one(path: Path) -> tuple[bool, str]:
    env = os.environ.copy()
    env["WITHUI3_SMOKE_EXIT_MS"] = "900"
    env["WITHUI3_SMOKE_INTERACT"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"

    try:
        result = subprocess.run(
            [sys.executable, str(path)],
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
        return False, f"{detail}\n--- stdout ---\n{result.stdout}\n--- stderr ---\n{result.stderr}"
    return True, result.stdout


def main() -> int:
    if sys.platform != "win32":
        print("SKIP: 只在 Windows 上运行")
        return 0

    files = discover()
    if not files:
        print(f"没有找到示例：{EXAMPLES}")
        return 1

    failed = 0
    for path in files:
        ok, detail = run_one(path)
        label = path.relative_to(EXAMPLES)
        print(f"{'PASS' if ok else 'FAIL'}  {label}")
        if not ok:
            failed += 1
            print(detail)

    print(f"\n{len(files) - failed}/{len(files)} 通过")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
