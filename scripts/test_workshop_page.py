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
  3. A .docx is converted to Markdown in the page (mammoth.js) and only the Markdown is uploaded; the
     page names the original file and warns that Word equations are lost. Other Office files are
     stopped before any upload, with the way out (PDF, or the conversation).
  +  "Supprimer" removes the reference and deletes the file.
  Feedback loop (Suivi, validated 2026-12-15): the receipt "reçue par l'agent à HH:MM", the current
  step with its animation (none when less motion is asked) and elapsed time, each step done with its
  real result, and after 10 minutes without news a sentence to copy.
  Questions (validated 2026-12-15): the agent's question shows as a card with buttons (Suivi and the
  Cadrage zone, the turn says "À vous"); a click writes the answer in the Dossier and sends the
  command "réponse donnée", or shows the words to copy; questions, answers and messages are listed.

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
      if (blob.type.startsWith('text/')) window.__lastText = await blob.text();
      n++; return { id: 'as_' + n, url: '/_blob/as_' + n, sizeBytes: blob.size, contentType: blob.type };
    },
    delete: async id => { window.__calls.delete.push(id); },
    list: async () => [],
  };
  const caps = { db, assets, downloads: null, comments: null };
  if (location.search.includes('noassets')) caps.assets = null;
  if (location.search.includes('comments')) caps.comments = { canSendToClaude: async () => 'available',
    anchorFor: async () => ({}), sendToClaude: async m => { (window.__sentToClaude ||= []).push(m.text); return { threadId: 't1' }; } };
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
    (d / "vendor").mkdir()
    cache = pathlib.Path(tempfile.gettempdir()) / "tc-atelier-cache"
    for k, v in build_workshop.mammoth_files(build_workshop.fetch(*build_workshop.MAMMOTH, cache)).items():
        (d / "vendor" / k).write_bytes(v)
    styles = build_workshop.styles_json()
    (d / "styles.json").write_bytes(styles if isinstance(styles, bytes) else json.dumps(styles).encode("utf-8"))


def sample_docx():
    """A minimal .docx (no library): two chapters, one Word equation (OMML) in the first."""
    import io
    import zipfile
    w = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    m = "http://schemas.openxmlformats.org/officeDocument/2006/math"
    para = lambda x: f"<w:p><w:r><w:t>{x}</w:t></w:r></w:p>"
    body = (para("Chapitre 1 : Équations")
            + f'<w:p><w:r><w:t xml:space="preserve">Formule : </w:t></w:r><m:oMath><m:r><m:t>x=2</m:t></m:r></m:oMath></w:p>'
            + '<w:p><w:r><w:drawing><wp:inline xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing">'
              '<wp:docPr id="1" name="logo" descr="logo"/><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
              '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
              '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:blipFill>'
              '<a:blip xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" r:embed="rImg"/>'
              '</pic:blipFill></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
            + para("Chapitre 2 : Parabole") + para("Le sommet."))
    files = {
        "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'
            '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>',
        "_rels/.rels": '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>',
        "word/_rels/document.xml.rels": '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rImg" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/logo.png"/></Relationships>',
        "word/media/logo.png": "PNG",
        "word/document.xml": f'<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="{w}" xmlns:m="{m}"><w:body>{body}</w:body></w:document>',
    }
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for n, x in files.items():
            z.writestr(n, x.encode("utf-8"))
    return buf.getvalue()


def b1_step():
    intake = json.loads((SKILL / "templates" / "intake.json").read_text(encoding="utf-8"))
    return next(i for i, s in enumerate(intake["steps"]) if any(q["id"] == "B1" for q in s["questions"]))


class _Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def guess_type(self, path):
        return "text/javascript" if str(path).endswith((".js", ".mjs")) else super().guess_type(path)


