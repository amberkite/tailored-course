#!/usr/bin/env python3
"""test_workshop_page.py - the Atelier page itself (atelier.js), in a real browser, on a mock runtime.

test_workshop.py checks the engine; this script checks what the user does in the page. It assembles
the page from the sources (no engine, no build), serves it locally, replaces the claude.ai runtime by
a small mock (an in-memory db and an `assets` store) and runs the scenarios validated on 2026-12-15:

  1. Given the step "Avez-vous un document de cours ?" opened by an editor, when they drop a PDF,
     then the page shows its name and size, and the Dossier keeps its reference
     (cadrage.documents, valid against schemas/cadrage.schema.json); B1 becomes "yes".
  2. Given the drop zone, when the platform refuses the type, then the page shows the platform's
     message as it is and does not retry (one upload call).
  +  Without the assets capability, the page shows no drop zone and says why (and where to drop it).
  +  "Supprimer" removes the reference and deletes the file.

Usage:
    python3 scripts/test_workshop_page.py              run the scenarios (needs Playwright + Chromium)
    python3 scripts/test_workshop_page.py --autotest   same: this test needs no build and no network

Exit codes: 0 every scenario passes, 1 a scenario failed, 2 usage error.
"""
import functools
import http.server
import json
import pathlib
import shutil
import sys
import tempfile
import threading

REPO = pathlib.Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "flow-tailored-course"
sys.path.insert(0, str(SKILL / "scripts"))
sys.path.insert(0, str(REPO / "scripts"))

DOSSIER = "261215-essai"
REFUSED = "Ce type de fichier n'est pas accepté ici."

MOCK = """
(() => {
  const store = window.__store = {}, listeners = [];
  window.__calls = { upload: 0, delete: [] };
  const clone = v => v === undefined ? undefined : JSON.parse(JSON.stringify(v));
  const snap = p => { const v = store[p]; return { id: p.split('/').pop(), exists: v !== undefined, data: () => clone(v),
                                                    metadata: { fromCache: false, hasPendingWrites: false } }; };
  const fire = l => {
    if (l.kind === 'doc') return l.cb(snap(l.path));
    const pre = l.path + '/';
    l.cb({ docs: Object.keys(store).filter(k => k.startsWith(pre) && !k.slice(pre.length).includes('/')).map(snap),
           metadata: { fromCache: false } });
  };
  const notify = () => setTimeout(() => listeners.slice().forEach(fire), 0);
  const listen = (kind, path, cb) => { const l = { kind, path, cb }; listeners.push(l); setTimeout(() => fire(l), 0);
                                       return () => { const i = listeners.indexOf(l); if (i >= 0) listeners.splice(i, 1); }; };
  const db = {
    doc: p => ({ set: async d => { store[p] = clone(d); notify(); },
                 update: async d => { store[p] = { ...(store[p] || {}), ...clone(d) }; notify(); },
                 onSnapshot: (cb) => listen('doc', p, cb) }),
    collection: p => ({ onSnapshot: (cb) => listen('col', p, cb) }),
  };
  let n = 0;
  const assets = {
    upload: async blob => {
      window.__calls.upload++;
      if (blob.type === 'application/x-msdownload') { const e = new Error(%(refused)s); e.code = 'unsupported_type'; throw e; }
      n++; return { id: 'as_' + n, url: '/_blob/as_' + n, sizeBytes: blob.size, contentType: blob.type };
    },
    delete: async id => { window.__calls.delete.push(id); },
    list: async () => [],
  };
  const caps = { db, assets, downloads: null, comments: null };
  if (location.search.includes('noassets')) caps.assets = null;
  store['dossiers/%(dossier)s'] = { schema: 'dossier/1', titre: 'Essai', lang: 'fr', statut: 'cadrage', version: 0,
                                    maj: '2026-12-15T10:00:00Z', par: 'page' };
  window.claude = { use: async name => caps[name] ?? null };
})();
""" % {"refused": json.dumps(REFUSED), "dossier": DOSSIER}


def assemble(d):
    """The page, from the sources: what build_workshop.py puts next to index.html, minus the engine's files."""
    import build_workshop
    for n in build_workshop.PAGE:
        shutil.copy(SKILL / "workshop" / n, d / n)
    for n in ("intake.json", "steps.json"):
        shutil.copy(SKILL / "templates" / n, d / n)
    styles = build_workshop.styles_json()
    (d / "styles.json").write_bytes(styles if isinstance(styles, bytes) else json.dumps(styles).encode("utf-8"))


def b1_step():
    intake = json.loads((SKILL / "templates" / "intake.json").read_text(encoding="utf-8"))
    return next(i for i, s in enumerate(intake["steps"]) if any(q["id"] == "B1" for q in s["questions"]))


class _Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def guess_type(self, path):
        return "text/javascript" if str(path).endswith((".js", ".mjs")) else super().guess_type(path)


