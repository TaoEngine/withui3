"""项目结构约定检查：不做 UI 启动，几秒内完成。

检查：
1. examples/ 顶层只允许 Minimal 与 Gallery；
2. examples/Minimal 下的 Python 文件没有注释、没有 docstring；
3. AGENTS.md、README.md、docs/README.md、agents 入口与 tests/README.md 存在；
4. src/withui3 的每个 .py 文件都在 AGENTS.md 中被点名；
5. 项目 Markdown 中的本地相对链接能解析到真实文件。

    uv run python tests/check_conventions.py

全部通过时退出码为 0，并打印 CONVENTIONS: ... 标记。
"""

from __future__ import annotations

import ast
import io
import re
import sys
import tokenize
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_INDEXES = (
    "AGENTS.md",
    "README.md",
    "docs/README.md",
    "agents/README.md",
    "agents/ARCHITECTURE.md",
    "agents/CONVENTIONS.md",
    "agents/TODO.md",
    "agents/NOTES.md",
    "agents/DECISIONS.md",
    "examples/Minimal/README.md",
    "tests/README.md",
)

MARKDOWN_FILES = (
    "README.md",
    "AGENTS.md",
    "docs/**/*.md",
    "agents/**/*.md",
    "examples/**/README.md",
    "tests/README.md",
)

_LINK = re.compile(
    r"!?\[[^\]]*\]\(\s*(<[^>]+>|[^)\s]+)(?:\s+[\"'][^\"']*[\"'])?\s*\)"
)
_FENCED_CODE = re.compile(r"```.*?```", re.DOTALL)
_EXTERNAL = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|#)", re.IGNORECASE)


def markdown_files() -> list[Path]:
    files: set[Path] = set()
    for pattern in MARKDOWN_FILES:
        files.update(ROOT.glob(pattern))
    return sorted(files)


def check_examples_layout() -> list[str]:
    examples = ROOT / "examples"
    actual = sorted(
        path.name for path in examples.iterdir() if not path.name.startswith(".")
    )
    expected = ["Gallery", "Minimal"]
    if actual != expected:
        return [f"examples/ 顶层应为 {expected}，实际为 {actual}"]
    return []


def check_minimal_no_comments() -> list[str]:
    minimal = ROOT / "examples" / "Minimal"
    problems: list[str] = []
    files = sorted(minimal.rglob("*.py"))
    if not files:
        return ["examples/Minimal 下没有 Python 文件"]
    for path in files:
        rel = path.relative_to(ROOT)
        source = path.read_text(encoding="utf-8")
        comments = [
            token
            for token in tokenize.generate_tokens(io.StringIO(source).readline)
            if token.type == tokenize.COMMENT
        ]
        if comments:
            lines = ", ".join(str(token.start[0]) for token in comments)
            problems.append(f"{rel}: 有注释（行 {lines}）")
        tree = ast.parse(source, filename=str(path))
        for node in ast.walk(tree):
            if isinstance(
                node,
                (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef),
            ) and ast.get_docstring(node):
                problems.append(f"{rel}: 有 docstring（行 {node.lineno}）")
    return problems


def check_indexes() -> list[str]:
    return [
        f"缺少入口文件：{rel}"
        for rel in REQUIRED_INDEXES
        if not (ROOT / rel).is_file()
    ]


def check_src_index() -> list[str]:
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    files = sorted(path.name for path in (ROOT / "src" / "withui3").glob("*.py"))
    missing = [name for name in files if name not in agents]
    if missing:
        return [f"AGENTS.md 未描述这些 src/withui3 文件：{', '.join(missing)}"]
    return []


def check_markdown_links() -> list[str]:
    problems: list[str] = []
    for path in markdown_files():
        text = _FENCED_CODE.sub("", path.read_text(encoding="utf-8"))
        for match in _LINK.finditer(text):
            target = match.group(1).strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1].strip()
            if _EXTERNAL.match(target):
                continue
            local = unquote(target.split("#", 1)[0].split("?", 1)[0])
            if not local:
                continue
            resolved = (path.parent / local).resolve()
            try:
                resolved.relative_to(ROOT.resolve())
            except ValueError:
                problems.append(
                    f"{path.relative_to(ROOT)}: 链接指向项目外：{target}"
                )
                continue
            if not resolved.exists():
                problems.append(
                    f"{path.relative_to(ROOT)}: 本地链接不存在：{target}"
                )
    return problems


def main() -> int:
    checks = (
        ("examples-layout-ok", check_examples_layout),
        ("minimal-no-comments-ok", check_minimal_no_comments),
        ("required-indexes-ok", check_indexes),
        ("agents-src-index-ok", check_src_index),
        ("markdown-links-ok", check_markdown_links),
    )
    problems: list[str] = []
    for marker, check in checks:
        found = check()
        problems.extend(found)
        print(f"CONVENTIONS: {marker}" if not found else f"CONVENTIONS: {marker} FAILED")
    if problems:
        print("\n--- 失败详情 ---")
        for problem in problems:
            print(f"FAIL  {problem}")
        print(f"\n{len(problems)} 项约定检查未通过")
        return 1
    print("\nCONVENTIONS: ok")
    return 0


if __name__ == "__main__":
    if sys.platform != "win32":
        print("SKIP: 约定检查可在任意系统运行，但本项目测试入口面向 Windows")
    raise SystemExit(main())