def seed_suivi(minutes_ago):
    """The agent's round 1 under way: command sent, a step done, a step started (or an error)."""
    return """(() => {
  const t = m => new Date(Date.now() - m * 60000).toISOString(), D = 'dossiers/%(d)s';
  const s = window.__store, ago = %(m)d;
  s[D] = { ...s[D], statut: 'cadrage-valide', commande: { envoi: 'envoyee', le: t(ago + 3), texte: 'x' } };
  s[D + '/journal/1-not'] = { schema: 'journal/1', etape: 'not', etat: 'en-cours', detail: 'Lecture', a: t(ago + 2), tour: 1 };
  s[D + '/journal/2-not'] = { schema: 'journal/1', etape: 'not', etat: 'fait', detail: '6 notions proposées', a: t(ago + 1), tour: 1 };
  s[D + '/journal/3-pre'] = { schema: 'journal/1', etape: 'pre', etat: 'en-cours', detail: 'Prérequis de N1', a: t(ago), tour: 1 };
})();""" % {"d": DOSSIER, "m": minutes_ago}


def suivi_checks(browser, origin):
    """Scenarios of the feedback loop (validated 2026-12-15): receipt, current step, results, silence."""
    bad = []
    page = browser.new_page()
    page.add_init_script(MOCK)
    page.add_init_script(seed_suivi(1))
    page.goto(origin + "/index.html#suivi")
    page.wait_for_function("document.querySelector('#svnow')?.textContent.includes('Prérequis')", timeout=15000)
    now = page.locator("#svnow").inner_text()
    for want, what in (("reçue par l’agent à", "1: no receipt"), ("étape en cours depuis", "2: no elapsed time"),
                       ("6 notions proposées", "3: the done step's result is missing")):
        if want not in now:
            bad.append(f"feedback {what} in {now!r}")
    t1 = page.locator("#svnow [data-since]").inner_text()
    page.wait_for_timeout(1300)
    if page.locator("#svnow [data-since]").inner_text() == t1:
        bad.append(f"feedback 2: the step clock does not move ({t1!r})")
    if not page.locator("#svnow .pulse").count():
        bad.append("feedback 2: no animation on the current step")
    page.emulate_media(reduced_motion="reduce")
    anim = page.evaluate("getComputedStyle(document.querySelector('#svnow .pulse')).animationName")
    if anim != "none":
        bad.append(f"feedback 2: the animation runs ({anim}) when less motion is asked")
    page.close()
    page = browser.new_page()
    page.add_init_script(MOCK)
    page.add_init_script(seed_suivi(15))
    page.goto(origin + "/index.html#suivi")
    page.wait_for_function("document.querySelector('#svnow')?.textContent.includes('Pas de nouvelle')", timeout=15000)
    if not page.locator("#svnow [data-copy]").count():
        bad.append("feedback 4: after 10 minutes, no sentence to copy")
    page.close()
    return bad


def seed_question():
    """Round 1 done: the agent asks a question and leaves a message (the user's turn, statut perimetre)."""
    return """(() => {
  const D = 'dossiers/%(d)s', s = window.__store;
  s[D] = { ...s[D], statut: 'perimetre' };
  s[D + '/echanges/1-m'] = { schema: 'echange/1', type: 'message', texte: '30 h ne suffisent pas pour 9 cours.', a: '2026-12-15T20:00:00Z' };
  s[D + '/echanges/2-q'] = { schema: 'echange/1', type: 'question', texte: 'Garder 9 cours ?', a: '2026-12-15T20:01:00Z',
    options: [{ cle: 'neuf', libelle: '9 cours', consequence: 'Un par partie' }, { cle: 'cinq', libelle: '5 cours' }],
    recommande: 'neuf', raison: 'Suit le manuel' };
})();""" % {"d": DOSSIER}


