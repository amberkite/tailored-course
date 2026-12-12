#!/usr/bin/env python3
"""check_frontmatter.py - check the SKILL.md headers against the Agent Skills specification.

https://agentskills.io/specification . Python standard library only (a minimal parser reads
the subset of YAML the headers use: plain, quoted and folded scalars, one level of map).

Rules, per skills/<folder>/SKILL.md:
- only the six fields: name, description, license, compatibility, metadata, allowed-tools;
- name: required, 1 to 64 characters, a-z 0-9 and hyphens, no leading, trailing or double
  hyphen, equal to the folder name;
- description: required, 1 to 1024 characters;
- compatibility: 1 to 500 characters when present;
- metadata: a map whose keys and values are strings (a bare number, boolean or null is not);
- SKILL.md under 500 lines (warning only).

Usage:
  python3 scripts/check_frontmatter.py [SKILLS_DIR]    default: skills/ next to this script
  python3 scripts/check_frontmatter.py --autotest
Exit code: 0 all good, 1 at least one error, 2 nothing to check.
"""
import re
import sys
import tempfile
from pathlib import Path

ALLOWED = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
NOT_STRING = re.compile(r"^(~|null|true|false|yes|no|on|off|[-+]?[0-9][0-9_.,]*([eE][-+]?[0-9]+)?|0x[0-9a-fA-F]+)$", re.I)


class Plain(str):
    """A plain (unquoted) scalar: a string only if it does not look like a number or boolean."""


