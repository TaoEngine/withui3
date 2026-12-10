#!/usr/bin/env python
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""pywinrt API 漂移检测：用 uv 拉最新版 pywinrt，拆包比对 skill 基线。

原理：pywinrt 4.x 的投影包是**纯数据**，API 面就写在每个模块的 `__init__.pyi` 里。
本脚本只解析存根、不 import、不弹窗，所以能在任何环境跑。

两种模式：

    # 1) 生成/刷新基线：用**你的项目解释器**（它装了 pywinrt）跑
    .venv\\Scripts\\python.exe scripts/api_drift.py --write-baseline

    # 2) 拉最新版并比对：脚本环境无所谓，uv 会现装最新版
    uv run scripts/api_drift.py
    uv run scripts/api_drift.py --report drift.md --json drift.json

退出码：0 无差异；2 有差异（需要更新 skill）；1 运行失败。
输出用 logging 写到 stderr；报告写文件，stdout 只留一行结果路径，方便脚本消费。
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import logging
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

LOG = logging.getLogger("pywinrt-drift")

#: 要比对的模块（pywinrt 4.x 的模块路径；不是 Python 标准库的 winrt）。
MODULES = [
    "winrt.runtime",
    "winrt.system",
    "winrt.windows.foundation",
    "winrt.windows.foundation.collections",
    "winrt.windows.ui",
    "winrt.windows.ui.text",
    "winrt.windows.graphics",
    "winrt.windows.storage.streams",
    "winrt.microsoft.ui.xaml",
    "winrt.microsoft.ui.xaml.controls",
    "winrt.microsoft.ui.xaml.controls.primitives",
    "winrt.microsoft.ui.xaml.media",
    "winrt.microsoft.ui.xaml.media.imaging",
    "winrt.microsoft.ui.xaml.markup",
    "winrt.microsoft.ui.xaml.automation.peers",
    "winrt.microsoft.ui.dispatching",
    "winrt.microsoft.ui.windowing",
    "winrt.microsoft.windows.applicationmodel.dynamicdependency.bootstrap",
]

#: 抽成员的"热点类"：api 变化最可能影响 skill 里写法的那些。
HOT_CLASSES = [
    "Application", "Window", "UIElement", "FrameworkElement", "DependencyObject",
    "ResourceDictionary", "Style", "ApplicationTheme",
    "Button", "TextBlock", "StackPanel", "Grid", "Border", "ScrollViewer",
    "ContentControl", "ContentDialog", "ListView", "GridView", "ComboBox",
    "CheckBox", "RadioButton", "TextBox", "NumberBox", "NavigationView",
    "TabView", "MenuFlyout", "MenuFlyoutItem", "SymbolIcon", "InfoBar",
    "XamlControlsResources", "DispatcherQueue", "DispatcherQueueTimer",
    "MicaBackdrop", "DesktopAcrylicBackdrop", "BitmapImage",
    "Thickness", "CornerRadius", "GridLength", "Color", "SolidColorBrush",
]

#: 用 uv 拉最新版时安装的包（不带版本约束 = 最新）。
LATEST_SPECS = [
    "winrt-runtime",
    "winrt-microsoft-windowsappsdk-winui",
    "winrt-microsoft-windowsappruntime-bootstrap",
    "winrt-windows-ui-xaml-interop",
    "winrt-windows-foundation",
    "winrt-windows-ui",
    "winrt-windows-ui-text",
    "winrt-windows-graphics",
    "winrt-windows-storage-streams",
]

_CLASS_RE = re.compile(r"^class (\w+)")
_METHOD_RE = re.compile(r"^def (\w+)\s*\(")
_MEMBER_DEF_RE = re.compile(r"^def (\w+)\s*\(")
_MEMBER_VAR_RE = re.compile(r"^(\w+)\s*:")
_MEMBER_ENUM_RE = re.compile(r"^(\w+)\s*=")


def package_versions() -> dict[str, str]:
    import importlib.metadata as metadata

    out: dict[str, str] = {}
    for dist in metadata.distributions():
        name = dist.metadata["Name"] or ""
        if re.match(r"^(winrt|winui)", name, re.I):
            out[name] = dist.version
    return dict(sorted(out.items(), key=lambda kv: kv[0].lower()))