def question_checks(browser, origin):
    """Scenarios of the agent's questions in the page (validated 2026-12-15)."""
    import dossier
    bad = []
    for query, sent in (("?comments", True), ("", False)):
        page = browser.new_page()
        page.add_init_script(MOCK)
        page.add_init_script(seed_question())
        page.goto(origin + "/index.html" + query + "#suivi")
        page.wait_for_selector("#svnow .qcard .qopt", timeout=15000)
        page.wait_for_selector("#qmodal:not([hidden]) .qopt", timeout=5000)
        page.locator("#qmodal [data-qlater]").click()
        # 1: a card with buttons, the recommended one marked; the turn says « À vous »
        if page.locator("#svnow .qopt").count() != 2 or "(recommandé)" not in page.locator("#svnow .qopt.rec").inner_text():
            bad.append("question 1: the card does not show 2 options with the recommended one")
        if page.locator("#svturn").inner_text() != "À vous":
            bad.append(f"question 1: the turn is {page.locator('#svturn').inner_text()!r}")
        page.goto(origin + "/index.html" + query + "#cadrage")
        page.wait_for_selector("#wmain .qcard .qopt", timeout=15000)
        # 4: the message and the question are listed in Échanges
        page.goto(origin + "/index.html" + query + "#suivi")
        page.wait_for_selector("#svnow .qcard .qopt", timeout=15000)
        ex = page.locator("#svechanges").inner_text()
        if "30 h ne suffisent pas" not in ex or "Garder 9 cours ?" not in ex:
            bad.append(f"question 4: the exchanges list is {ex!r}")
        # 2: the answer is written, the command sent (or the words to copy: 5)
        page.locator("#svnow .qopt").nth(1).click()
        page.wait_for_function(f"(window.__store['dossiers/{DOSSIER}/echanges/2-q'] || {{}}).envoi", timeout=5000)
        doc = page.evaluate(f"window.__store['dossiers/{DOSSIER}/echanges/2-q']")
        if doc.get("reponse") != "cinq" or not doc.get("reponduLe"):
            bad.append(f"question 2: the answer stored is {doc}")
        if dossier.validate("echange", doc):
            bad.append(f"question 2: the answered question is not valid: {dossier.validate('echange', doc)}")
        texts = page.evaluate("window.__sentToClaude || []")
        if sent and (doc.get("envoi") != "envoyee" or not texts or not texts[0].startswith("réponse donnée : Dossier")):
            bad.append(f"question 2: envoi {doc.get('envoi')}, sent {texts}")
        page.wait_for_timeout(300)
        ex = page.locator("#svechanges").inner_text()
        if "5 cours" not in ex:
            bad.append(f"question 2: the exchanges list does not show the answer: {ex!r}")
        if not sent:
            if doc.get("envoi") != "a-copier" or not page.locator("[data-copy='réponse donnée']").count():
                bad.append(f"question 5: without commands, envoi {doc.get('envoi')} and no words to copy")
        page.close()
    return bad


