#!/usr/bin/env python3
"""Measure the architecture debts of flow-tailored-course, context by context, and stop them growing.

    python scripts/audit_architecture.py                 the table, one row per context
    python scripts/audit_architecture.py --json          the same, with the offending lines
    python scripts/audit_architecture.py --check         exit 1 if any count went above the baseline
    python scripts/audit_architecture.py --lower         write the current counts as the new baseline
                                                         (refused while a count is above it;
                                                         the first run, with no baseline, writes it)
    python scripts/audit_architecture.py --autotest

Standard library only (Python 3.10). The counts come from the syntax tree of each module; nothing is
run. The baseline is docs/architecture-baseline.json; docs/architecture.md explains each count and
the plan that lowers it.

Decisions:
- Contexts follow the value chain of a course (docs/architecture.md): source, course, presentation,
  rendering, practice, exports. A module may import its own context, an earlier one and `shared`;
  never a later one. `shared` imports no context. `surfaces` (the Atelier page, maintainer tools)
  sit outside the chain and may import anything.
- The pinned copies of the shared bricks under assets/ (ADR 0004) are `shared`, keyed `brick:<name>`
  so that a brick and the script of the same name are measured apart.
- Adapters are named in ADAPTERS: they may touch the network and the disk. Elsewhere, a disk call
  counts as a debt only outside the command shell of the script (the functions named in SHELL),
  because every script is still a command and its core is not yet split from its shell.
- TEST_SUPPORT names the modules that hold the test courses and the checks of a rendered file, used
  by the autotests only (render_checks). Writing a test course to a temporary folder and opening the
  PDF it makes is their job, so their disk calls do not count, as the tests context of the
  maintainer's other ratchets already does. Everything else still counts for them: the network, the
  clock, imports (upstream and cycles) and unsourced numbers.
- A module-level UPPERCASE constant holding a number other than 0 and 1 is sourced when the module
  docstring names it or its line carries a trailing comment; the comment is trusted, not judged.
- `replace` and `rename` are not disk calls here: the tree cannot tell `Path.replace` from
  `str.replace`, and counting every string replace made the disk count false (empty rather than wrong).
- Clock and randomness: any call to date.today, datetime.now/today/utcnow, time.time or random.*,
  outside SHELL. The shell reads the clock and passes it in.
- --check compares each (context, count) pair, not only the total, so a debt cannot move from one
  context to another unnoticed. The last line of --check --json is one JSON object
  {"total", "baseline", "increases"}, read by external health checks.
"""
from __future__ import annotations

import argparse
import ast
import io
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "flow-tailored-course"
BASELINE = ROOT / "docs" / "architecture-baseline.json"

CHAIN = ["source", "course", "presentation", "rendering", "practice", "exports"]
CONTEXTS = {
    "source": ["read_source"],
    "course": ["dossier", "dossier_files", "quiz_leak", "mock_check", "numbers_in", "check_skeletons"],
    "presentation": ["layout", "skins", "styles"],
    "rendering": ["course_files", "course_prep", "render_checks", "render_pdf", "render_typst", "autolinks", "pdf_fields", "pdf_background", "svg_kit", "taste_kit", "page_guard"],
    "practice": ["build_practice_html", "build_simulation_html", "build_training_html", "build_deck"],
    "exports": ["export_files", "export_notebooklm", "export_video_storyboard"],
    "shared": ["cdn_assets", "skill_files"],
    "surfaces": ["atelier_py", "typst_shim", "build_layout_explorer"],
}
TEST_SUPPORT = {"render_checks"}
ADAPTERS = {"cdn_assets", "skill_files", "course_files", "dossier_files", "export_files", "read_source", "build_layout_explorer", "atelier_py", "typst_shim"}
SHELL = {"main", "cli", "_cli", "autotest", "_autotest", "selftest", "_selftest"}
DISK = {"read_text", "write_text", "read_bytes", "write_bytes", "open", "mkdir", "unlink", "rmdir",
        "rglob", "glob", "iterdir", "touch", "copyfile", "copytree", "rmtree"}
NETWORK = {"urllib", "http", "requests", "httpx", "socket"}
CLOCK = {("date", "today"), ("datetime", "now"), ("datetime", "today"), ("datetime", "utcnow"), ("time", "time")}
COUNTS = ["upstream_imports", "cycles", "network", "disk", "clock", "unsourced_numbers"]


def context_of(stem: str) -> str | None:
    if stem.startswith("brick:"):
        return "shared"
    return next((c for c, mods in CONTEXTS.items() if stem in mods), None)


def modules(skill: Path) -> dict[str, Path]:
    found = {}
    for p in sorted(skill.rglob("*.py")):
        if "__pycache__" in p.parts or "examples" in p.parts:
            continue
        found["brick:" + p.stem if "assets" in p.relative_to(skill).parts else p.stem] = p
    return found


def _owner_functions(tree: ast.AST) -> dict[int, str]:
    owner = {}
    for fn in ast.walk(tree):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for n in ast.walk(fn):
                if hasattr(n, "lineno"):
                    owner.setdefault(n.lineno, fn.name) if fn.name not in SHELL else owner.__setitem__(n.lineno, fn.name)
    return owner


