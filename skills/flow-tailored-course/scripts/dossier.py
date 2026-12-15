#!/usr/bin/env python3
"""dossier.py - the bridge between a course's Components and its Dossier in the Atelier.

The Atelier (references/workshop.md) is an optional claude.ai page over the same steps as the
conversation. The agent and the page share one Dossier per course, kept in the page's database
(db documents, each capped at 256 KiB, measured on 2026-12-13). This script holds every rule of
that exchange, so the agent (CPython) and the page (the same file under Pyodide) apply the same:

    validate KIND FILE     check a Dossier document against schemas/KIND.schema.json
                           (KIND: dossier, cadrage, perimetre, plan, composants, partie, journal)
    steps [--lang fr]      the steps of a course with their nature: [AI], [Calculation] or [You]
                           (templates/steps.json), as the agent announces them in the conversation
    event ID STEP DETAIL [--etat fait|en-cours|erreur|attente] [--tour N]
                           the db_write call that adds one event to the Dossier's journal
    recap DOSSIER.json     the recap of references/intake.md §4, from a Dossier export (below)
    header DOSSIER.json [--objet cours|interro]   the header lines of course.md (or of the mock exam) for the style of the plan
    skin DOSSIER.json --objet cartes              the skin of an output (cartes: the "skin" key of cards.json)
    pack COMPONENTS ID N   bundle Components/ as version N of the Dossier ID: writes the manifest and
                           the db_write calls (ops-NN.json, at most 180 000 bytes of text each), and
                           the same bundle as one file for an artifact upload (vN.json)
    unpack BUNDLE DIR      write the files of a bundle (vN.json) into DIR
    --autotest

A Dossier export is one JSON object with the documents the agent read with db_get:
    {"dossier": {...}, "cadrage": {...}, "perimetre": {...}, "plan": {...}}
(any of the last three may be missing).

What is never stored: the current level of D4 (struggling or not) stay in the page and leave it
only as a style; Components/learner.md is never packed (pack refuses it and lists it as left out).

Python standard library only. Exit codes: 0 success, 1 invalid document or failed autotest,
2 usage error.
"""
import base64
import hashlib
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
SKILL = HERE.parent
SCHEMAS = SKILL / "schemas"
TEMPLATES = SKILL / "templates"
sys.path.insert(0, str(HERE))

KINDS = ("dossier", "cadrage", "perimetre", "plan", "composants", "partie", "journal", "echange")
STATUSES = ("cadrage", "cadrage-valide", "perimetre", "perimetre-valide", "redaction", "a-relire", "relu",
            "livre")
# Who acts at each status: the user in the page, or the agent in the conversation.
TURN = {"cadrage": "user", "cadrage-valide": "agent", "perimetre": "user", "perimetre-valide": "agent",
        "redaction": "agent", "a-relire": "user", "relu": "done", "livre": "done"}
PART_BYTES = 180_000          # text per db part; the cap of a db document is 256 KiB (measured)
CALL_BYTES = 200_000          # text per db_write call the agent sends
NEVER_PACKED = ("learner.md",)  # the learner sheet stays on the agent's side (SKILL.md key rule 4)
SKIP_SUFFIXES = (".pdf", ".apkg", ".zip", ".pyc")
TEXT_SUFFIXES = (".md", ".json", ".py", ".svg", ".txt", ".csv", ".typ", ".css", ".html")


def steps():
    """templates/steps.json: the groups of steps, each step with its nature (ia, calc, you) and where it
    runs (conv: the agent's conversation; page: the Atelier)."""
    return json.loads((TEMPLATES / "steps.json").read_text(encoding="utf-8"))


def step(key):
    for g in steps()["groups"]:
        for s in g["steps"]:
            if s["key"] == key:
                return s
    raise DossierError(f"unknown step {key!r}")


def announce(key, lang="en"):
    """One line for the conversation: "[AI] Writing: two writers, one notion at a time." The same name
    and the same label as the page's Suivi zone."""
    s, nat = step(key), steps()["natures"]
    n = nat[s["nature"]]
    return f"[{n.get(lang, n['en'])}] {s['name'].get(lang, s['name']['en'])}"


def event(dossier_id, key, detail, etat="en-cours", tour=None, at=None):
    """The db_write op that adds one event to dossiers/{id}/journal: a new document each time (no
    ifVersion needed), named by its UTC time so that the page sorts them."""
    step(key)
    if not at:
        raise DossierError("the time of the entry is passed in (at=...): the command reads the clock, not the rule")
    now = at
    stamp = re.sub(r"[^0-9]", "", now)[:20]
    data = {"schema": "journal/1", "etape": key, "etat": etat, "detail": detail[:300], "a": now}
    if tour:
        data["tour"] = int(tour)
    problems = validate("journal", data)
    if problems:
        raise DossierError("; ".join(problems))
    return {"op": "set", "path": f"dossiers/{dossier_id}/journal/{stamp}-{key}", "data": data}