def outputs_checks(browser, origin):
    """Outputs chosen in Cadrage (2026-12-15) and the maintainer's comments of 2026-12-16 (lot 1)."""
    bad = []
    page = browser.new_page()
    page.add_init_script(MOCK)
    page.goto(origin + "/index.html#cadrage")
    page.wait_for_selector("#wmain .qq", timeout=15000)
    n = len(json.loads((SKILL / "templates" / "intake.json").read_text(encoding="utf-8"))["steps"])
    # tabs, in order, with no number
    tabs = [" ".join(t.split()) for t in page.locator("#tabs a").all_inner_texts()]
    if tabs != ["Méthode", "Sujet et sorties", "Génération", "Mise en forme", "PDF et fichiers"]:
        bad.append(f"tabs: {tabs}")
    if page.locator("#ro").count():
        bad.append("read-only note on a course still in cadrage")
    seen = set()
    for _ in range(n):
        seen |= set(page.evaluate("[...document.querySelectorAll('#wmain input[name]')].map(i => i.name)"))
        page.locator("#wmain .wnav .btn:not(.sec)").click()
    for q in ("E3", "F2", "F3"):
        if q in seen:
            bad.append(f"16/12: {q} is still asked in the questions")
    # the outputs step: 7 outputs, the 3 minimum ones ticked, written to the plan
    page.wait_for_selector("#wmain #wuses", timeout=5000)
    if "Ce que l’apprenant aura en main" not in page.locator("#wmain h2").inner_text():
        bad.append("outputs 1: the step after the questions is not « Ce que l’apprenant aura en main »")
    ticked = page.evaluate("[...document.querySelectorAll('#wuses input:checked')].map(i => i.dataset.out)")
    if page.locator("#wuses input[data-out]").count() != 7 or ticked != ["course", "deck", "mock-exam"]:
        bad.append(f"outputs 1: ticked {ticked}")
    # F3 sits under the cards: shown with the deck, gone without it
    if not page.locator("#wmain input[name=F3]").count():
        bad.append("16/12: « Où réviser les cartes » is not under the outputs when the cards are chosen")
    page.locator("#wuses input[data-out=deck]").uncheck()
    page.wait_for_timeout(200)
    if page.locator("#wmain input[name=F3]").count():
        bad.append("16/12: « Où réviser les cartes » stays without the cards")
    page.locator("#wuses input[data-out=practice]").check()
    page.wait_for_function(f"(window.__store['dossiers/{DOSSIER}/plan/courant'] || {{}}).sorties?.includes('practice')", timeout=5000)
    # no check page: « Valider » is on this step, and never waits for a style
    if [" ".join(t.split()) for t in page.locator("#wsteps button").all_inner_texts() if "Vérifier" in t]:
        bad.append("16/12: the « Vérifier et valider » step is still there")
    if not page.locator("#validate").is_enabled():
        bad.append("sequence: « Valider » is not active with outputs chosen")
    # no output, no validation
    for k in page.evaluate("[...document.querySelectorAll('#wuses input:checked')].map(i => i.dataset.out)"):
        page.locator(f"#wuses input[data-out={k}]").uncheck()
    page.wait_for_timeout(200)
    if page.locator("#validate").is_enabled():
        bad.append("outputs 3: « Valider » is active with no output")
    if not page.locator("#gate").count():
        bad.append("outputs 3: no message when no output is ticked")
    # F2 is in the layout zone, stored in the plan
    page.goto(origin + "/index.html#style")
    page.wait_for_selector("#support input[name=support]", timeout=15000)
    page.locator("#support input[value=screen]").check()
    page.wait_for_function(f"(window.__store['dossiers/{DOSSIER}/plan/courant'] || {{}}).lecture === 'screen'", timeout=5000)
    if page.locator(".ssave").is_visible() or page.locator("#mine").is_visible():
        bad.append("16/12: saving a style is still offered")
    page.close()
    # 4: after validation, Fichiers shows the choice read-only, with no checkbox
    page = browser.new_page()
    page.add_init_script(MOCK)
    page.add_init_script("""(() => { const D = 'dossiers/%s', s = window.__store;
  s[D] = { ...s[D], statut: 'cadrage-valide' };
  s[D + '/plan/courant'] = { schema: 'plan/1', valeurs: {}, base: 'standard', sorties: ['course', 'deck'], confirme: true, maj: '2026-12-15T20:00:00Z' };
})();""" % DOSSIER)
    page.goto(origin + "/index.html#fichiers")
    page.wait_for_selector("#uses .chosen li", timeout=15000)
    if page.locator("#uses input").count() or page.locator("#uses .chosen li").count() != 2:
        bad.append(f"outputs 4: Fichiers shows {page.locator('#uses').inner_text()!r}")
    if page.locator("#v-fichiers").is_hidden():
        bad.append("outputs 4: the Fichiers view is hidden")
    page.goto(origin + "/index.html#cadrage")
    page.wait_for_selector("#wmain", timeout=5000)
    page.wait_for_timeout(300)
    if not page.locator("#ro").count():
        bad.append("16/12: a validated course does not say it is read-only")
    page.goto(origin + "/index.html#sorties")
    page.wait_for_timeout(200)
    if page.locator("#v-fichiers").is_hidden():
        bad.append("outputs 5: an old #sorties link does not open Fichiers")
    page.close()
    return bad