def parse_pyi(path: Path) -> dict[str, Any]:
    """把 `__init__.pyi` 拆成 {classes, members, functions}。"""
    classes: list[str] = []
    members: dict[str, list[str]] = {}
    functions: list[str] = []
    current: str | None = None

    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not raw.strip() or raw.lstrip().startswith(("#", '"')):
            continue
        if raw.startswith("class "):
            match = _CLASS_RE.match(raw)
            current = match.group(1) if match else None
            if current:
                classes.append(current)
            continue
        if raw.startswith("def "):
            match = _METHOD_RE.match(raw)
            if match:
                functions.append(match.group(1))
            current = None
            continue
        if raw[:1] not in (" ", "\t"):
            current = None  # 退回到模块级：装饰器/type alias 等
            continue
        if current is None or current not in HOT_CLASSES:
            continue
        if raw.startswith("    ") and not raw.startswith("        "):
            line = raw.strip()
            match = _MEMBER_DEF_RE.match(line)
            if match:
                members.setdefault(current, []).append(match.group(1) + "()")
                continue
            match = _MEMBER_VAR_RE.match(line) or _MEMBER_ENUM_RE.match(line)
            if match:
                members.setdefault(current, []).append(match.group(1))

    return {
        "classes": sorted(set(classes)),
        "functions": sorted(set(functions)),
        "members": {name: sorted(set(items)) for name, items in sorted(members.items())},
    }


def module_stub(module: str) -> Path | None:
    """用 find_spec 定位存根，不 import 模块（避免触发 XAML 运行时）。"""
    try:
        spec = importlib.util.find_spec(module)
    except (ImportError, ValueError):
        return None
    if spec is None or not spec.origin:
        return None
    candidate = Path(spec.origin).with_suffix(".pyi")
    return candidate if candidate.exists() else None


def module_names(module: str) -> list[str] | None:
    """没有 .pyi 的模块（winrt.system / runtime / bootstrap 等）用 dir() 兜底。"""
    try:
        mod = importlib.import_module(module)
    except Exception:  # noqa: BLE001 - 缺包或运行时不可用都算"没这个模块"
        return None
    return sorted(name for name in dir(mod) if not name.startswith("_"))


def snapshot() -> dict[str, Any]:
    data: dict[str, Any] = {
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": sys.version.split()[0],
        "packages": package_versions(),
        "modules": {},
        "no_stub": [],
    }
    for module in MODULES:
        stub = module_stub(module)
        if stub is not None:
            data["modules"][module] = parse_pyi(stub)
            data["modules"][module]["stub_sha256"] = hashlib.sha256(stub.read_bytes()).hexdigest()[:16]
            continue
        names = module_names(module)
        if names is not None:
            data["modules"][module] = {"names": names}
            continue
        data["no_stub"].append(module)
    return data


def run_latest_snapshot(workdir: Path) -> dict[str, Any]:
    """用 uv 在临时环境安装最新版 pywinrt，然后在这个环境里跑 --snapshot。"""
    uv = os.environ.get("UV") or "uv"
    target_py = f"{sys.version_info.major}.{sys.version_info.minor}"
    out = workdir / "latest.json"
    script = Path(__file__).resolve()

    cmd = [uv, "run", "--no-project", "--python", target_py]
    for spec in LATEST_SPECS:
        cmd += ["--with", spec]
    cmd += ["python", str(script), "--snapshot-out", str(out)]

    LOG.info("调用 uv 安装最新版 pywinrt（首次可能慢，之后走缓存）…")
    LOG.debug("命令：%s", " ".join(cmd))
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        LOG.error("uv 执行失败（exit=%s）", proc.returncode)
        for line in (proc.stderr or "").splitlines()[-20:]:
            LOG.error("  %s", line)
        raise RuntimeError("无法生成最新版快照")
    if not out.exists():
        raise RuntimeError(f"最新版快照没有生成：{out}")
    return json.loads(out.read_text(encoding="utf-8"))