def exchange(dossier_id, texte, options=None, recommande=None, raison=None, at=None):
    """The db_write op of one exchange shown in the Atelier: a question (options "cle|libellé|conséquence",
    2 to 4, one recommended) or, without options, a message. The page writes the answer in the same
    document; read it there (references/workshop.md §4)."""
    if not at:
        raise DossierError("the time of the entry is passed in (at=...): the command reads the clock, not the rule")
    now = at
    stamp = re.sub(r"[^0-9]", "", now)[:20]
    data = {"schema": "echange/1", "type": "question" if options else "message", "texte": texte, "a": now}
    if options:
        opts = []
        for o in options:
            parts = [x.strip() for x in o.split("|")]
            if len(parts) < 2 or not parts[0] or not parts[1]:
                raise DossierError(f"option '{o}': write it cle|libellé|conséquence")
            opts.append({"cle": parts[0], "libelle": parts[1], **({"consequence": parts[2]} if len(parts) > 2 and parts[2] else {})})
        data["options"] = opts
        if recommande not in [o["cle"] for o in opts]:
            raise DossierError(f"--recommande must be one of {[o['cle'] for o in opts]}")
        data["recommande"] = recommande
        if raison:
            data["raison"] = raison
    problems = validate("echange", data)
    if problems:
        raise DossierError("; ".join(problems))
    return {"op": "set", "path": f"dossiers/{dossier_id}/echanges/{stamp}-{'q' if options else 'm'}", "data": data}


class DossierError(Exception):
    """An invalid document or bundle."""


# ---- schemas -------------------------------------------------------------------------------------

def schema(kind):
    if kind not in KINDS:
        raise DossierError(f"unknown kind '{kind}'; admitted: {', '.join(KINDS)}")
    return json.loads((SCHEMAS / f"{kind}.schema.json").read_text(encoding="utf-8"))


def _check(value, sch, path, errors):
    """The subset of JSON Schema the schemas use (local $ref to $defs inlined first): type, const, enum, required, properties,
    additionalProperties (bool or schema), propertyNames, items, minLength, maxLength, pattern,
    minimum, minItems, maxItems, not."""
    t = sch.get("type")
    types = {"object": dict, "array": list, "string": str, "boolean": bool}
    if t == "integer":
        if not (isinstance(value, int) and not isinstance(value, bool)):
            errors.append(f"{path}: expected an integer")
            return
    elif t in types and not isinstance(value, types[t]):
        errors.append(f"{path}: expected {t}")
        return
    if "const" in sch and value != sch["const"]:
        errors.append(f"{path}: expected {sch['const']!r}")
    if "enum" in sch and value not in sch["enum"]:
        errors.append(f"{path}: {value!r} not in {sch['enum']}")
    if "not" in sch:
        sub = []
        _check(value, sch["not"], path, sub)
        if not sub:
            errors.append(f"{path}: {value!r} is not allowed")
    if isinstance(value, str):
        if len(value) < sch.get("minLength", 0):
            errors.append(f"{path}: too short")
        if "maxLength" in sch and len(value) > sch["maxLength"]:
            errors.append(f"{path}: longer than {sch['maxLength']} characters")
        if "pattern" in sch and not re.search(sch["pattern"], value):
            errors.append(f"{path}: {value!r} does not match {sch['pattern']}")
    if isinstance(value, int) and not isinstance(value, bool) and value < sch.get("minimum", value):
        errors.append(f"{path}: below {sch['minimum']}")
    if isinstance(value, list):
        if "maxItems" in sch and len(value) > sch["maxItems"]:
            errors.append(f"{path}: more than {sch['maxItems']} items")
        if "minItems" in sch and len(value) < sch["minItems"]:
            errors.append(f"{path}: fewer than {sch['minItems']} items")
        for i, v in enumerate(value):
            if "items" in sch:
                _check(v, sch["items"], f"{path}[{i}]", errors)
    if isinstance(value, dict):
        for k in sch.get("required", ()):
            if k not in value:
                errors.append(f"{path}: missing {k}")
        props = sch.get("properties", {})
        extra = sch.get("additionalProperties", True)
        for k, v in value.items():
            if "propertyNames" in sch:
                _check(k, dict(sch["propertyNames"], type="string"), f"{path}.{k} (name)", errors)
            if k in props:
                _check(v, props[k], f"{path}.{k}", errors)
            elif extra is False:
                errors.append(f"{path}: unknown key {k}")
            elif isinstance(extra, dict):
                _check(v, extra, f"{path}.{k}", errors)