def _in_shell(node: ast.AST, owner: dict[int, str]) -> bool:
    return owner.get(getattr(node, "lineno", -1), "") in SHELL


def scan_module(stem: str, path: Path, known: set[str]) -> dict:
    src = path.read_text(encoding="utf-8")
    tree = ast.parse(src)
    doc = ast.get_docstring(tree) or ""
    lines = src.splitlines()
    owner = _owner_functions(tree)
    imports, network, disk, clock, numbers = set(), [], [], [], []
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            names = [a.name.split(".")[0] for a in n.names]
        elif isinstance(n, ast.ImportFrom) and n.module and not n.level:
            names = [n.module.split(".")[0]]
        else:
            names = []
        for name in names:
            if name in known and name != stem:
                imports.add(name)
            if name in NETWORK and stem not in ADAPTERS:
                network.append(f"{stem}:{n.lineno} imports {name}")
        if isinstance(n, ast.Call) and not _in_shell(n, owner):
            f = n.func
            if isinstance(f, ast.Attribute):
                base = f.value.id if isinstance(f.value, ast.Name) else getattr(f.value, "attr", "")
                if (base, f.attr) in CLOCK or base == "random":
                    clock.append(f"{stem}:{n.lineno} {base}.{f.attr}")
                if f.attr in DISK and stem not in ADAPTERS | TEST_SUPPORT:
                    disk.append(f"{stem}:{n.lineno} .{f.attr}")
            elif isinstance(f, ast.Name) and f.id == "open" and stem not in ADAPTERS | TEST_SUPPORT:
                disk.append(f"{stem}:{n.lineno} open")
    for n in getattr(tree, "body", []):
        if not isinstance(n, ast.Assign):
            continue
        for t in n.targets:
            if not (isinstance(t, ast.Name) and t.id.isupper()):
                continue
            nums = [x for x in ast.walk(n.value) if isinstance(x, ast.Constant)
                    and isinstance(x.value, (int, float)) and not isinstance(x.value, bool) and x.value not in (0, 1)]
            commented = "#" in lines[n.lineno - 1].split("=", 1)[-1] or (
                n.end_lineno and "#" in lines[n.end_lineno - 1])
            if nums and not re.search(rf"\b{t.id}\b", doc) and not commented:
                numbers.append(f"{stem}:{n.lineno} {t.id}")
    return {"imports": imports, "network": network, "disk": disk, "clock": clock, "numbers": numbers}


def _cycles(graph: dict[str, set[str]]) -> list[list[str]]:
    index, low, stack, on, out, counter = {}, {}, [], set(), [], [0]

    def visit(v):
        index[v] = low[v] = counter[0]
        counter[0] += 1
        stack.append(v)
        on.add(v)
        for w in sorted(graph.get(v, ())):
            if w not in index:
                visit(w)
                low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop()
                on.discard(w)
                comp.append(w)
                if w == v:
                    break
            if len(comp) > 1:
                out.append(sorted(comp))

    for v in sorted(graph):
        if v not in index:
            visit(v)
    return out


def audit(skill: Path = SKILL) -> dict:
    mods = modules(skill)
    known = set(mods)
    scans = {s: scan_module(s, p, known) for s, p in mods.items()}
    rows = {c: {k: [] for k in COUNTS} | {"modules": 0} for c in CONTEXTS}
    rows["unmapped"] = {k: [] for k in COUNTS} | {"modules": 0}
    for stem, sc in scans.items():
        ctx = context_of(stem) or "unmapped"
        row = rows[ctx]
        row["modules"] += 1
        for dep in sorted(sc["imports"]):
            dctx = context_of(dep)
            if ctx == "shared" and dctx != "shared":
                row["upstream_imports"].append(f"{stem} -> {dep} (shared imports a context)")
            elif ctx in CHAIN and dctx in CHAIN and CHAIN.index(dctx) > CHAIN.index(ctx):
                row["upstream_imports"].append(f"{stem} -> {dep} ({ctx} knows {dctx}, later in the chain)")
            elif ctx in CHAIN and dctx == "surfaces":
                row["upstream_imports"].append(f"{stem} -> {dep} ({ctx} knows a surface)")
        row["network"] += sc["network"]
        row["disk"] += sc["disk"]
        row["clock"] += sc["clock"]
        row["unsourced_numbers"] += sc["numbers"]
    for comp in _cycles({s: sc["imports"] for s, sc in scans.items()}):
        rows[context_of(comp[0]) or "unmapped"]["cycles"].append(" <-> ".join(comp))
    if not rows["unmapped"]["modules"]:
        del rows["unmapped"]
    return rows


def counts(rows: dict) -> dict[str, dict[str, int]]:
    return {c: {k: len(r[k]) for k in COUNTS} for c, r in rows.items()}


def total(cnt: dict) -> int:
    return sum(sum(v.values()) for v in cnt.values())