#: 差异条目里的英文键 -> 中文标签（报告是写给人/agent 看的）。
KEY_LABELS = {"classes": "类", "functions": "函数", "names": "导出名"}
PACKAGE_KIND = {"upgrade": "升级", "only_latest": "新版新增", "missing_latest": "新版缺失"}


def diff_snapshots(baseline: dict[str, Any], latest: dict[str, Any]) -> dict[str, Any]:
    result: dict[str, Any] = {
        "baseline": {"generated": baseline.get("generated"), "python": baseline.get("python")},
        "latest": {"generated": latest.get("generated"), "python": latest.get("python")},
        "packages": [],
        "modules": {},
        "breaking": [],
        "added": [],
    }

    for name in sorted(set(baseline.get("packages", {})) | set(latest.get("packages", {}))):
        before = baseline["packages"].get(name)
        after = latest["packages"].get(name)
        if before == after:
            continue
        kind = "upgrade" if before and after else ("only_latest" if after else "missing_latest")
        result["packages"].append({"name": name, "before": before, "after": after, "kind": kind})
        if kind == "missing_latest":
            result["breaking"].append(f"包 {name}：新版已不提供（基线是 {before}）")

    module_names = sorted(set(baseline.get("modules", {})) | set(latest.get("modules", {})))
    for module in module_names:
        before = baseline["modules"].get(module)
        after = latest["modules"].get(module)
        if before is None or after is None:
            entry = {"status": "added" if before is None else "removed"}
            result["modules"][module] = entry
            (result["breaking"] if before else result["added"]).append(f"{module}：模块{'消失' if before else '新增'}")
            continue

        change: dict[str, Any] = {}
        for key in ("classes", "functions", "names"):
            label = KEY_LABELS.get(key, key)
            gone = sorted(set(before.get(key, [])) - set(after.get(key, [])))
            new = sorted(set(after.get(key, [])) - set(before.get(key, [])))
            if gone or new:
                change[key] = {"removed": gone, "added": new}
                result["breaking"] += [f"{module}：删除{label} {item}" for item in gone]
                result["added"] += [f"{module}：新增{label} {item}" for item in new]

        member_changes: dict[str, dict[str, list[str]]] = {}
        for cls in sorted(set(before.get("members", {})) | set(after.get("members", {}))):
            old = set(before.get("members", {}).get(cls, []))
            new = set(after.get("members", {}).get(cls, []))
            gone, added = sorted(old - new), sorted(new - old)
            if gone or added:
                member_changes[cls] = {"removed": gone, "added": added}
                result["breaking"] += [f"{module}.{cls}：删除成员 {item}" for item in gone]
                result["added"] += [f"{module}.{cls}：新增成员 {item}" for item in added]
        if member_changes:
            change["members"] = member_changes

        if change:
            result["modules"][module] = change

    return result