def _inline(sch, root):
    """The schema with its local references (`{"$ref": "#/$defs/<name>"}`) replaced by their target."""
    if isinstance(sch, dict):
        ref = sch.get("$ref", "")
        if ref.startswith("#/$defs/"):
            return _inline(root["$defs"][ref[len("#/$defs/"):]], root)
        return {k: _inline(v, root) for k, v in sch.items() if k != "$defs"}
    if isinstance(sch, list):
        return [_inline(v, root) for v in sch]
    return sch


def validate(kind, doc):
    """The list of problems of a document (empty when valid)."""
    errors = []
    root = schema(kind)
    _check(doc, _inline(root, root), kind, errors)
    return errors


# ---- intake data ---------------------------------------------------------------------------------

def intake():
    return json.loads((TEMPLATES / "intake.json").read_text(encoding="utf-8"))


def questions():
    return {q["id"]: q for s in intake()["steps"] for q in s["questions"]}


def answer_text(qid, value, lang):
    """The words of an answer: the option label for a choice, the text itself otherwise."""
    q = questions().get(qid)
    if q and q.get("options"):
        for key, label in q["options"]:
            if key == value:
                return label.get(lang) or label["en"]
    return value


# ---- recap and header ----------------------------------------------------------------------------

RECAP = {
    "fr": ("COURS SUR MESURE - RÉCAPITULATIF", "Pour", "utilisé par", "Matière", "source", "Notions (dans l'ordre)",
           "Prérequis (testés d'abord, une page de rattrapage chacun)", "But et échéance", "aucune",
           "Point de départ", "lacunes", "acquis", "brouillon", "Apprenant", "centres d'intérêt", "objectif",
           "inspiration", "humour", "Conditions", "cartes sur", "Style", "style", "habillage",
           "mise en page", "Sorties", "À compléter", "Confidentialité",
           "le cadrage est gardé dans la base de votre Atelier (claude.ai) ; les besoins de lecture n'y sont pas "
           "écrits, seul le style l'est ; les exports ne portent que le cours."),
    "en": ("TAILORED COURSE - RECAP", "For", "used by", "Subject", "source", "Notions (in order)",
           "Prerequisites (tested first, catch-up page each)", "Goal and deadline", "none",
           "Starting point", "gaps", "mastered", "draft", "Learner", "interests", "goal", "inspiration", "humour",
           "Conditions", "cards on", "Style", "style", "skin", "layout", "Outputs", "To complete",
           "Privacy",
           "the intake is kept in your Atelier's database (claude.ai); the reading needs are not written there, "
           "only the style is; exports carry the course only."),
}


def recap(export, lang=None):
    """The recap of references/intake.md §4 from a Dossier export."""
    d = export.get("dossier", {})
    lang = lang or d.get("lang", "en")
    L = dict(zip(("title", "for", "used_by", "subject", "source", "notions", "prereqs", "goal", "none", "start",
                  "gaps", "mastered", "draft", "learner", "interests", "aim", "inspiration", "humour", "conditions",
                  "cards_on", "style_line", "style", "skin", "layout", "outputs", "todo", "privacy", "privacy_text"),
                 RECAP.get(lang, RECAP["en"])))
    unknown = intake()["unknown"].get(lang, "to complete")
    c = export.get("cadrage") or {}
    r, todo = c.get("reponses", {}), set(c.get("aCompleter", []))

    def a(qid):
        if qid in todo or not str(r.get(qid, "")).strip():
            return unknown
        return answer_text(qid, r[qid], lang)

    p = export.get("perimetre") or {}
    kept = [n for n in p.get("notions", []) if n.get("garder")]
    added = [x["titre"] for x in p.get("ajouts", []) if x["type"] == "notion"]
    notions = "; ".join(f"{i}. {t}" for i, t in enumerate([n["titre"] for n in kept] + added, 1)) or unknown
    pre = [x["titre"] for x in p.get("prerequis", []) if x.get("garder")]
    pre += [x["titre"] for x in p.get("ajouts", []) if x["type"] == "prerequis"]
    plan = export.get("plan") or {}
    style_line = unknown
    if plan.get("valeurs"):
        import styles
        named = styles.describe(plan["valeurs"], lang, plan.get("base"))
        v = plan["valeurs"]
        style_line = (f"{L['style']} {named['label']} ; {L['skin']} {v['skin']} ; {L['layout']} {named['profile']}"
                      + "".join(f", {k} {v[k]}" for k in named["changes"] if k != "skin"))
        if lang == "en":
            style_line = style_line.replace(" ; ", "; ")
    labels = {o["key"]: o["what"].get(lang, o["what"]["en"]) for o in intake()["outputs"]}
    outputs = ", ".join(labels.get(k, k) for k in plan.get("sorties", [])) or unknown
    sep = " ; " if lang == "fr" else "; "
    todo_names = ", ".join(sorted(todo)) or "-"
    lines = [
        L["title"],
        f"{L['for']} : {a('A3')}, {a('A2')}, {a('A4')}",
        f"{L['subject']} : {a('B2')} - {L['source']} : {a('B1')}"
        + "".join(f", {x['nom']}" for x in c.get("documents", []))
        + (f", {p['sourceProgramme']}" if p.get("sourceProgramme") else ""),
        f"{L['notions']} : {notions}",
        f"{L['prereqs']} : {'; '.join(pre) or unknown}",
        f"{L['goal']} : {a('C1')} - {r.get('C2') or L['none']} - {a('C3')}",
        f"{L['start']} : {L['gaps']} {a('D1')}{sep}{L['mastered']} {a('D3')}{sep}{L['draft']} {a('D2')}",
        f"{L['learner']} : {L['interests']} {a('E1')}{sep}{L['aim']} {a('E2')}{sep}{L['inspiration']} {a('E3')}{sep}{L['humour']} {a('E4')}",
        f"{L['conditions']} : {a('F1')}{sep}{a('F2')}{sep}{L['cards_on']} {a('F3')}",
        f"{L['style_line']} : {style_line}",
        f"{L['outputs']} : {outputs}",
        f"{L['todo']} : {todo_names}",
        f"{L['privacy']} : {L['privacy_text']}",
    ]
    if lang == "en":
        lines = [ln.replace(" : ", ": ", 1) for ln in lines]
    return "\n".join(lines)