def lot2_checks(browser, origin):
    """Lot 2 of 16/12 (validated): the subject is a document OR a name; options follow the audience."""
    bad = []
    page = browser.new_page()
    page.add_init_script(MOCK)
    page.goto(origin + "/index.html#cadrage")
    page.wait_for_selector("#wmain .qq", timeout=15000)
    # A2 adult first (step « Pour qui »), then back to « Matière »
    intake = json.loads((SKILL / "templates" / "intake.json").read_text(encoding="utf-8"))
    step_of = {q["id"]: i for i, st in enumerate(intake["steps"]) for q in st["questions"]}
    page.locator(f"#wsteps button[data-s='{step_of['A2']}']").click()
    page.locator("#wmain input[name=A2][value=adult]").check()
    page.wait_for_timeout(150)
    page.locator(f"#wsteps button[data-s='{step_of['B1']}']").click()
    page.wait_for_selector("#wmain input[name=B1]", timeout=5000)
    if page.locator("#f-B2").count() or not page.locator("[data-dropzone]").count():
        bad.append("lot 2-1: the suggested choice (a document) does not show the drop zone alone")
    page.locator("#wmain input[name=B1][value=no]").check()
    page.wait_for_timeout(150)
    if not page.locator("#f-B2").count() or page.locator("[data-dropzone]").count():
        bad.append("lot 2-1: « the subject's name » does not show B2 alone")
    page.locator("#wmain input[name=B1][value=yes]").check()
    page.wait_for_timeout(150)
    if page.locator("#f-B2").count() or not page.locator("[data-dropzone]").count():
        bad.append("lot 2-1: « a document » does not show the drop zone alone")
    # audience: an adult gets adult themes and is not offered a parent
    page.locator(f"#wsteps button[data-s='{step_of['E1']}']").click()
    page.wait_for_selector("#wmain .chip", timeout=5000)
    chips = page.locator("#wmain .chip").all_inner_texts()
    if "Son métier" not in chips or "Dessins animés" in chips:
        bad.append(f"lot 2-3: adult themes are {chips}")
    if "Ce que ce cours doit lui apporter" not in page.locator("#wmain").inner_text():
        bad.append("lot 2-3: E2's label is not the adult one")
    page.locator(f"#wsteps button[data-s='{step_of['F1']}']").click()
    page.wait_for_selector("#wmain input[name=F1]", timeout=5000)
    vals = page.evaluate("[...document.querySelectorAll('#wmain input[name=F1]')].map(i => i.value)")
    if "parent" in vals or "mentor" not in vals:
        bad.append(f"lot 2-4: adult F1 options are {vals}")
    page.close()
    return bad