def scalar(raw):
    raw = raw.strip()
    if len(raw) >= 2 and raw[0] == "'" and raw[-1] == "'":
        return raw[1:-1].replace("''", "'")
    if len(raw) >= 2 and raw[0] == '"' and raw[-1] == '"':
        return raw[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    return Plain(raw)


def parse(text):
    """Return (dict, errors). Values: str, Plain, or dict of those."""
    lines = text.split("\n")
    errors = []
    if not lines or lines[0].strip() != "---":
        return {}, ["no frontmatter: the file must start with ---"]
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return {}, ["frontmatter not closed by ---"]
    body = lines[1:end]
    data = {}
    i = 0
    while i < len(body):
        line = body[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not m or line.startswith(" "):
            errors.append("cannot read line: %r" % line)
            i += 1
            continue
        key, rest = m.group(1), m.group(2)
        i += 1
        block = []
        while i < len(body) and (not body[i].strip() or body[i].startswith(" ")):
            block.append(body[i])
            i += 1
        while block and not block[-1].strip():
            block.pop()
        if key in data:
            errors.append("duplicate key: %s" % key)
        if rest[:1] in (">", "|"):
            parts = [b.strip() for b in block]
            data[key] = " ".join(p for p in parts if p) if rest[0] == ">" else "\n".join(parts)
        elif rest == "" and block:
            sub = {}
            for b in block:
                if not b.strip():
                    continue
                mm = re.match(r"^\s+([A-Za-z0-9_.-]+):\s*(.*)$", b)
                if mm:
                    sub[mm.group(1)] = scalar(mm.group(2)) if mm.group(2) != "" else Plain("")
                else:
                    errors.append("cannot read line under %s: %r" % (key, b))
            data[key] = sub
        elif rest == "":
            data[key] = Plain("")
        elif block:  # multi-line plain or quoted scalar
            data[key] = " ".join([rest.strip()] + [b.strip() for b in block if b.strip()])
        else:
            data[key] = scalar(rest)
    return data, errors


def is_string(v):
    if isinstance(v, Plain):
        return not NOT_STRING.match(v) or v == ""
    return isinstance(v, str)


def check_skill(folder):
    """Return (errors, warnings) for one skill folder."""
    errs, warns = [], []
    path = folder / "SKILL.md"
    if not path.is_file():
        return ["%s: no SKILL.md" % folder.name], warns
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    data, perr = parse(text)
    errs += perr
    for k in data:
        if k not in ALLOWED:
            errs.append("field not in the specification: %s (put it under metadata)" % k)
    name = data.get("name")
    if not isinstance(name, str) or not name:
        errs.append("name is required")
    else:
        if len(name) > 64:
            errs.append("name longer than 64 characters")
        if not NAME_RE.match(name):
            errs.append("name %r: only a-z, 0-9 and single hyphens, none leading or trailing" % name)
        if name != folder.name:
            errs.append("name %r differs from the folder name %r" % (name, folder.name))
    desc = data.get("description")
    if not isinstance(desc, str) or not desc.strip():
        errs.append("description is required")
    elif len(desc) > 1024:
        errs.append("description is %d characters (maximum 1024)" % len(desc))
    if "compatibility" in data:
        c = data["compatibility"]
        if not isinstance(c, str) or not c.strip():
            errs.append("compatibility must be a non-empty string")
        elif len(c) > 500:
            errs.append("compatibility is %d characters (maximum 500)" % len(c))
    for k in ("license", "allowed-tools"):
        if k in data and not isinstance(data[k], str):
            errs.append("%s must be a string" % k)
    if "metadata" in data:
        md = data["metadata"]
        if not isinstance(md, dict):
            errs.append("metadata must be a map")
        else:
            for k, v in md.items():
                if not is_string(v):
                    errs.append("metadata.%s: value %r is not a string (quote it)" % (k, str(v)))
    n = text.count("\n") + 1
    if n > 500:
        warns.append("SKILL.md has %d lines (recommended: under 500)" % n)
    return ["%s: %s" % (folder.name, e) if not e.startswith(folder.name) else e for e in errs], \
        ["%s: %s" % (folder.name, w) for w in warns]


def run(skills_dir):
    folders = sorted(p for p in skills_dir.iterdir() if p.is_dir()) if skills_dir.is_dir() else []
    if not folders:
        print("check_frontmatter: no skill folder in %s" % skills_dir, file=sys.stderr)
        return 2
    bad = 0
    for f in folders:
        errs, warns = check_skill(f)
        for w in warns:
            print("warning: %s" % w)
        for e in errs:
            print("ERROR: %s" % e)
        bad += len(errs)
        if not errs:
            print("ok: %s" % f.name)
    return 1 if bad else 0


GOOD = """---
name: demo-skill
description: >-
  A demo skill. It does a thing,
  over two lines.
license: MIT
compatibility: Any agent.
metadata:
  version: '1.0.0'
  tools: 'a; b,c'
---

# Demo
"""


def autotest():
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)

        def make(folder, text):
            d = root / folder
            d.mkdir(exist_ok=True)
            (d / "SKILL.md").write_text(text, encoding="utf-8", newline="\n")
            return d

        def expect(label, folder, text, want_errors):
            nonlocal ok
            errs, _ = check_skill(make(folder, text))
            if bool(errs) != want_errors:
                print("FAIL %s: errors=%r" % (label, errs))
                ok = False

        expect("good header", "demo-skill", GOOD, False)
        expect("good header with CRLF", "demo-skill", GOOD.replace("\n", "\r\n"), False)
        expect("unknown field", "demo-skill", GOOD.replace("license: MIT", "license: MIT\nrequires: x"), True)
        expect("name differs from folder", "other-folder", GOOD, True)
        expect("bad name", "Demo_Skill", GOOD.replace("demo-skill", "Demo_Skill"), True)
        expect("double hyphen", "demo--skill", GOOD.replace("demo-skill", "demo--skill"), True)
        expect("description too long", "demo-skill", GOOD.replace("over two lines.", "x" * 1030), True)
        expect("compatibility too long", "demo-skill", GOOD.replace("Any agent.", "x" * 501), True)
        expect("metadata number", "demo-skill", GOOD.replace("'1.0.0'", "1.0"), True)
        expect("metadata boolean", "demo-skill", GOOD.replace("'1.0.0'", "true"), True)
        expect("metadata plain text", "demo-skill", GOOD.replace("'1.0.0'", "stable"), False)
        expect("no frontmatter", "demo-skill", "# no header\n", True)
        expect("no description", "demo-skill", GOOD.replace("description: >-\n  A demo skill. It does a thing,\n  over two lines.\n", ""), True)
    if ok:
        print("autotest: OK (13 cases)")
        return 0
    return 1


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    if args == ["--autotest"]:
        return autotest()
    if args in (["-h"], ["--help"]):
        print(__doc__)
        return 0
    skills_dir = Path(args[0]) if args else Path(__file__).resolve().parent.parent / "skills"
    return run(skills_dir)


if __name__ == "__main__":
    sys.exit(main())