OBJECTS = ("cours", "interro", "cartes")


def style_of(export, objet="cours"):
    """(values, base) of the style of one output: plan.objets[objet] when the user gave that output
    its own style in the Atelier, else the plan's style (plan.valeurs)."""
    if objet not in OBJECTS:
        raise DossierError(f"unknown output '{objet}'; admitted: {', '.join(OBJECTS)}")
    plan = export.get("plan") or {}
    own = (plan.get("objets") or {}).get(objet) if not plan.get("lie", True) else None
    if own and own.get("valeurs"):
        return own["valeurs"], own.get("base")
    if not plan.get("valeurs"):
        raise DossierError("the plan has no style yet: the user chooses it in the Atelier (Style)")
    return plan["valeurs"], plan.get("base")


def header(export, objet="cours"):
    """The header lines of course.md (objet cours) or of the mock-exam sources (objet interro) for the
    plan's style (skin, profile, the settings changed)."""
    import styles
    values, base = style_of(export, objet)
    return styles.header(values, base)


# ---- pack and unpack -----------------------------------------------------------------------------

def bundle(components):
    """{relative path: text, or {"b64": ...} for a binary file} of Components/, sorted, without the
    learner sheet and the rendered outputs. Returns (bundle, left out)."""
    root = pathlib.Path(components)
    if not root.is_dir():
        raise DossierError(f"not a folder: {root}")
    files, left = {}, []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if (p.name in NEVER_PACKED or p.suffix.lower() in SKIP_SUFFIXES or "__pycache__" in rel
                or any(part.startswith(".") for part in rel.split("/"))):
            left.append(rel)
            continue
        data = p.read_bytes()
        if p.suffix.lower() in TEXT_SUFFIXES:
            try:
                files[rel] = data.decode("utf-8")
                continue
            except UnicodeDecodeError:
                pass
        files[rel] = {"b64": base64.b64encode(data).decode("ascii")}
    if "course.md" not in files:
        raise DossierError("Components/ has no course.md")
    return files, left