def lot3_checks(browser, origin):
    """Lot 3 of 16/12 (validated): analysis from the drop, the three Périmètre screens, questions in a modal."""
    import dossier
    bad = []
    intake = json.loads((SKILL / "templates" / "intake.json").read_text(encoding="utf-8"))
    scope = len(intake["steps"]) + 1
    D = f"dossiers/{DOSSIER}"
    # 1: a drop starts the analysis (command sent), or says it did not start
    for query, sent in (("?comments", True), ("", False)):
        page = browser.new_page()
        page.add_init_script(MOCK)
        to_b1(page, origin, query)
        page.set_input_files("#f-doc", files=[{"name": "cours.pdf", "mimeType": "application/pdf", "buffer": b"%PDF-1.7\n" + b"x" * 2000}])
        page.wait_for_function(f"(window.__store['{D}'] || {{}}).analyse", timeout=5000)
        page.wait_for_timeout(300)
        doc = page.evaluate(f"window.__store['{D}']")
        if dossier.validate("dossier", doc):
            bad.append(f"lot 3-1: the Dossier is not valid: {dossier.validate('dossier', doc)}")
        texts = page.evaluate("window.__sentToClaude || []")
        if sent:
            if doc["analyse"]["etat"] != "en-cours" or not texts or not texts[0].startswith("document déposé : Dossier"):
                bad.append(f"lot 3-1: analyse {doc['analyse']}, sent {texts}")
            if not page.locator(".analysing .tick").count():
                bad.append("lot 3-1: the drop zone does not say the agent is reading, with a clock")
        elif doc["analyse"]["etat"] != "a-lancer" or not page.locator("#notstarted").count() or not page.locator("#analyse").count():
            bad.append(f"lot 3-1: without commands, analyse {doc['analyse']} and no way to start it")
        page.close()
    # 2: no subject: a warning that leads to the subject's step
    page = browser.new_page()
    page.add_init_script(MOCK)
    page.add_init_script("(() => { const s = window.__store; s['%s/cadrage/courant'] = { schema: 'cadrage/1', reponses: { B1: 'no' }, aCompleter: [], valide: false }; })();" % D)
    page.goto(origin + "/index.html#cadrage")
    page.wait_for_selector("#wmain .qq", timeout=15000)
    page.locator(f"#wsteps button[data-s='{scope}']").click()
    page.wait_for_selector("#nosubject", timeout=5000)
    page.close()
    # 3: the analysis runs: a modal with the clock and the agent's last steps; closing it goes back to the cadrage
    page = browser.new_page()
    page.add_init_script(MOCK)
    page.add_init_script("""(() => { const s = window.__store, D = '%s', t = new Date(Date.now() - 90000).toISOString();
  s[D] = { ...s[D], analyse: { etat: 'en-cours', le: t } };
  s[D + '/journal/1-not'] = { schema: 'journal/1', etape: 'not', etat: 'en-cours', detail: 'Lecture du chapitre 2', a: new Date().toISOString(), tour: 1 };
})();""" % D)
    page.goto(origin + "/index.html#cadrage")
    page.wait_for_selector("#wmain .qq", timeout=15000)
    page.locator(f"#wsteps button[data-s='{scope}']").click()
    page.wait_for_selector("#thinking[role=dialog]", timeout=5000)
    txt = page.locator("#thinking").inner_text()
    if "J’analyse toujours le sujet" not in txt or "Lecture du chapitre 2" not in txt or not page.locator("#thinking .tick").count():
        bad.append(f"lot 3-3: the window shows {txt!r}")
    page.locator("#thinking [data-mclose]").click()
    page.wait_for_timeout(200)
    if page.locator("#thinking").count():
        bad.append("lot 3-3: the window does not close")
    page.close()
    # proposal made at the drop, intake not validated yet: read-only, said so
    page = browser.new_page()
    page.add_init_script(MOCK)
    page.add_init_script("""(() => { const s = window.__store, D = '%s';
  s[D + '/perimetre/courant'] = { schema: 'perimetre/1', notions: [{ id: 'N1', titre: 'Les fractions', source: 'p. 3', garder: true }], prerequis: [], ajouts: [], valide: false };
})();""" % D)
    page.goto(origin + "/index.html#cadrage")
    page.wait_for_selector("#wmain .qq", timeout=15000)
    page.locator(f"#wsteps button[data-s='{scope}']").click()
    page.wait_for_selector("#scopelater", timeout=5000)
    if page.locator("#wmain input[data-keep]:not([disabled])").count():
        bad.append("lot 3: the proposal can be changed before the intake is validated")
    page.close()
    # 4: an agent's question opens in a modal wherever the user is; « Plus tard » puts it aside
    page = browser.new_page()
    page.add_init_script(MOCK)
    page.add_init_script(seed_question())
    page.goto(origin + "/index.html#style")
    page.wait_for_selector("#qmodal:not([hidden]) .qopt", timeout=15000)
    page.locator("#qmodal [data-qlater]").click()
    page.wait_for_timeout(200)
    if page.locator("#qmodal").is_visible():
        bad.append("lot 3-4: « Plus tard » does not close the question")
    page.close()
    return bad