def write_report(diff: dict[str, Any], path: Path, full_json: dict[str, Any]) -> None:
    lines = [
        "# pywinrt API 漂移报告",
        "",
        f"- 基线（skill 验证时）：{diff['baseline']['generated']}  Python {diff['baseline']['python']}",
        f"- 最新（uv 现拉）：{diff['latest']['generated']}  Python {diff['latest']['python']}",
        f"- 破坏性变更：{len(diff['breaking'])} 处；新增：{len(diff['added'])} 处；包版本变化：{len(diff['packages'])} 个",
        "",
    ]

    if diff["packages"]:
        lines += ["## 包版本", "", "| 包 | 基线 | 最新 | 状态 |", "|---|---|---|---|"]
        for item in diff["packages"]:
            lines.append(
                f"| `{item['name']}` | {item['before'] or '（未装）'} | {item['after'] or '（无）'} "
                f"| {PACKAGE_KIND.get(item['kind'], item['kind'])} |"
            )
        lines.append("")

    if diff["breaking"]:
        lines += ["## 破坏性变更（需要调查）", ""]
        lines += [f"- {item}" for item in diff["breaking"][:200]]
        if len(diff["breaking"]) > 200:
            lines.append(f"- …（其余 {len(diff['breaking']) - 200} 条见 JSON）")
        lines.append("")
    else:
        lines += ["## 破坏性变更", "", "无。", ""]

    if diff["added"]:
        lines += ["## 新增（可选补充进 skill）", ""]
        lines += [f"- {item}" for item in diff["added"][:100]]
        if len(diff["added"]) > 100:
            lines.append(f"- …（其余 {len(diff['added']) - 100} 条见 JSON）")
        lines.append("")

    lines += [
        "## 给负责更新的 agent",
        "",
        "1. 先读 release notes：<https://pywinrt.readthedocs.io/en/latest/release-notes/>",
        "2. 用最新版本跑一遍 `scripts/minimal_app.py`（`PYWINRT_SMOKE_EXIT_MS=1200`），确认还能起/关。",
        "3. 逐条过上面的破坏性变更，判断是否影响 skill 的写法；受影响就改对应 `references/`。",
        "4. 只改结论、不要并列留旧说法；改完把 `SKILL.md` 的 `last-verified` 更新为当天。",
        "5. `uv run scripts/api_drift.py --write-baseline` 刷新基线（这一步会把新版本记为已验证）。",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    json_path = path.with_suffix(".json")
    json_path.write_text(json.dumps(full_json, ensure_ascii=False, indent=2), encoding="utf-8")
    LOG.info("报告：%s", path)
    LOG.info("JSON：%s", json_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="pywinrt API 漂移检测")
    parser.add_argument("--write-baseline", action="store_true", help="刷新基线（用当前环境）")
    parser.add_argument("--baseline", type=Path, default=Path(__file__).resolve().parents[1] / "references" / "api-baseline.json")
    parser.add_argument("--report", type=Path, default=Path(".dsh") / "api-drift-report.md")
    parser.add_argument("--json", type=Path, default=None, help="只把差异 JSON 写到指定路径")
    parser.add_argument("--snapshot-out", type=Path, default=None, help="内部使用：把当前环境快照写到文件")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)-7s %(name)s: %(message)s",
        stream=sys.stderr,
    )

    if args.snapshot_out:
        args.snapshot_out.write_text(json.dumps(snapshot(), ensure_ascii=False, indent=2), encoding="utf-8")
        return 0

    current = snapshot() if args.write_baseline else None

    if args.write_baseline:
        args.baseline.parent.mkdir(parents=True, exist_ok=True)
        assert current is not None
        args.baseline.write_text(json.dumps(current, ensure_ascii=False, indent=2), encoding="utf-8")
        LOG.info("已写入基线：%s（%d 个包，%d 个模块）", args.baseline, len(current["packages"]), len(current["modules"]))
        return 0

    if not args.baseline.exists():
        LOG.error("没有基线文件：%s；先跑 --write-baseline", args.baseline)
        return 1

    baseline = json.loads(args.baseline.read_text(encoding="utf-8"))
    LOG.info("基线：%s（%s）", args.baseline, baseline.get("generated"))
    LOG.info("基线包：%s", ", ".join(f"{k}={v}" for k, v in baseline.get("packages", {}).items()) or "（无）")

    with tempfile.TemporaryDirectory(prefix="pywinrt-drift-") as tmp:
        try:
            latest = run_latest_snapshot(Path(tmp))
        except (RuntimeError, OSError) as exc:
            LOG.error("%s", exc)
            return 1
        LOG.info("最新包：%s", ", ".join(f"{k}={v}" for k, v in latest.get("packages", {}).items()) or "（无）")

        diff = diff_snapshots(baseline, latest)
        total = len(diff["breaking"]) + len(diff["added"]) + len(diff["packages"])
        if total == 0:
            LOG.info("无差异：最新版 API 与基线一致")
            return 0

        LOG.warning("发现差异：破坏性 %d / 新增 %d / 包版本 %d", len(diff["breaking"]), len(diff["added"]), len(diff["packages"]))
        for item in diff["breaking"][:10]:
            LOG.warning("  BREAKING %s", item)

        write_report(diff, args.report, {"diff": diff, "baseline": baseline, "latest": latest})
        if args.json:
            args.json.write_text(json.dumps(diff, ensure_ascii=False, indent=2), encoding="utf-8")
            LOG.info("差异 JSON：%s", args.json)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