def to_b1(page, origin, query=""):
    page.goto(origin + "/index.html" + query + "#cadrage")
    page.wait_for_selector("#wmain .qq", timeout=15000)
    for _ in range(b1_step()):
        page.locator("#wmain .wnav .btn:not(.sec)").click()
    page.wait_for_selector("#wmain fieldset:has(input[name=B1])", timeout=5000)


def run():
    from playwright.sync_api import sync_playwright
    from test_workshop import launch
    import dossier
    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp)
        assemble(d)
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Handler, directory=str(d)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        origin = f"http://127.0.0.1:{server.server_address[1]}"
        errors = []
        try:
            with sync_playwright() as p:
                browser = launch(p)
                page = browser.new_page()
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.add_init_script(MOCK)
                to_b1(page, origin)
                # 1: drop a PDF
                if not page.locator("[data-dropzone]").count():
                    bad.append("scenario 1: no drop zone at the step of B1")
                else:
                    page.set_input_files("#f-doc", files=[{"name": "chapitre-3.pdf", "mimeType": "application/pdf",
                                                           "buffer": b"%PDF-1.7\n" + b"x" * 3000}])
                    page.wait_for_selector(".docs li", timeout=5000)
                    item = page.locator(".docs li").first.inner_text()
                    if "chapitre-3.pdf" not in item or "Ko" not in item:
                        bad.append(f"scenario 1: the list shows {item!r}")
                    page.wait_for_function(f"(window.__store['dossiers/{DOSSIER}/cadrage/courant'] || {{}}).documents", timeout=5000)
                    c = page.evaluate(f"window.__store['dossiers/{DOSSIER}/cadrage/courant']")
                    docs = c.get("documents") or []
                    if [x["nom"] for x in docs] != ["chapitre-3.pdf"] or docs[0]["type"] != "application/pdf":
                        bad.append(f"scenario 1: cadrage.documents is {docs}")
                    if c["reponses"].get("B1") != "yes":
                        bad.append(f"scenario 1: B1 is {c['reponses'].get('B1')!r}, want 'yes'")
                    problems = dossier.validate("cadrage", c)
                    if problems:
                        bad.append(f"scenario 1: the cadrage is not valid: {problems}")
                    # 2: a refused type
                    before = page.evaluate("window.__calls.upload")
                    page.set_input_files("#f-doc", files=[{"name": "outil.exe", "mimeType": "application/x-msdownload",
                                                           "buffer": b"MZ"}])
                    page.wait_for_function("document.querySelector('.drop-msg')?.textContent.length > 0 && "
                                           "!document.querySelector('.drop-msg').textContent.startsWith('Envoi')", timeout=5000)
                    page.wait_for_timeout(300)
                    msg = page.locator(".drop-msg").inner_text()
                    calls = page.evaluate("window.__calls.upload") - before
                    if msg != REFUSED:
                        bad.append(f"scenario 2: the message is {msg!r}, want the platform's {REFUSED!r}")
                    if calls != 1:
                        bad.append(f"scenario 2: {calls} upload calls for one refused file, want 1")
                    # a Word file: said before any upload, with the way out
                    before = page.evaluate("window.__calls.upload")
                    page.set_input_files("#f-doc", files=[{"name": "cours.docx", "mimeType":
                        "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "buffer": b"PK"}])
                    page.wait_for_timeout(300)
                    msg = page.locator(".drop-msg").inner_text()
                    if "PDF" not in msg or "cours.docx" not in msg or page.evaluate("window.__calls.upload") != before:
                        bad.append(f"word file: message {msg!r}, {page.evaluate('window.__calls.upload') - before} upload calls")
                    # delete
                    page.locator("[data-undoc]").first.click()
                    page.wait_for_function("!document.querySelector('.docs li')", timeout=5000)
                    page.wait_for_timeout(800)
                    c = page.evaluate(f"window.__store['dossiers/{DOSSIER}/cadrage/courant']")
                    if c.get("documents") or page.evaluate("window.__calls.delete") != ["as_1"]:
                        bad.append(f"delete: documents {c.get('documents')}, deleted {page.evaluate('window.__calls.delete')}")
                # without assets
                page2 = browser.new_page()
                page2.add_init_script(MOCK)
                to_b1(page2, origin, "?noassets")
                if page2.locator("[data-dropzone]").count():
                    bad.append("without the assets capability, the page still shows a drop zone")
                if "pas disponible" not in page2.locator(".drop-off").inner_text():
                    bad.append("without the assets capability, the page does not say why there is no drop zone")
                browser.close()
        finally:
            server.shutdown()
    bad += [f"page error: {e}" for e in errors]
    if bad:
        print("PAGE TEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print("page: ok (drop a PDF, refused type shown as is and not retried, delete, no zone without assets)")
    return 0


def main(argv):
    if argv not in ([], ["--autotest"]):
        print(__doc__)
        return 2
    return run()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