def fine_checks(browser, origin):
    """The fine settings of 17/12 (validated): margins, line spacing, accent colour in the layout panel."""
    bad = []
    P = f"dossiers/{DOSSIER}/plan/courant"
    page = browser.new_page()
    page.add_init_script(MOCK)
    page.add_init_script("(() => { const s = window.__store; s['dossiers/%s/cadrage/courant'] = { schema: 'cadrage/1', "
                         "reponses: { A2: '12-15' }, aCompleter: [], valide: true }; })();" % DOSSIER)
    page.goto(origin + "/index.html#style")
    page.wait_for_selector("#groups button[data-a=margins]", timeout=15000)
    rows = page.evaluate("[...document.querySelectorAll('#groups [data-a]')].map(b => b.dataset.a)")
    for k in ("margins", "leading", "accent"):
        if k not in rows:
            bad.append(f"fine 1-3: no {k} in the right panel")
    if page.locator("#groups .acc .sw").count() != 5:
        bad.append("fine 3: the 5 accent colours are not shown with their swatch")
    # 1: margins are stored in the plan's style
    page.locator("#groups button[data-a=margins][data-val=narrow]").click()
    page.wait_for_function(f"(window.__store['{P}'] || {{}}).valeurs?.margins === 'narrow'", timeout=5000)
    if "Personnalisé" not in page.locator("#pname").inner_text():
        bad.append("fine 1: a fine setting does not make the style custom")
    # 2: a line height under 1.4 for a learner under 16: advice, not a block
    page.locator("#groups button[data-a=leading][data-val='1.3']").click()
    page.wait_for_function(f"(window.__store['{P}'] || {{}}).valeurs?.leading === '1.3'", timeout=5000)
    if "moins de 16 ans" not in page.locator("#advicetext").inner_text() or not page.locator("#advice.on").count():
        bad.append(f"fine 2: no advice for 1.3 and a learner under 16 ({page.locator('#advicetext').inner_text()!r})")
    page.locator("#groups button[data-a=leading][data-val='1.5']").click()
    page.wait_for_timeout(200)
    if "Interligne" in page.locator("#advicetext").inner_text():
        bad.append("fine 2: the advice stays at 1.5")
    # 3: an accent; N&B condensé offers none and drops it
    page.locator("#groups button[data-a=accent][data-val=brick]").click()
    page.wait_for_function(f"(window.__store['{P}'] || {{}}).valeurs?.accent === 'brick'", timeout=5000)
    page.locator("#presets .preset[data-p=nb-condense]").click()
    try:
        page.wait_for_function(f"(window.__store['{P}'] || {{}}).valeurs?.skin === 'encre'", timeout=5000)
    except Exception:
        rail = page.evaluate("document.querySelector('#presets').outerHTML")[:600]
        bad.append(f"fine 5: N&B condensé not applied: {rail}")
    if page.locator("#groups button[data-a=accent]").count():
        bad.append("fine 3: N&B condensé still offers an accent colour")
    v = page.evaluate(f"window.__store['{P}'].valeurs")
    if v.get("accent") != "auto" or v.get("margins") != "normal" or v.get("leading") != "auto":
        bad.append(f"fine 5: a ready-made style does not reset the fine settings ({v})")
    if page.locator("#pname").inner_text() != "N&B condensé":
        bad.append(f"fine 5: the ready-made style is not named as such ({page.locator('#pname').inner_text()!r})")
    page.locator("#groups select[data-a=skin]").select_option("basic")
    page.wait_for_timeout(200)
    if not page.locator("#groups button[data-a=accent]").count():
        bad.append("fine 3: a colour skin does not offer the accent colour")
    page.close()
    return bad