def serialise(files):
    return json.dumps(files, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def split(text, limit=PART_BYTES):
    """Cut a text into parts of at most `limit` UTF-8 bytes, never inside a character."""
    parts, cur, size = [], [], 0
    for ch in text:
        n = len(ch.encode("utf-8"))
        if size + n > limit and cur:
            parts.append("".join(cur))
            cur, size = [], 0
        cur.append(ch)
        size += n
    if cur or not parts:
        parts.append("".join(cur))
    return parts


def course_subject(files):
    """The subject word of the delivery names (<YYMMDD>_<Subject>_Course.pdf), from the course title."""
    head = files["course.md"].partition("\n---\n")[0]
    meta = {k.strip(): v.strip() for k, v in (ln.split(":", 1) for ln in head.splitlines() if ":" in ln)}
    words = re.findall(r"[A-Za-z0-9]+", _ascii(meta.get("title", "Course")))
    return "".join(w[:1].upper() + w[1:] for w in words[:3])[:40] or "Course"


def _ascii(s):
    import unicodedata
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")


def pack(components, dossier_id, version, date, subject=None, note=""):
    """Returns (manifest_db, parts, bundle_text, left out). manifest_db: the manifest for the db
    transport (the parts go to dossiers/ID/composants/vN-iii); the file transport uses the same
    manifest with transport "fichier" and fichier "dossiers/ID/vN.json"."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,60}", dossier_id):
        raise DossierError(f"invalid Dossier id '{dossier_id}': lower-case letters, digits and hyphens")
    if not re.fullmatch(r"[0-9]{6}", date):
        raise DossierError(f"invalid date '{date}': YYMMDD")
    files, left = bundle(components)
    text = serialise(files)
    raw = text.encode("utf-8")
    parts = split(text)
    manifest = {"schema": "composants/1", "version": int(version), "transport": "db", "parties": len(parts),
                "sha256": hashlib.sha256(raw).hexdigest(), "octets": len(raw), "fichiers": sorted(files),
                "sujet": subject or course_subject(files), "date": date}
    if note:
        manifest["note"] = note
    problems = validate("composants", manifest)
    if problems:
        raise DossierError("; ".join(problems))
    return manifest, parts, text, left


def db_calls(dossier_id, version, manifest, parts, limit=CALL_BYTES):
    """The db_write calls, in order: the parts, grouped up to `limit` bytes per call, then the manifest
    last (the page waits for the manifest, so it never reads a half-written version)."""
    base = f"dossiers/{dossier_id}/composants/v{version}"
    calls, cur, size = [], [], 0
    for i, t in enumerate(parts):
        n = len(t.encode("utf-8"))
        if cur and size + n > limit:
            calls.append(cur)
            cur, size = [], 0
        cur.append({"op": "set", "path": f"{base}-{i:03d}", "data": {"i": i, "texte": t}})
        size += n
    if cur:
        calls.append(cur)
    calls.append([{"op": "set", "path": base, "data": manifest}])
    return calls


def join(manifest, parts):
    """The bundle back from its parts, checked against the manifest's hash."""
    text = "".join(parts)
    raw = text.encode("utf-8")
    if len(raw) != manifest["octets"] or hashlib.sha256(raw).hexdigest() != manifest["sha256"]:
        raise DossierError("the parts do not match the manifest (size or sha256): a version still being written?")
    return json.loads(text)


def unpack(files, out):
    """Write a bundle's files under `out`; refuses a path that leaves it."""
    out = pathlib.Path(out)
    for rel, v in files.items():
        if rel.startswith("/") or ".." in rel.split("/") or "\\" in rel:
            raise DossierError(f"unsafe path in bundle: {rel}")
        p = out / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(v, dict):
            p.write_bytes(base64.b64decode(v["b64"]))
        else:
            p.write_text(v, encoding="utf-8", newline="")  # the bytes as packed, on Windows too
    return sorted(files)


def apply_header(md_text, lines):
    """course.md with the style lines of `lines` in its header: each key replaced, or added before
    the closing `---`; the layout keys the lines leave out are removed (the style wins as a whole)."""
    head, sep, body = md_text.partition("\n---\n")
    if not sep:
        raise DossierError("course.md has no header (a block of `key: value` lines closed by ---)")
    keys = ("skin", "profile", "support", "size", "density", "writing")
    new = dict(ln.split(": ", 1) for ln in lines)
    kept = [ln for ln in head.splitlines() if ln.split(":", 1)[0].strip() not in keys]
    return "\n".join(kept + [f"{k}: {new[k]}" for k in keys if k in new]) + sep + body


def components_zip(files, prefix):
    """A reproducible zip of a bundle (entries sorted, dates 1980-01-01, mode 0644), as bytes."""
    import io
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in sorted(files):
            v = files[rel]
            data = base64.b64decode(v["b64"]) if isinstance(v, dict) else v.encode("utf-8")
            info = zipfile.ZipInfo(f"{prefix}/{rel}", (1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
    return buf.getvalue()


def single_zip(name, data):
    """One file in a reproducible zip (the deck: .apkg is not a file the Atelier may offer)."""
    import io
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
        info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
        info.external_attr = 0o100644 << 16
        z.writestr(info, data)
    return buf.getvalue()


# ---- self-test -----------------------------------------------------------------------------------

def autotest():
    import tempfile
    fails = []

    def ok(cond, what):
        if not cond:
            fails.append(what)

    for k in KINDS:
        schema(k)
    # intake.json covers every question id of references/intake.md, and only those.
    md = (SKILL / "references" / "intake.md").read_text(encoding="utf-8")
    ids_md = set(re.findall(r"^\| ([A-F][0-9]) \|", md, re.M))
    ids_json = set(questions())
    handled = {"B3", "B4", "B5", "F4", "F5", "F6"}  # B3 folded into B2; B4, B5 = Périmètre; F4, F5 = style; F6 = outputs
    ok(ids_md - handled <= ids_json, f"intake.json misses {sorted(ids_md - handled - ids_json)}")
    ok(ids_json <= ids_md, f"intake.json has ids not in intake.md: {sorted(ids_json - ids_md)}")
    for q in questions().values():
        if q.get("options"):
            keys = [o[0] for o in q["options"]]
            ok(q.get("default") in keys + ["auto"], f"{q['id']}: default {q.get('default')}")
            ok(all(set(o[1]) == {"fr", "en"} for o in q["options"]), f"{q['id']}: fr and en labels")
    ok(not questions()["D4"].get("stored", True), "D4 is never stored")
    # Documents.
    good = {
        "dossier": {"schema": "dossier/1", "titre": "Fractions, 4e", "lang": "fr", "statut": "cadrage"},
        "cadrage": {"schema": "cadrage/1", "reponses": {"A2": "12-15", "B2": "maths"},
                    "aCompleter": ["E2"], "valide": False},
        "perimetre": {"schema": "perimetre/1", "valide": True,
                      "notions": [{"id": "N1", "titre": "Additionner", "source": "BO 2020, cycle 4", "garder": True},
                                  {"id": "N2", "titre": "Comparer", "source": "BO 2020", "garder": False}],
                      "prerequis": [{"id": "P1", "titre": "Multiples", "notion": "N1", "source": "CM2", "garder": True}],
                      "ajouts": [{"type": "notion", "titre": "Simplifier"}]},
        "plan": {"schema": "plan/1", "valeurs": {"skin": "basic", "support": "paper", "size": "12",
                                                  "density": "standard", "writing": "normal"},
                 "base": "classique", "sorties": ["course", "deck", "mock-exam"], "confirme": True},
    }
    for k, d in good.items():
        ok(validate(k, d) == [], f"valid {k}: {validate(k, d)}")
    bad = [("cadrage", dict(good["cadrage"], reponses={"D4": "struggling"})),
           ("cadrage", dict(good["cadrage"], extra=1)),
           ("dossier", dict(good["dossier"], statut="done")),
           ("plan", dict(good["plan"], valeurs=dict(good["plan"]["valeurs"], size="11"))),
           ("perimetre", dict(good["perimetre"], notions=[{"id": "X", "titre": "t", "source": "", "garder": True}]))]
    for k, d in bad:
        ok(validate(k, d) != [], f"invalid {k} accepted: {d}")
    T = "2026-12-15T20:00:00.000000Z"
    # Exchanges: a question with its answer, a message, and what is refused.
    q = exchange("261215-abcde", "Garder 9 cours ?", ["neuf|9 cours|Un par partie", "cinq|5 cours"], "neuf", "Suit le manuel",
                 at="2026-12-15T20:00:00.000000Z")
    ok(q["path"] == "dossiers/261215-abcde/echanges/20261215200000000000-q", f"question path {q['path']}")
    ok(validate("echange", dict(q["data"], reponse="cinq", reponduLe="2026-12-15T20:01:00Z", envoi="envoyee")) == [],
       "an answered question is valid")
    ok(exchange("x", "30 h ne suffisent pas.", at=T)["data"]["type"] == "message", "a message")
    for bad_call in (lambda: exchange("x", "q", ["a|A", "b|B"], "z", at=T), lambda: exchange("x", "q", ["a|A"], "a", at=T),
                     lambda: exchange("x", "q", ["A B|x", "b|B"], "b", at=T), lambda: exchange("x", "no time")):
        try:
            bad_call()
            fails.append("an invalid question was accepted")
        except DossierError:
            pass
    # Recap and header.
    for lang in ("fr", "en"):
        text = recap({**good, "dossier": dict(good["dossier"], lang=lang)}, lang)
        ok("Simplifier" in text and "Comparer" not in text and "Multiples" in text, f"recap {lang} scope")
        ok(("Personnalisé, d'après Standard" if lang == "fr" else "Custom, after Standard") in text, f"recap {lang} style")
        ok(len(text.splitlines()) == 13, f"recap {lang}: {len(text.splitlines())} lines")
    with_doc = dict(good, cadrage=dict(good["cadrage"], documents=[{"id": "a1", "nom": "chapitre-3.pdf",
                                                                       "type": "application/pdf", "taille": 1200}]))
    ok(validate("cadrage", with_doc["cadrage"]) == [], "cadrage with a dropped document")
    ok("chapitre-3.pdf" in recap(with_doc, "fr"), "recap names the dropped document")
    ok(validate("cadrage", dict(good["cadrage"], documents=[{"nom": "x.pdf"}])) != [], "a document needs its id")
    ok(header(good) == ["skin: basic", "profile: pupil", "size: 12"], f"header {header(good)}")
    try:
        header({"dossier": good["dossier"]})
        fails.append("header without a plan")
    except DossierError:
        pass
    md_in = "title: T\nskin: clean\nsize: 14\nlang: fr\n---\n# One\ntext\n"
    own = dict(good, plan=dict(good["plan"], lie=False, objets={"interro": {"valeurs": dict(good["plan"]["valeurs"], skin="encre", size="10"), "base": "nb-condense"}}))
    ok(header(own, "interro")[0] == "skin: encre" and header(own) == header(good), "header per output")
    ok(header(dict(own, plan=dict(own["plan"], lie=True)), "interro") == header(good), "linked outputs share the style")
    ok(style_of(own, "cartes")[0] == good["plan"]["valeurs"], "an output without its own style takes the plan's")
    out = apply_header(md_in, header(good))
    ok(out.startswith("title: T\nlang: fr\nskin: basic\nprofile: pupil\nsize: 12\n---\n"), "apply_header")
    # Split never cuts a character, and joins back.
    t = "é" * 50 + "x" * 10 + "😀" * 7
    ps = split(t, 13)
    ok("".join(ps) == t and all(len(p.encode()) <= 13 for p in ps), "split")
    # Pack / unpack round trip on the DDD example (the learner sheet stays out).
    comp = SKILL / "examples" / "ddd-en" / "Components"
    if comp.is_dir():
        manifest, parts, text, left = pack(comp, "ddd-sam", 1, "261212")
        ok("learner.md" in left and "learner.md" not in manifest["fichiers"], "learner.md left out")
        ok(manifest["sujet"] == "StrategicDomainDriven", f"subject {manifest['sujet']}")
        ok(all(len(p.encode("utf-8")) <= PART_BYTES for p in parts), "part size")
        calls = db_calls("ddd-sam", 1, manifest, parts)
        ok(calls[-1][0]["path"] == "dossiers/ddd-sam/composants/v1" and len(calls[-1]) == 1, "manifest last")
        ok(all(sum(len(o["data"]["texte"].encode()) for o in c) <= CALL_BYTES for c in calls[:-1]), "call size")
        for c in calls[:-1]:
            for o in c:
                ok(validate("partie", o["data"]) == [], "part schema")
        files = join(manifest, [o["data"]["texte"] for c in calls[:-1] for o in c])
        with tempfile.TemporaryDirectory() as tmp:
            unpack(files, tmp)
            for rel in manifest["fichiers"]:
                ok((pathlib.Path(tmp) / rel).read_bytes() == (comp / rel).read_bytes(), f"round trip {rel}")
        try:
            join(manifest, [o["data"]["texte"] for o in calls[0]][:-1] if len(calls[0]) > 1 else ["x"])
            fails.append("join accepted a truncated bundle")
        except DossierError:
            pass
        z1, z2 = components_zip(files, "Components"), components_zip(files, "Components")
        ok(z1 == z2 and len(z1) > 1000, "components zip reproducible")
        ok(pack(comp, "ddd-sam", 1, "261212")[2] == text, "pack is deterministic")
    for evil in ({"../x": "a"}, {"/etc/x": "a"}):
        try:
            with tempfile.TemporaryDirectory() as tmp:
                unpack(evil, tmp)
            fails.append(f"unpack accepted {evil}")
        except DossierError:
            pass
    for bad_id in ("Bad Id", "", "x" * 70):
        try:
            pack(comp, bad_id, 1, "261212")
            fails.append(f"pack accepted id {bad_id!r}")
        except DossierError:
            pass
    ok(set(TURN) == set(STATUSES) == set(schema("dossier")["properties"]["statut"]["enum"]), "statuses")
    # steps: one list for the page, the journal schema and the conversation
    keys = [st["key"] for g in steps()["groups"] for st in g["steps"]]
    ok(len(keys) == len(set(keys)) and keys == schema("journal")["properties"]["etape"]["enum"], "steps = journal enum")
    ok(all(st["nature"] in steps()["natures"] and st["where"] in ("conv", "page")
           for g in steps()["groups"] for st in g["steps"]), "step natures")
    # Each round is started by a command; « réponse donnée » (an answer to a question) starts none.
    ok({g["startedBy"] for g in steps()["groups"]} - {None} == set(steps()["commands"]) - {"reponse"},
       "rounds started by commands")
    ok(announce("red", "fr") == "[IA] Rédaction" and announce("sym", "en") == "[Calculation] Checking the calculations",
       f"announce {announce('red', 'fr')}")
    ev = event("261212-ddd", "sym", "42 calculs refaits", "fait", 2, "2026-12-13T15:02:03.000004Z")
    ok(ev["path"] == "dossiers/261212-ddd/journal/20261213150203000004-sym" and not validate("journal", ev["data"]), f"event {ev}")
    try:
        event("261212-ddd", "zzz", "x")
        fails.append("event accepted an unknown step")
    except DossierError:
        pass
    if fails:
        print("autotest: FAILED\n  " + "\n  ".join(fails))
        return 1
    print(f"autotest: ok ({len(KINDS)} schemas, {len(ids_json)} questions, pack round trip, {len(keys)} steps)")
    return 0


# ---- command line --------------------------------------------------------------------------------

def _load_json(path):
    try:
        return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise DossierError(f"cannot read {path}: {e}")


def main():
    import datetime

    def utc_now():
        return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = sys.argv[1:]
    try:
        if a == ["--autotest"]:
            return autotest()
        if a[:1] == ["validate"] and len(a) == 3:
            problems = validate(a[1], _load_json(a[2]))
            print("\n".join(problems) if problems else f"valid {a[1]}")
            return 1 if problems else 0
        if a[:1] == ["recap"] and len(a) in (2, 4):
            lang = a[3] if len(a) == 4 and a[2] == "--lang" else None
            print(recap(_load_json(a[1]), lang))
            return 0
        if a[:1] == ["steps"]:
            lang = a[a.index("--lang") + 1] if "--lang" in a else "en"
            for g in steps()["groups"]:
                print(g["title"].get(lang, g["title"]["en"]))
                for st in g["steps"]:
                    print(f"  {st['key']}  {announce(st['key'], lang)}: {st['what'].get(lang, st['what']['en'])}")
            return 0
        if a[:1] == ["event"] and len(a) >= 4:
            opts = dict(zip(a[4::2], a[5::2]))
            print(json.dumps([event(a[1], a[2], a[3], opts.get("--etat", "en-cours"), opts.get("--tour"), utc_now())], ensure_ascii=False))
            return 0
        if a[:1] in (["question"], ["message"]) and len(a) >= 3:
            rest, options, opts = a[3:], [], {}
            while rest:
                k, v, rest = rest[0], rest[1] if len(rest) > 1 else "", rest[2:]
                (options.append(v) if k == "--option" else opts.__setitem__(k, v))
            if a[0] == "question" and not options:
                raise DossierError("a question needs 2 to 4 --option cle|libellé|conséquence")
            print(json.dumps([exchange(a[1], a[2], options or None, opts.get("--recommande"), opts.get("--raison"), utc_now())],
                             ensure_ascii=False))
            return 0
        if a[:1] == ["header"] and len(a) in (2, 4) and (len(a) == 2 or a[2] == "--objet"):
            print("\n".join(header(_load_json(a[1]), a[3] if len(a) == 4 else "cours")))
            return 0
        if a[:1] == ["skin"] and len(a) == 4 and a[2] == "--objet":
            print(style_of(_load_json(a[1]), a[3])[0]["skin"])
            return 0
        if a[:1] == ["pack"] and len(a) >= 4:
            opts = dict(zip(a[4::2], a[5::2]))
            out = pathlib.Path(opts.get("--out", "dossier-out"))
            date = opts.get("--date") or __import__("time").strftime("%y%m%d")
            manifest, parts, text, left = pack(a[1], a[2], int(a[3]), date, opts.get("--subject"), opts.get("--note", ""))
            out.mkdir(parents=True, exist_ok=True)
            calls = db_calls(a[2], int(a[3]), manifest, parts)
            for i, c in enumerate(calls, 1):
                (out / f"ops-{i:02d}.json").write_text(json.dumps(c, ensure_ascii=False), encoding="utf-8")
            (out / f"v{a[3]}.json").write_text(text, encoding="utf-8")
            file_manifest = dict(manifest, transport="fichier", fichier=f"dossiers/{a[2]}/v{a[3]}.json")
            file_manifest.pop("parties")
            (out / "manifest-fichier.json").write_text(json.dumps(file_manifest, ensure_ascii=False), encoding="utf-8")
            print(f"packed {len(manifest['fichiers'])} files, {manifest['octets']} bytes, {len(parts)} part(s)")
            print(f"db transport: send {out}/ops-01.json ... ops-{len(calls):02d}.json in order, one db_write each "
                  "(the last one is the manifest)")
            print(f"file transport: publish {out}/v{a[3]}.json as dossiers/{a[2]}/v{a[3]}.json, then db_write "
                  f"{out}/manifest-fichier.json at dossiers/{a[2]}/composants/v{a[3]}")
            if left:
                print("left out: " + ", ".join(left))
            return 0
        if a[:1] == ["unpack"] and len(a) == 3:
            names = unpack(_load_json(a[1]), a[2])
            print(f"wrote {len(names)} files to {a[2]}")
            return 0
    except DossierError as e:
        print(f"error: {e}")
        return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