def compare(now: dict, base: dict) -> list[str]:
    ups = []
    for c, row in now.items():
        for k, v in row.items():
            b = base.get(c, {}).get(k, 0)
            if v > b:
                ups.append(f"{c}.{k} : {b} -> {v}")
    return ups


def table(rows: dict) -> str:
    head = "| Context | Modules | " + " | ".join(COUNTS) + " |"
    out = [head, "|" + "---|" * (len(COUNTS) + 2)]
    cnt = counts(rows)
    for c, r in rows.items():
        out.append(f"| {c} | {r['modules']} | " + " | ".join(str(cnt[c][k]) for k in COUNTS) + " |")
    out.append(f"| **total** | {sum(r['modules'] for r in rows.values())} | "
               + " | ".join(str(sum(cnt[c][k] for c in cnt)) for k in COUNTS) + " |")
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--lower", action="store_true")
    ap.add_argument("--autotest", action="store_true")
    a = ap.parse_args(argv)
    if a.autotest:
        return autotest()
    rows = audit()
    now = counts(rows)
    base = json.loads(BASELINE.read_text(encoding="utf-8")) if BASELINE.exists() else {}
    ups = compare(now, base.get("counts", {}))
    if a.lower:
        if ups and BASELINE.exists():
            print("refused, counts above the baseline:\n  " + "\n  ".join(ups))
            return 1
        BASELINE.write_text(json.dumps({"counts": now}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"baseline lowered to {total(now)}")
        return 0
    if a.check:
        if not a.json:
            print(f"{total(now)} debt(s), baseline {total(base.get('counts', {}))}, {len(ups)} increase(s)")
            for u in ups:
                print("  " + u)
        print(json.dumps({"total": total(now), "baseline": total(base.get("counts", {})), "increases": ups}))
        return 1 if ups else 0
    if a.json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
    else:
        print(table(rows))
    return 0


def autotest() -> int:
    ok = True

    def check(label, cond):
        nonlocal ok
        print(("ok   " if cond else "FAIL ") + label)
        ok = ok and bool(cond)

    with tempfile.TemporaryDirectory() as d:
        s = Path(d)
        (s / "layout.py").write_text('"""Uses MARGIN."""\nMARGIN = 14\nWIDTH = 62\nFLOOR = 7  # print.md\n'
                                     "import datetime\ndef pick():\n    return datetime.date.today()\n"
                                     "def main():\n    return datetime.date.today()\n", encoding="utf-8")
        (s / "dossier.py").write_text("import styles\nfrom pathlib import Path\n"
                                      "def load(p):\n    return Path(p).read_text()\n", encoding="utf-8")
        (s / "styles.py").write_text("import layout\n", encoding="utf-8")
        (s / "render_pdf.py").write_text("import render_typst\nimport urllib.request\n", encoding="utf-8")
        (s / "render_typst.py").write_text("import render_pdf\n", encoding="utf-8")
        (s / "cdn_assets.py").write_text("import urllib.request\nimport layout\n", encoding="utf-8")
        (s / "render_checks.py").write_text("import datetime\nfrom pathlib import Path\n"
                                            "def course(d):\n    Path(d).write_text('x')\n    return datetime.date.today()\n",
                                            encoding="utf-8")
        cnt = counts(audit(s))
        check("a number named in the docstring or commented is sourced; the other is not",
              cnt["presentation"]["unsourced_numbers"] == 1)
        check("the clock outside the shell counts, inside main it does not", cnt["presentation"]["clock"] == 1)
        check("course importing presentation is an upstream import", cnt["course"]["upstream_imports"] == 1)
        check("presentation importing presentation is not", cnt["presentation"]["upstream_imports"] == 0)
        check("a disk call outside the shell counts", cnt["course"]["disk"] == 1)
        check("network outside an adapter counts", cnt["rendering"]["network"] == 1)
        check("network in an adapter does not", cnt["shared"]["network"] == 0)
        check("disk in the test support does not count, its clock does", cnt["rendering"]["disk"] == 0
              and cnt["rendering"]["clock"] == 1)
        check("shared importing a context counts", cnt["shared"]["upstream_imports"] == 1)
        check("a two-module import cycle counts once", cnt["rendering"]["cycles"] == 1)
        base = {k: dict(v) for k, v in cnt.items()}
        check("equal counts are no increase", compare(cnt, base) == [])
        base["course"]["disk"] = 0
        check("a count above the baseline is an increase", compare(cnt, base) == ["course.disk : 0 -> 1"])
        moved = {k: dict(v) for k, v in cnt.items()}
        moved["course"]["disk"], moved["rendering"]["disk"] = 0, 1
        check("a debt moved to another context is an increase", compare(moved, cnt) == ["rendering.disk : 0 -> 1"])
    out = io.StringIO()
    rows = audit()
    check("the real skill has no unmapped module", "unmapped" not in rows)
    check("the real skill is measured", sum(r["modules"] for r in rows.values()) > 20)
    print(out.getvalue(), end="")
    print("autotest " + ("passed" if ok else "FAILED"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