def to_b1(page, origin, query=""):
    page.goto(origin + "/index.html" + query + "#cadrage")
    page.wait_for_selector("#wmain .qq", timeout=15000)
    for _ in range(b1_step()):
        page.locator("#wmain .wnav .btn:not(.sec)").click()
    page.wait_for_selector("#wmain fieldset:has(input[name=B1])", timeout=5000)
    page.locator("#wmain input[name=B1][value=yes]").check()
    page.wait_for_timeout(150)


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
                    # 3: a .docx is converted to Markdown in the page; only the Markdown is uploaded
                    page.set_input_files("#f-doc", files=[{"name": "cours.docx", "mimeType":
                        "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "buffer": sample_docx()}])
                    page.wait_for_function("document.querySelectorAll('.docs li').length === 2", timeout=10000)
                    page.wait_for_timeout(800)
                    msg = page.locator(".drop-msg").inner_text()
                    c = page.evaluate(f"window.__store['dossiers/{DOSSIER}/cadrage/courant']")
                    d2 = (c.get("documents") or [{}])[-1]
                    if (d2.get("nom"), d2.get("type"), d2.get("origine")) != ("cours.md", "text/markdown", "cours.docx"):
                        bad.append(f"docx: stored {d2}")
                    sent = page.evaluate("window.__lastText")
                    if "data:image" in sent or "[Image : logo]" not in sent or "Chapitre 2 : Parabole" not in sent:
                        bad.append(f"docx: the Markdown sent is {sent[:300]!r}")
                    if "image(s) ne sont pas reprises" not in msg:
                        bad.append(f"docx: the message {msg!r} does not say the images are left out")
                    if "converti en Markdown" not in msg or "formules Word sont perdues" not in msg:
                        bad.append(f"docx: the message {msg!r} does not say converted, and formulas lost")
                    if "converti en Markdown depuis cours.docx" not in page.locator(".docs li").nth(1).inner_text():
                        bad.append("docx: the list does not name the original file")
                    if dossier.validate("cadrage", c):
                        bad.append(f"docx: the cadrage is not valid: {dossier.validate('cadrage', c)}")
                    # an .odt: stopped before any upload, with the way out
                    before = page.evaluate("window.__calls.upload")
                    page.set_input_files("#f-doc", files=[{"name": "cours.odt", "mimeType":
                        "application/vnd.oasis.opendocument.text", "buffer": b"PK"}])
                    page.wait_for_timeout(300)
                    msg = page.locator(".drop-msg").inner_text()
                    if "PDF" not in msg or "cours.odt" not in msg or page.evaluate("window.__calls.upload") != before:
                        bad.append(f"odt: message {msg!r}, {page.evaluate('window.__calls.upload') - before} upload calls")
                    # delete
                    page.locator("[data-undoc]").first.click()
                    page.wait_for_function("document.querySelectorAll('.docs li').length === 1", timeout=5000)
                    page.wait_for_timeout(800)
                    c = page.evaluate(f"window.__store['dossiers/{DOSSIER}/cadrage/courant']")
                    if [x["nom"] for x in c.get("documents") or []] != ["cours.md"] or page.evaluate("window.__calls.delete") != ["as_1"]:
                        bad.append(f"delete: documents {c.get('documents')}, deleted {page.evaluate('window.__calls.delete')}")
                # without assets
                page2 = browser.new_page()
                page2.add_init_script(MOCK)
                to_b1(page2, origin, "?noassets")
                if page2.locator("[data-dropzone]").count():
                    bad.append("without the assets capability, the page still shows a drop zone")
                if "pas disponible" not in page2.locator(".drop-off").inner_text():
                    bad.append("without the assets capability, the page does not say why there is no drop zone")
                bad += suivi_checks(browser, origin)
                bad += question_checks(browser, origin)
                bad += outputs_checks(browser, origin)
                bad += lot2_checks(browser, origin)
                bad += lot3_checks(browser, origin)
                bad += fine_checks(browser, origin)
                browser.close()
        finally:
            server.shutdown()
    bad += [f"page error: {e}" for e in errors]
    if bad:
        print("PAGE TEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print("page: ok (drop a PDF, refused type shown as is and not retried, .docx converted to Markdown with the "
          "formula warning, .odt stopped, delete, no zone without assets; feedback: receipt, current step, "
          "results, reduced motion, silence; questions: card, answer, command or words to copy, exchanges; outputs chosen in Cadrage, "
          "no validation without one, Fichiers read-only, tab order; 16/12: no E3, F2 in the layout, F3 under the "
          "cards, no check step, read-only note, no saved styles; lot 2: document or name, options by audience; "
          "lot 3: analysis from the drop, Périmètre screens, thinking window, question modal; 17/12: margins, line "
          "spacing with its advice, accent colour, none in black and white)")
    return 0


def main(argv):
    if argv not in ([], ["--autotest"]):
        print(__doc__)
        return 2
    return run()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
