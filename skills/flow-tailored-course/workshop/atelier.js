// atelier.js - the Atelier: Cadrage, Style, Suivi and Fichiers over one Dossier in the page's database.
// The agent (the skill, in the conversation that published this page) reads and writes the same
// documents with db_get and db_write; references/workshop.md is the protocol, schemas/*.schema.json the
// documents, scripts/dossier.py the rules, templates/steps.json the steps and their nature (IA, Calcul,
// Vous). At each checkpoint the page sends the command to the agent itself (comments.sendToClaude, one
// thread per Dossier); where it cannot, it shows the words to write in the conversation.
import { createEngine, pdfPages } from './engine.js';

const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const LANG = 'fr';
const L = o => (o && (o[LANG] || o.en)) || '';
const nowIso = () => new Date().toISOString();
const today6 = () => { const d = new Date(); return String(d.getFullYear()).slice(2) + String(d.getMonth() + 1).padStart(2, '0') + String(d.getDate()).padStart(2, '0'); };

// ---- state ------------------------------------------------------------------------------------
let db = null, downloads = null;
let INTAKE = null, STY = null, STEPS = null;  // templates/intake.json, styles.json, templates/steps.json
let comments = null;                     // claude.use('comments'): sends the commands to the agent
let assets = null;                       // claude.use('assets'): the user drops the course document (B1)
let docs = [];                           // cadrage.documents: [{id, nom, type, taille, le}]
let assetsAsked = false;                 // claude.use('assets') has answered (a namespace or null)
let dropMsg = '';                        // the last upload message, shown under the drop zone
let X = [];                              // the exchanges of the current Dossier (questions, messages), oldest first
let J = [];                              // the journal of the current Dossier, oldest first
let pdfDone = null;                      // the last render in this page: {pages, ms, at}
let dossiers = [];                       // [{id, data}]
let cur = null;                          // current Dossier id
let D = null, C = null, P = null, PL = null;  // dossier, cadrage, perimetre, plan (data, or null)
let loaded = { C: false, P: false, PL: false };
let M = null, compDir = null;            // the latest manifest of Components, and where it is unpacked
let subs = [];
let step = 0;                            // wizard step: 0..steps-1 questions, then OUT(), SCOPE()
const OUT = () => INTAKE.steps.length;   // « Ce que l'apprenant aura en main »: outputs, then « Valider »
const SCOPE = () => OUT() + 1;           // Périmètre
// A question as this learner sees it: the overlay of its audience (A2) applied, if any.
const aud = q => { const o = (q.audience || []).find(x => x.ages.includes(answers.A2 || '12-15')); return o ? { ...q, ...o } : q; };
// Shown only when its condition holds (B2: only without a document).
const shown = q => !q.when || Object.entries(q.when).every(([k, v]) => answers[k] === v);
const wizQ = s => s.questions.filter(q => !q.zone && shown(q)).map(aud);  // F2 lives in the layout, F3 under the cards
let D4 = 'pass';                     // never stored: only the style it leads to is kept
const unknownIds = new Set();
let answers = {};

// ---- saving: one write at a time per document, coalesced ----------------------------------------
const savers = new Map();
function save(path, data, merge = false) {
  let s = savers.get(path);
  if (!s) { s = { busy: false, next: null, timer: 0 }; savers.set(path, s); }
  s.next = { data, merge };
  clearTimeout(s.timer);
  s.timer = setTimeout(() => flush(path), 600);
  $('#dsave').textContent = 'Enregistrement…';
}
async function flush(path) {
  const s = savers.get(path);
  if (!s || s.busy || !s.next) return;
  const { data, merge } = s.next; s.next = null; s.busy = true;
  try {
    merge ? await db.doc(path).update(data) : await db.doc(path).set(data);
    $('#dsave').textContent = 'Enregistré';
  } catch (e) {
    $('#dsave').textContent = 'Non enregistré : ' + (e?.code || e);
  } finally {
    s.busy = false;
    if (s.next) flush(path);
  }
}
async function saveNow(path, data, merge = false) {
  const s = savers.get(path); if (s) { clearTimeout(s.timer); s.next = null; }
  merge ? await db.doc(path).update(data) : await db.doc(path).set(data);
}
const base = () => `dossiers/${cur}`;

// ---- turn and status ----------------------------------------------------------------------------
const TURN = {
  'cadrage': ['user', 'À vous', 'Décrivez le sujet, répondez aux questions et choisissez les sorties, puis validez. Vos réponses s’enregistrent toutes seules.'],
  'cadrage-valide': ['agent', 'Tour 1 de l’agent', 'L’agent cherche les notions et les prérequis, avec leurs sources. Suivez-le dans Suivi.'],
  'perimetre': ['user', 'À vous', 'L’agent propose les notions et les prérequis. Gardez, retirez ou ajoutez, puis validez le périmètre.'],
  'perimetre-valide': ['agent', 'Tour 2 de l’agent', 'L’agent rédige le cours, les cartes et l’interro, puis les fait relire. Suivez-le dans Suivi.'],
  'redaction': ['agent', 'L’agent rédige', 'L’agent rédige et fait relire le cours dans la conversation. Il le déposera ici.'],
  'a-relire': ['user', 'À vous', 'Le cours est déposé. Lisez-le dans le style choisi, téléchargez-le ; une erreur se signale à l’agent dans la conversation.'],
  'relu': ['done', 'Relu', 'Vous avez relu le cours. Une erreur trouvée plus tard ? Dites-la à l’agent dans la conversation : il corrige et redépose.'],
  'livre': ['done', 'Livré', 'Le cours est livré. Pour une nouvelle version, demandez-la à l’agent.'],
};
function drawTurn() {
  const st = D?.statut || 'cadrage';
  let [who, label, msg] = TURN[st] || TURN.cadrage;
  if (openQ()) [who, label, msg] = ['user', 'À vous', 'L’agent vous pose une question : répondez dans la carte.'];
  for (const [t, s] of [['#cturn', '#cstatus'], ['#sturn', '#sstatus'], ['#oturn', '#ostatus'], ['#svturn', '#svstatus']]) {
    $(t).textContent = label; $(t).className = 'turn ' + (who === 'user' ? '' : who);
    $(s).textContent = D ? (D.message ? `${msg} Message de l’agent : ${D.message}` : msg) : 'Aucun cours ouvert.';
  }
  $('#brandsub').textContent = D?.titre || 'Tailored Course';
}

// ---- the agent's questions and messages (dossiers/{id}/echanges) -----------------------------------
// The agent asks here what it would otherwise ask in the conversation; the answer is written in the same
// document, then the page sends the command « réponse donnée » (or shows the words to copy).
const openQ = () => X.find(x => x.type === 'question' && !x.reponse) || null;
// The last answer the agent has not read yet (no `lu`): its card stays, closed, with the choice made.
const answeredQ = () => [...X].reverse().find(x => x.type === 'question' && x.reponse && !x.lu) || null;
function qCardHTML(q) {
  if (!q) return '';
  const opts = q.options || [];
  if (q.reponse) {
    const o = opts.find(x => x.cle === q.reponse);
    const sent = q.envoi === 'envoyee' ? 'Réponse envoyée à l’agent.' : `La page n’a pas pu prévenir l’agent. Écrivez dans la conversation : <code>${esc(commandWords('reponse'))}</code> <button class="btn sec" type="button" data-copy="${esc(commandWords('reponse'))}">Copier</button>`;
    return `<div class="qcard done" data-q="${esc(q.id)}"><p class="qk">${icon('i-agent')}Question de l’agent · ${esc(hhmm(q.a))}</p><p class="qt">${esc(q.texte)}</p><p class="qa">${icon('i-ok')}Votre réponse : <b>${esc(o?.libelle || q.reponse)}</b>, à ${esc(hhmm(q.reponduLe))}</p><p class="note">${sent}</p></div>`;
  }
  return `<div class="qcard" data-q="${esc(q.id)}" role="group" aria-label="Question de l’agent"><p class="qk">${icon('i-agent')}Question de l’agent · ${esc(hhmm(q.a))}</p><p class="qt">${esc(q.texte)}</p><div class="qopts">${opts.map(o => `<button type="button" class="qopt${o.cle === q.recommande ? ' rec' : ''}" data-ans="${esc(o.cle)}"><b>${esc(o.libelle)}</b>${o.cle === q.recommande ? ' <span class="def">(recommandé)</span>' : ''}${o.consequence ? `<small>${esc(o.consequence)}</small>` : ''}</button>`).join('')}</div>${q.raison ? `<p class="note">Pourquoi cette recommandation : ${esc(q.raison)}</p>` : ''}</div>`;
}
function exchangesHTML() {
  return X.slice().reverse().map(x => {
    if (x.type === 'message') return `<li><span class="age">${esc(hhmm(x.a))} · l’agent</span> ${esc(x.texte)}</li>`;
    const o = (x.options || []).find(y => y.cle === x.reponse);
    return `<li><span class="age">${esc(hhmm(x.a))} · question</span> ${esc(x.texte)}${x.reponse ? `<br><span class="age">${esc(hhmm(x.reponduLe))} · vous</span> ${esc(o?.libelle || x.reponse)}` : ' <b>(en attente de votre réponse)</b>'}</li>`;
  }).join('') || '<li>Aucun échange pour l’instant.</li>';
}
document.addEventListener('click', async e => {
  const b = e.target.closest('[data-ans]'); if (!b || !db || !cur) return;
  const card = b.closest('[data-q]'), q = X.find(x => x.id === card?.dataset.q); if (!q || q.reponse) return;
  card.querySelectorAll('button').forEach(x => { x.disabled = true; });
  const path = base() + '/echanges/' + q.id;
  const answer = { reponse: b.dataset.ans, reponduLe: nowIso() };
  try {
    await db.doc(path).update(answer);
    Object.assign(q, answer);
    const { envoi } = await sendCommand('reponse', b);
    q.envoi = envoi;
    await db.doc(path).update({ envoi }).catch(() => {});
  } catch (err) { card.querySelectorAll('button').forEach(x => { x.disabled = false; }); $('#dsave').textContent = 'Réponse non enregistrée : ' + (err?.code || err); }
  drawAll();
});

// ---- commands to the agent ------------------------------------------------------------------------
// The words of a command come from templates/steps.json (« cadrage validé », « périmètre validé »); the
// Dossier id follows, so the agent knows which one to reread. The agent treats the comment as data:
// it rereads the Dossier in the database, never acts on anything else the text could say.
const commandWords = statut => L(STEPS?.commands?.[statut]) || statut;
const commandText = statut => statut === 'document-depose' ? `${commandWords(statut)} : Dossier ${cur} (« ${D?.titre || ''} »). Lis les documents déposés (cadrage.documents, read_asset) et propose le périmètre (references/workshop.md, analyse au dépôt).` : statut === 'reponse' ? `${commandWords(statut)} : Dossier ${cur} (« ${D?.titre || ''} »). Lis la réponse dans les échanges du Dossier (base de l’Atelier), puis continue (references/workshop.md).` : `${commandWords(statut)} : Dossier ${cur} (« ${D?.titre || ''} »). Relis le Dossier dans la base de l’Atelier, puis lance le tour suivant (references/workshop.md).`;
async function canSend() {
  if (!comments) return 'off';
  try { return await comments.canSendToClaude(); } catch { return 'off'; }
}
// Called from the click handler itself: sendToClaude needs the viewer's recent gesture.
async function sendCommand(statut, button) {
  const text = commandText(statut);
  let envoi = 'a-copier', err = '';
  if ((await canSend()) === 'available') {
    try {
      let r;
      if (D?.fil) {
        try { r = await comments.sendToClaude({ threadId: D.fil, text }); }
        catch (e) { if (!['reply_limit', 'not_found'].includes(e?.code)) throw e; r = null; }
      }
      if (!r) r = await comments.sendToClaude({ anchor: await comments.anchorFor(button), text });
      D = { ...D, fil: r.threadId }; envoi = 'envoyee';
    } catch (e) { err = e?.code || String(e); }
  }
  const commande = { texte: text, le: nowIso(), envoi };
  D = { ...D, commande };
  await saveNow(base(), { commande, ...(D.fil ? { fil: D.fil } : {}), maj: nowIso(), par: 'page' }, true).catch(() => {});
  return { envoi, err };
}
// What the user sees after a validation: the command went to the agent, or the words to write.
function commandBox(statut, title, after) {
  const c = D?.commande;
  const words = commandWords(statut);
  if (c && c.envoi === 'envoyee' && c.texte.startsWith(words))
    return `<div class="done-box"><h3>${esc(title)} La commande est partie.</h3><p>Envoyée à ${esc(hhmm(c.le))} à la conversation qui a créé cet Atelier ; l’agent y relit le Dossier, puis commence. Vous pouvez suivre son travail, étape par étape.</p><div class="phrase"><a class="btn" href="#suivi">Suivre l’agent</a></div>${after ? `<p class="note">${esc(after)}</p>` : ''}</div>`;
  return `<div class="done-box"><h3>${esc(title)} Il reste à prévenir l’agent.</h3><p>Cette page n’a pas pu lui envoyer la commande (seul un éditeur de l’Atelier le peut, depuis claude.ai). Revenez dans la conversation et écrivez :</p><div class="phrase"><code>${esc(words)}</code><button class="btn sec" type="button" data-copy="${esc(words)}">Copier</button>${comments ? `<button class="btn sec" type="button" data-resend="${esc(statut)}">Réessayer l’envoi</button>` : ''}</div>${after ? `<p class="note">${esc(after)}</p>` : ''}</div>`;
}
const hhmm = iso => { const d = new Date(iso); return isNaN(d) ? '' : d.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' }); };
document.addEventListener('click', e => {
  const b = e.target.closest('[data-copy]'); if (!b) return;
  navigator.clipboard?.writeText(b.dataset.copy).then(() => { b.textContent = 'Copié'; }, () => { b.textContent = 'Copiez à la main'; });
});

// ---- Dossiers -------------------------------------------------------------------------------------
function drawDossiers() {
  const sel = $('#dsel');
  if (!db) { sel.innerHTML = '<option value="">Base indisponible</option>'; return; }
  sel.innerHTML = dossiers.length ? dossiers.map(d => `<option value="${esc(d.id)}" ${d.id === cur ? 'selected' : ''}>${esc(d.data.titre)}</option>`).join('') : '<option value="">Aucun cours</option>';
}
async function newDossier() {
  if (!db) return;
  const id = today6() + '-' + Math.random().toString(36).slice(2, 7);
  await db.doc('dossiers/' + id).set({ schema: 'dossier/1', titre: 'Nouveau cours du ' + new Date().toLocaleDateString('fr-FR'), lang: LANG, statut: 'cadrage', version: 0, cree: nowIso(), maj: nowIso(), par: 'page' });
  open(id);
}
function open(id) {
  if (id === cur) return;
  subs.forEach(u => u()); subs = [];
  cur = id; D = dossiers.find(d => d.id === id)?.data || null;
  C = P = PL = null; loaded = { C: false, P: false, PL: false }; M = null; compDir = null; answers = {}; docs = []; dropMsg = ''; unknownIds.clear(); step = 0;
  try { localStorage.setItem('atelier.dossier', id); } catch {}
  if (!id) { drawAll(); return; }
  const watch = (key, path, setter) => subs.push(db.doc(path).onSnapshot(s => {
    if (s.metadata.hasPendingWrites) return;  // our own write: the page already shows it
    setter(s.exists ? s.data() : null); if (!s.metadata.fromCache) loaded[key] = true; onData(key);
  }, () => { loaded[key] = true; onData(key); }));
  J = []; X = [];
  subs.push(db.collection(base() + '/echanges').onSnapshot(s => {
    X = s.docs.filter(d => d.exists).map(d => ({ id: d.id, ...d.data() })).filter(x => x && x.texte && x.a).sort((a, b) => String(a.a).localeCompare(String(b.a)));
    drawAll();
  }, () => {}));
  subs.push(db.collection(base() + '/journal').onSnapshot(s => {
    J = s.docs.filter(d => d.exists).map(d => d.data()).filter(e => e && e.etape && e.a).sort((a, b) => String(a.a).localeCompare(String(b.a)));
    drawSuivi(); drawTurn(); if (analysing() && step === SCOPE()) drawMain();
  }, () => {}));
  watch('C', base() + '/cadrage/courant', v => { C = v; });
  watch('P', base() + '/perimetre/courant', v => { P = v; });
  watch('PL', base() + '/plan/courant', v => { PL = v; });
  drawAll();
}
function onData(key) {
  if (key === 'C') {
    answers = { ...defaults(), ...(C?.reponses || {}) };
    docs = Array.isArray(C?.documents) ? C.documents : [];
    unknownIds.clear(); (C?.aCompleter || []).forEach(i => unknownIds.add(i));
    if (D?.statut === 'perimetre') step = SCOPE();
  }
  drawAll();
}
function defaults() {
  const a = {};
  for (const s of INTAKE.steps) for (const q of s.questions) if (q.default && q.default !== 'auto' && q.stored !== false) a[q.id] = q.default;
  return a;
}

// ---- Cadrage: the wizard ------------------------------------------------------------------------
const editable = () => D && D.statut === 'cadrage';
const qVal = q => (q.id === 'D4' ? D4 : answers[q.id]);
function a4Default() { return answers.A2 === 'adult' ? 'fr-vous' : 'fr-tu'; }
function qHTML(q) {
  q = aud(q);
  const dis = editable() ? '' : 'disabled';
  const unk = unknownIds.has(q.id);
  let v = qVal(q); if (q.id === 'A4' && !v) v = a4Default();
  let body;
  if (q.type === 'radio') body = `<div class="opts">${q.options.map(([k, lab]) => `<label class="opt"><input type="radio" name="${q.id}" value="${esc(k)}" ${v === k && !unk ? 'checked' : ''} ${dis}>${esc(L(lab))}${k === q.default ? ' <span class="def">(suggéré)</span>' : ''}</label>`).join('')}</div>`;
  else {
    body = `<input id="f-${q.id}" type="${q.type === 'date' ? 'date' : 'text'}" name="${q.id}" value="${esc(unk ? '' : v || '')}" ${dis}>`;
    const sug = q.suggestions ? (q.suggestions[LANG] || q.suggestions.en || []) : [];
    if (sug.length) {  // a multiple choice first; the field stays for "Autre"
      const chosen = String(unk ? '' : v || '').split(/\s*,\s*/).filter(Boolean);
      body = `<div class="chips" role="group" aria-label="Choix proposés">${sug.map(x => `<button type="button" class="chip" data-chip="${q.id}" aria-pressed="${chosen.includes(x)}" ${dis}>${esc(x)}</button>`).join('')}</div><label class="note" for="f-${q.id}">Autre, ou plusieurs, séparés par des virgules :</label>` + body;
    }
  }
  if (q.id === 'B1' && v === 'yes') body += docsHTML();
  const tail = !editable() ? '' : unk ? `<div class="unkbadge">Marqué « à compléter » <button type="button" data-undo="${q.id}">Annuler</button></div>`
    : (q.optional || q.stored === false) ? '' : `<button type="button" class="idk2" data-idk="${q.id}">Je ne sais pas</button>`;
  const tag = q.type === 'radio' ? 'fieldset' : 'div';
  const lab = tag === 'fieldset' ? `<legend>${esc(L(q.label))}</legend>` : `<label class="lab" for="f-${q.id}">${esc(L(q.label))}</label>`;
  return `<${tag} class="qq ${unk ? 'unk' : ''}">${lab}${q.hint ? `<span class="hint">${esc(L(q.hint))}</span>` : ''}${body}${tail}</${tag}>`;
}
// ---- the course document (B1): dropped here when the page has the assets capability ----------------
const DOC_TYPES = { pdf: 'application/pdf', md: 'text/markdown', markdown: 'text/markdown', txt: 'text/plain',
  csv: 'text/csv', json: 'application/json', png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp' };
// Office files: the platform's assets refuse them (contract 0.2.110). Said before any upload, with the way out.
const OFFICE = new Set(['doc', 'odt', 'rtf', 'ppt', 'pptx', 'odp', 'xls', 'xlsx', 'ods', 'pages', 'key']);
const OFFICE_MSG = n => `${n} : la plateforme claude.ai n’accepte pas ce format ici. Exportez-le en PDF depuis Word (Fichier, Exporter) puis déposez le PDF. Ou déposez ce fichier dans la conversation : l’agent le lit.`;
// A .docx is converted to Markdown in this page (mammoth.js, served with the Atelier) before any upload:
// only the Markdown text is sent. Word equations (OMML) are lost: the page says so, PDF keeps them.
let mammothP = null;
const loadMammoth = () => mammothP ||= new Promise((ok, ko) => { const s = document.createElement('script'); s.src = './vendor/mammoth.browser.min.js'; s.onload = () => ok(window.mammoth); s.onerror = () => { mammothP = null; ko(new Error('convertisseur introuvable')); }; document.head.append(s); });
async function docxToMarkdown(f) {
  const m = await loadMammoth();
  let images = 0;  // images are left out: embedded as base64 they made a 12 MB text the agent cannot read
  const convertImage = m.images.imgElement(img => { images++; return Promise.resolve({ src: '', alt: img.altText || `image ${images}` }); });
  const r = await m.convertToMarkdown({ arrayBuffer: await f.arrayBuffer() }, { convertImage });
  const maths = (r.messages || []).some(x => /officeDocument\/2006\/math/.test(x.message || ''));
  const md = (r.value || '').replace(/!\[([^\]]*)\]\(\)/g, (_, a) => `[Image : ${a}]`);
  return { md, maths, images };
}
const size = n => n == null ? '' : n < 1024 * 1024 ? Math.max(1, Math.round(n / 1024)) + ' Ko' : (n / 1048576).toFixed(1).replace('.', ',') + ' Mo';
function analysisNote() {
  const a = D?.analyse; if (!a || P) return P ? '<p class="note">Analyse faite : l’agent propose le périmètre (étape « Périmètre »).</p>' : '';
  if (a.etat === 'en-cours') return `<p class="note analysing"><span class="pulse"></span> L’agent lit le document pour trouver les notions et les prérequis, depuis <span class="tick" data-since="${esc(a.le)}"></span>. Continuez le cadrage pendant ce temps.</p>`;
  if (a.etat === 'a-lancer') return `<p class="note" id="notstarted">L’analyse n’est pas partie : la page n’a pas pu prévenir l’agent. Cliquez sur « Analyser le document », ou écrivez dans la conversation : <code>${esc(commandWords('document-depose'))}</code> <button class="btn sec" type="button" data-copy="${esc(commandText('document-depose'))}">Copier</button></p>`;
  if (a.etat === 'erreur') return `<p class="note">L’analyse a échoué${a.detail ? ' : ' + esc(a.detail) : ''}.</p>`;
  return '';
}
function docsHTML() {
  const list = docs.length ? `<ul class="docs">${docs.map(d => `<li><a href="/_blob/${encodeURIComponent(d.id)}" target="_blank" rel="noopener">${esc(d.nom)}</a> <span class="sg">${esc(size(d.taille))}${d.origine ? ' · converti en Markdown depuis ' + esc(d.origine) : ''}</span>${editable() ? `<button type="button" class="lnk" data-undoc="${esc(d.id)}">Supprimer</button>` : ''}</li>`).join('')}</ul>` : '';
  if (!editable()) return list;
  const again = docs.length && D?.analyse?.etat !== 'en-cours' && !P ? `<button class="btn sec" type="button" id="analyse">Analyser le document</button>` : '';
  if (!assets) return `<p class="note drop-off">${assetsAsked ? 'Le dépôt de fichier n’est pas disponible dans cette vue. Ouvrez l’Atelier sur claude.ai, connecté avec le compte qui l’a créé, ou déposez le fichier dans la conversation.' : 'Chargement de la zone de dépôt…'}</p>${list}`;
  return `<div class="drop" data-dropzone><button type="button" class="btn sec" data-pick>Choisir un fichier</button><input id="f-doc" class="vh" type="file" multiple tabindex="-1" aria-hidden="true"><span class="note">ou glissez-le ici. PDF, Word (.docx, converti en Markdown), texte, Markdown ou image, 32 Mo au plus. Un cours avec des formules Word : exportez-le plutôt en PDF.</span><p class="drop-msg" role="status">${esc(dropMsg)}</p></div>${list}${analysisNote()}${again}`;
}
async function uploadDocs(files) {
  if (!assets || !editable()) return;
  const before = docs.length;
  for (const f of files) {
    if (docs.length >= 20) { dropMsg = 'Vingt fichiers au plus par Dossier.'; break; }
    if (OFFICE.has((f.name.split('.').pop() || '').toLowerCase())) { dropMsg = OFFICE_MSG(f.name); continue; }
    const ext = (f.name.split('.').pop() || '').toLowerCase();
    dropMsg = ext === 'docx' ? `Conversion de ${f.name} en Markdown…` : `Envoi de ${f.name}…`; drawMain();
    try {
      let blob = f, nom = f.name, origine = null, note = '';
      if (ext === 'docx') {
        const { md, maths, images } = await docxToMarkdown(f);
        if (!md.trim()) { dropMsg = `${f.name} : aucun texte trouvé. Exportez-le en PDF depuis Word (Fichier, Exporter) puis déposez le PDF.`; continue; }
        nom = f.name.replace(/\.docx$/i, '') + '.md'; origine = f.name;
        blob = new Blob([md], { type: 'text/markdown' });
        if (images) note += ` Les ${images} image(s) ne sont pas reprises : pour les garder, exportez le document en PDF.`;
        if (maths) note += ' Attention : les formules Word sont perdues dans la conversion. Pour un cours avec des formules, exportez-le en PDF depuis Word (Fichier, Exporter) et déposez le PDF.';
      }
      const type = blob.type || DOC_TYPES[ext] || 'application/octet-stream';
      const r = await assets.upload(blob.type ? blob : new Blob([blob], { type }));  // the true type, on the first call
      const d = { id: String(r.id), nom: nom.slice(0, 200), type: String(r.contentType || type).slice(0, 100), taille: r.sizeBytes ?? blob.size, le: nowIso() };
      if (origine) d.origine = origine.slice(0, 200);
      docs = [...docs, d];
      answers.B1 = 'yes'; unknownIds.delete('B1');
      dropMsg = origine ? `${origine} est converti en Markdown et déposé.${note}` : `${f.name} est déposé.`;
      saveCadrage();
    } catch (e) {
      dropMsg = e?.message || String(e);  // unsupported_type and others: the platform's words, never retried
    }
  }
  if (docs.length > before) {
    await saveNow(base() + '/cadrage/courant', C).catch(() => {});  // the references are stored before the agent is told
    await startAnalysis();
  }
  drawMain();
}
// The early reading of the documents: from the drop, the agent reads them and proposes the scope.
async function startAnalysis(button) {
  if (!cur || !docs.length) return;
  const analyse = { etat: 'en-cours', le: nowIso() };
  D = { ...D, analyse };
  await saveNow(base(), { analyse, maj: nowIso(), par: 'page' }, true).catch(() => {});
  const r = await sendCommand('document-depose', button || document.querySelector('[data-dropzone]') || $('#wmain'));
  if (r.envoi !== 'envoyee') {  // not sent: nobody is reading; say so, with the button and the words to copy
    D = { ...D, analyse: { etat: 'a-lancer', le: nowIso() } };
    await saveNow(base(), { analyse: D.analyse, maj: nowIso(), par: 'page' }, true).catch(() => {});
  }
}
const subjectSet = () => answers.B1 === 'no' ? !!String(answers.B2 || '').trim() : docs.length > 0;
const analysing = () => !P && (D?.analyse?.etat === 'en-cours' || D?.statut === 'cadrage-valide');
async function removeDoc(id) {
  docs = docs.filter(d => d.id !== id); saveCadrage();
  try { await assets?.delete(id); } catch {}  // the user's click; the reference is gone either way
  dropMsg = ''; drawMain();
}
const answerText = q => {
  q = aud(q);
  if (unknownIds.has(q.id)) return null;
  if (q.id === 'B1' && qVal(q) === 'yes') return docs.length ? docs.map(d => d.nom).join(', ') : 'document à déposer (ici ou dans la conversation)';
  const v = q.id === 'A4' ? (answers.A4 || a4Default()) : qVal(q);
  if (!v) return null;
  if (q.options) { const o = q.options.find(x => x[0] === v); return o ? L(o[1]) : v; }
  if (q.type === 'date') return new Date(v + 'T12:00').toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' });
  return v;
};
function drawSteps() {
  const steps = INTAKE.steps;
  const items = steps.map((s, i) => [L(s.title), i]).concat([['Sorties', OUT()]]);
  items.push(['Périmètre', SCOPE()]);
  $('#wsteps').innerHTML = items.map(([t, i]) => {
    const curr = i === step;
    const done = i <= OUT() && (C?.valide || (!curr && i < step));
    const sum = !done ? '' : i < OUT() ? (answerText(wizQ(steps[i])[0]) || 'à compléter') : (outsText() || 'à choisir');
    return `<li><button type="button" data-s="${i}" class="${done ? 'done' : ''}" ${curr ? 'aria-current="step"' : ''}><span class="dot">${done ? '<svg viewBox="0 0 24 24"><path d="m6 12.5 4 4 8-9"/></svg>' : ''}</span><span>${esc(t)}${sum ? `<span class="sum">${esc(sum)}</span>` : ''}</span></button></li>`;
  }).join('');
}
function styleLabel() {
  if (!PL?.valeurs || !STY) return null;
  const cat = STY[LANG];
  const m = cat.styles.find(s => Object.keys(s.values).every(k => s.values[k] === PL.valeurs[k]));
  if (m) return m.name;
  const b = cat.styles.find(s => s.key === PL.base) || cat.styles[0];
  return cat.labels.custom.replace('{style}', b.name);
}
const chosenOuts = () => PL?.sorties || INTAKE.outputs.filter(o => o.minimum).map(o => o.key);
const outsText = () => chosenOuts().map(k => L(INTAKE.outputs.find(o => o.key === k)?.what)).join(', ');
function usesHTML(dis) {
  const chosen = new Set(chosenOuts());
  return INTAKE.outputs.map(o => `<label class="use"><input type="checkbox" data-out="${esc(o.key)}" ${chosen.has(o.key) ? 'checked' : ''} ${dis}><span><b>${esc(L(o.use))}</b><small>${esc(L(o.what))}</small></span><em>${o.minimum ? 'recommandé' : esc(L(o.cost))}</em></label>`).join('');
}
function drawOutputs() {
  const n = chosenOuts().length, total = OUT() + 1;
  const todo = INTAKE.steps.flatMap(wizQ).filter(q => q.stored !== false && !q.optional && answerText(q) === null).length;
  const f3 = INTAKE.steps.flatMap(s => s.questions).find(q => q.zone === 'sorties');
  const cards = f3 && chosenOuts().includes(f3.output) ? `<div class="sub">${qHTML(f3)}</div>` : '';
  const head = `<p class="count">Étape ${total} sur ${total}</p><h2>Ce que l’apprenant aura en main</h2>`;
  const list = `<div class="uses" id="wuses">${usesHTML(editable() ? '' : 'disabled')}</div>${cards}`;
  if (C?.valide) {
    const after = D?.statut === 'cadrage-valide' ? commandBox('cadrage-valide', 'Cadrage validé.', 'L’agent cherche les notions et les prérequis (5 à 10 minutes). Vous les validerez ici, à l’étape « Périmètre ».') : '<p class="note">Cadrage validé.</p>';
    return head + after + list + (D?.statut === 'cadrage-valide' ? '<div class="wnav"><button class="btn sec" type="button" id="reopen">Modifier une réponse</button></div>' : '');
  }
  const gate = n ? '' : `<div class="gate" id="gate"><svg class="i"><use href="#i-warn"/></svg><span>Cochez au moins une sortie : c’est ce que l’apprenant aura en main, on ne le choisit jamais à sa place.</span></div>`;
  const left = todo ? `<p class="note">${todo} réponse${todo > 1 ? 's' : ''} « à compléter » : c’est permis, l’agent fera sans ou le quiz d’entrée le montrera.</p>` : '';
  return head + `<p class="why2">L’agent ne produit que ce que vous cochez ici. Le cours, les cartes et l’interro blanche sont recommandés ; les autres sorties coûtent du temps en plus. La mise en forme se choisit après la génération.</p>` + list + left + gate
    + `<div class="wnav"><button class="btn sec" type="button" data-s="${OUT() - 1}">Retour</button><button class="btn" type="button" id="validate" ${n && editable() ? '' : 'disabled'}>Valider et lancer la génération</button></div>`;
}
let scopeModalOff = false;  // the user closed the « J’analyse » window: the same text stays in the page
// What the agent is doing while it reads the subject: the step, its detail, the time, the last events.
function thinkingHTML(modal) {
  const since = D?.analyse?.etat === 'en-cours' ? D.analyse.le : D?.commande?.le || nowIso();
  const last = J.filter(e => e.a >= since).slice(-4).reverse();
  const steps = last.length ? `<ol class="think">${last.map(e => `<li><span class="age">${esc(hhmm(e.a))}</span> ${esc(L(allSteps().find(x => x.key === e.etape)?.name) || e.etape)} : ${esc(e.detail)}</li>`).join('')}</ol>` : '<p class="note">L’agent ouvre le document dans la conversation ; ses étapes s’afficheront ici.</p>';
  const inner = `<h2 id="mt">J’analyse toujours le sujet</h2><p>Je cherche les notions à couvrir et les prérequis éventuels. Vous validerez ma proposition ici.</p><p class="now"><span class="pulse"></span> En cours depuis <span class="tick" data-since="${esc(since)}"></span></p>${steps}`;
  if (!modal) return `<h2>Périmètre</h2><div class="thinking">${inner}</div>`;
  return `<h2>Périmètre</h2><div class="modal" id="thinking" role="dialog" aria-modal="true" aria-labelledby="mt"><div class="mbox">${inner}<div class="wnav"><button class="btn sec" type="button" data-mclose>Continuer le cadrage en attendant</button></div></div></div>`;
}
function drawScope() {
  if (!P) {
    if (analysing()) return thinkingHTML(!scopeModalOff);
    if (!subjectSet() && D?.statut === 'cadrage') return `<h2>Périmètre</h2><div class="gate" id="nosubject"><svg class="i"><use href="#i-warn"/></svg><span>Le sujet n’est pas défini : l’agent ne peut pas chercher les notions. Déposez un document ou écrivez la matière à l’étape « ${esc(L(INTAKE.steps.find(s => s.questions.some(q => q.id === 'B1')).title))} ».</span></div><div class="wnav"><button class="btn" type="button" data-s="${INTAKE.steps.findIndex(s => s.questions.some(q => q.id === 'B1'))}">Définir le sujet</button></div>`;
    return `<h2>Périmètre</h2><p class="why2">L’agent propose les notions dès le dépôt du document, ou à la validation du cadrage si vous avez écrit la matière.</p>`;
  }
  const can = D?.statut === 'perimetre';
  const dis = can ? '' : 'disabled';
  const rows = P.notions.map(n => `<label><input type="checkbox" data-keep="notions:${esc(n.id)}" ${n.garder ? 'checked' : ''} ${dis}><span><b>${esc(n.titre)}</b><small>${esc(n.source)}</small></span></label>` +
    P.prerequis.filter(p => p.notion === n.id).map(p => `<label class="pre"><input type="checkbox" data-keep="prerequis:${esc(p.id)}" ${p.garder ? 'checked' : ''} ${dis}><span>Prérequis : ${esc(p.titre)}<small>${esc(p.source)}</small></span></label>`).join('')).join('');
  const adds = (P.ajouts || []).map((a, i) => `<label><input type="checkbox" checked data-drop="${i}" ${dis}><span>Ajout (${a.type === 'notion' ? 'notion' : 'prérequis'}) : ${esc(a.titre)}<small>à sourcer par l’agent</small></span></label>`).join('');
  const head = `<p class="count">Point de contrôle 2</p><h2>Les notions et les prérequis</h2><p class="why2">${P.sourceProgramme ? 'Source : ' + esc(P.sourceProgramme) + '. ' : ''}Décochez ce qui ne doit pas entrer dans le cours ; ajoutez ce qui manque. Chaque prérequis gardé aura un test, une page de rattrapage et des cartes.</p>`;
  const add = can ? `<div class="addrow"><select id="addtype" aria-label="Type"><option value="notion">Notion</option><option value="prerequis">Prérequis</option></select><input id="addtitle" type="text" aria-label="Notion ou prérequis à ajouter" placeholder="Ajouter une notion ou un prérequis"><button class="btn sec" type="button" id="addbtn">Ajouter</button></div>` : '';
  const end = P.valide ? (D?.statut === 'perimetre-valide' ? commandBox('perimetre-valide', 'Périmètre validé.', 'L’agent rédige le cours, les cartes et l’interro blanche, et les fait relire avant de les déposer ici (20 à 40 minutes).') : '<p class="note">Périmètre validé.</p>')
    : D?.statut === 'cadrage' ? '<p class="note" id="scopelater">Proposition de l’agent, faite au dépôt du document. Vous la validerez juste après le cadrage.</p>'
    : `<div class="wnav"><button class="btn" type="button" id="scopeok" ${can ? '' : 'disabled'}>Valider le périmètre</button></div>`;
  return head + `<div class="scope">${rows}${adds}</div>` + add + end;
}
function drawMain(focus) {
  if (!INTAKE) return;
  const wm = $('#wmain');
  if (!cur) {
    $('#wsteps').innerHTML = '';
    wm.innerHTML = `<div class="empty"><h2>Aucun cours ouvert</h2><p class="why2">Demandez un cours à l’agent dans la conversation : il crée le dossier ici et vous en donne le lien. Vous pouvez aussi commencer seul.</p><button class="btn" type="button" id="startnew">Commencer un cours</button></div>`;
    return;
  }
  if (!loaded.C) { wm.innerHTML = '<p class="note">Chargement du cadrage…</p>'; drawSteps(); return; }
  const steps = INTAKE.steps;
  if (step > SCOPE()) step = 0;
  if (step === OUT()) wm.innerHTML = drawOutputs();
  else if (step === SCOPE()) wm.innerHTML = drawScope();
  else {
    const s = steps[step];
    wm.innerHTML = `<p class="count">Étape ${step + 1} sur ${OUT() + 1}</p><h2>${esc(L(s.heading))}</h2><p class="why2">${esc(L(s.why))}</p>${wizQ(s).map(qHTML).join('')}<div class="wnav">${step ? `<button class="btn sec" type="button" data-s="${step - 1}">Retour</button>` : ''}<button class="btn" type="button" data-s="${step + 1}">Continuer</button></div>`;
  }
  if (!editable() && step <= OUT()) wm.insertAdjacentHTML('afterbegin', `<p class="ro" id="ro">Ce cours est validé : ses réponses et ses sorties sont figées. Pour en essayer d’autres, créez un cours avec « Nouveau cours ».</p>`);
  const oq = openQ() || answeredQ(); if (oq) wm.insertAdjacentHTML('afterbegin', qCardHTML(oq));
  drawSteps();
  if (focus) { wm.focus(); scrollTo({ top: 0 }); }
}
function saveCadrage() {
  const rep = {};
  for (const [k, v] of Object.entries(answers)) if (k !== 'D4' && v !== '' && v != null && !unknownIds.has(k)) rep[k] = String(v);
  if (!rep.A4) rep.A4 = a4Default();
  if ((rep.B1 || 'yes') === 'yes') delete rep.B2;  // one or the other: a document, or the subject's name
  C = { schema: 'cadrage/1', reponses: rep, aCompleter: [...unknownIds].sort(), valide: false, maj: nowIso() };
  if (docs.length && (rep.B1 || 'yes') === 'yes') C.documents = docs;
  save(base() + '/cadrage/courant', C);
}
$('#wmain').addEventListener('change', e => {
  const t = e.target;
  if (t.id === 'f-doc') { const fs = [...t.files]; t.value = ''; uploadDocs(fs); return; }
  if (t.dataset.out) {
    if (!editable()) return;
    const set = new Set(chosenOuts()); t.checked ? set.add(t.dataset.out) : set.delete(t.dataset.out);
    writePlan({ sorties: INTAKE.outputs.map(o => o.key).filter(x => set.has(x)) }); drawMain(); drawSorties(); return;
  }
  if (t.dataset.keep && P) {
    const [list, id] = t.dataset.keep.split(':');
    P = { ...P, [list]: P[list].map(x => x.id === id ? { ...x, garder: t.checked } : x) };
    save(base() + '/perimetre/courant', P); return;
  }
  if (t.dataset.drop !== undefined && P) {
    P = { ...P, ajouts: P.ajouts.filter((_, i) => i !== +t.dataset.drop) };
    save(base() + '/perimetre/courant', P); drawMain(); return;
  }
  const q = INTAKE.steps.flatMap(s => s.questions).find(x => x.id === t.name); if (!q || !editable()) return;
  if (q.id === 'D4') { D4 = t.value; drawStyle(); return; }  // kept in this page only
  answers[q.id] = t.value; unknownIds.delete(q.id);
  saveCadrage(); drawSteps();
  if (q.id === 'A2') drawStyle();
  if (['A2', 'B1'].includes(q.id)) drawMain();
});
for (const ev of ['dragenter', 'dragover']) $('#wmain').addEventListener(ev, e => {
  const z = e.target.closest?.('[data-dropzone]'); if (!z) return;
  e.preventDefault(); z.classList.add('over');
});
$('#wmain').addEventListener('dragleave', e => e.target.closest?.('[data-dropzone]')?.classList.remove('over'));
$('#wmain').addEventListener('drop', e => {
  const z = e.target.closest?.('[data-dropzone]'); if (!z) return;
  e.preventDefault(); z.classList.remove('over'); uploadDocs([...(e.dataTransfer?.files || [])]);
});
$('#wmain').addEventListener('input', e => {
  const t = e.target; if (t.type !== 'text' || !editable()) return;
  answers[t.name] = t.value; unknownIds.delete(t.name); saveCadrage();
});
$('#wmain').addEventListener('click', async e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.id === 'startnew') return newDossier();
  if (b.dataset.pick !== undefined) { $('#f-doc')?.click(); return; }
  if (b.dataset.undoc && editable()) { b.disabled = true; return removeDoc(b.dataset.undoc); }
  if (b.dataset.chip && editable()) {
    const id = b.dataset.chip, x = b.textContent;
    const list = String(answers[id] || '').split(/\s*,\s*/).filter(Boolean);
    answers[id] = (list.includes(x) ? list.filter(y => y !== x) : [...list, x]).join(', ');
    unknownIds.delete(id); saveCadrage(); drawMain(); return;
  }
  if (b.dataset.idk) { unknownIds.add(b.dataset.idk); saveCadrage(); drawMain(); }
  else if (b.dataset.undo) { unknownIds.delete(b.dataset.undo); saveCadrage(); drawMain(); }
  else if (b.dataset.s !== undefined) { step = +b.dataset.s; drawMain(true); }
  else if (b.dataset.resend) { b.disabled = true; await sendCommand(b.dataset.resend, b); drawAll(); }
  else if (b.dataset.mclose !== undefined) { scopeModalOff = true; step = 0; drawMain(true); }
  else if (b.id === 'analyse') { b.disabled = true; await startAnalysis(b); drawMain(); }
  else if (b.id === 'validate') {
    saveCadrage();
    writePlan({ sorties: chosenOuts() });  // the outputs are in the plan before the agent starts, ticked or by default
    await saveNow(base() + '/plan/courant', PL);
    C = { ...C, valide: true, valideLe: nowIso() };
    b.disabled = true;
    try {
      await saveNow(base() + '/cadrage/courant', C);
      D = { ...D, statut: 'cadrage-valide', maj: nowIso(), par: 'page' };
      await saveNow(base(), { statut: 'cadrage-valide', maj: D.maj, par: 'page' }, true);
      await sendCommand('cadrage-valide', b);
    } catch (err) { b.disabled = false; $('#dsave').textContent = 'Validation non enregistrée : ' + (err?.code || err); }
    drawAll(true);
  } else if (b.id === 'reopen') {
    C = { ...C, valide: false }; delete C.valideLe;
    await saveNow(base() + '/cadrage/courant', C);
    D = { ...D, statut: 'cadrage' };
    await saveNow(base(), { statut: 'cadrage', maj: nowIso(), par: 'page' }, true);
    step = 0; drawAll(true);
  } else if (b.id === 'addbtn') {
    const t = $('#addtitle').value.trim(); if (!t) return;
    P = { ...P, ajouts: [...(P.ajouts || []), { type: $('#addtype').value, titre: t.slice(0, 200) }] };
    save(base() + '/perimetre/courant', P); drawMain();
  } else if (b.id === 'scopeok') {
    P = { ...P, valide: true, valideLe: nowIso() };
    b.disabled = true;
    await saveNow(base() + '/perimetre/courant', P);
    D = { ...D, statut: 'perimetre-valide' };
    await saveNow(base(), { statut: 'perimetre-valide', maj: nowIso(), par: 'page' }, true);
    await sendCommand('perimetre-valide', b);
    drawAll(true);
  }
});
$('#wsteps').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { step = +b.dataset.s; drawMain(true); } });

// ---- Style ---------------------------------------------------------------------------------------
// One style per output (the course, the mock exam, the cards), or one for the three ("Même style pour
// les trois", the default). A style is a skin and four settings (styles.py); the user adjusts them
// group by group (Page, Texte, Espacement) and may save the result as a style of their own, kept in
// the database at styles/{key} and offered for every course.
const support = () => PL?.lecture || answers.F2 || '';  // F2, chosen in the layout (plan.lecture); an older Dossier kept it in the cadrage
function recKey() { return `${answers.A2 || ''}|${D4}|${support()}`; }
function drawSupport() {
  const q = INTAKE?.steps.flatMap(s => s.questions).find(x => x.zone === 'style'); const box = $('#support');
  if (!q || !box) return;
  const v = support() || q.default, dis = cur ? '' : 'disabled';
  box.innerHTML = `<h3 class="rh">${esc(L(q.label))}</h3><div class="opts">${q.options.map(([k, lab]) => `<label class="opt"><input type="radio" name="support" value="${esc(k)}" ${v === k ? 'checked' : ''} ${dis}><span>${esc(L(lab))}</span></label>`).join('')}</div>`;
}
$('#support').addEventListener('change', e => {
  if (e.target.name !== 'support' || !cur) return;
  writePlan({ lecture: e.target.value, confirme: false }); drawStyle();
});
function recommendation() { return STY?.[LANG]?.recommendations?.[recKey()] || STY?.[LANG]?.recommendations?.['|pass|'] || null; }
let pvView = 'course', pvPage = 1, pv = null, pvToken = 0;
const OBJ = { course: 'cours', mock: 'interro', card: 'cartes' };
const OBJ_NAME = { cours: 'le cours', interro: 'l’interro blanche', cartes: 'les cartes' };
let MINE = [];  // the user's own styles: [{key, nom, base, valeurs}]
const linked = () => PL?.lie !== false;
const firstChoice = () => recommendation()?.values || STY?.[LANG].styles[0].values;
// The style of an output: its own when the outputs are not linked, else the plan's.
// The fine settings (margins, leading, accent) at their first value keep the page as before them: a
// style saved before they existed gets these values (styles.py, FINE).
const FINE = ['margins', 'leading', 'accent'];
const fineDefaults = () => STY ? Object.fromEntries(FINE.map(k => [k, STY[LANG].settings[k][0]])) : {};
function styleFor(obj) {
  const own = !linked() && PL?.objets?.[obj];
  const st = own ? own : { valeurs: PL?.valeurs || firstChoice(), base: PL?.base || recommendation()?.base || 'standard', style: PL?.perso };
  return st.valeurs ? { ...st, valeurs: { ...fineDefaults(), ...st.valeurs } } : st;
}
const curObj = () => OBJ[pvView];
const choice = (obj = curObj()) => styleFor(obj).valeurs;
const baseKey = (obj = curObj()) => styleFor(obj).base || 'standard';
function writePlan(patch) {
  const rec = recommendation();
  PL = { schema: 'plan/1', valeurs: firstChoice(), base: recommendation()?.base || 'standard', sorties: PL?.sorties || INTAKE.outputs.filter(o => o.minimum).map(o => o.key), confirme: false, ...(PL || {}), ...patch, maj: nowIso() };
  if (rec) PL.recommande = { base: rec.base, valeurs: rec.values, style: rec.style };
  const named = STY[LANG].styles.find(s => Object.keys(s.values).every(k => s.values[k] === PL.valeurs[k]));
  PL.style = named ? named.key : 'custom';
  if (PL.perso === undefined) delete PL.perso;
  if (cur) save(base() + '/plan/courant', PL);
}
// Give an output a style: every output when they are linked.
function setStyle(obj, valeurs, base, perso) {
  const st = { valeurs: { ...valeurs }, base, ...(perso ? { style: perso } : {}) };
  if (linked()) writePlan({ valeurs: st.valeurs, base, perso: perso || undefined, objets: undefined, confirme: false });
  else {
    const objets = { ...(PL?.objets || {}), [obj]: st };
    writePlan({ objets, confirme: false, ...(obj === 'cours' ? { valeurs: st.valeurs, base, perso: perso || undefined } : {}) });
  }
  if (PL) { delete PL.confirmeLe; if (!PL.objets) delete PL.objets; }
}
const same = (a, b) => Object.keys(a).every(k => a[k] === b[k]);
function styleLabelFor(S, base, perso) {
  const cat = STY[LANG];
  const mine = MINE.find(m => same(m.valeurs, S));
  if (mine) return mine.nom;
  const m = cat.styles.find(s => same(s.values, S));
  if (m) return m.name;
  if (perso) return perso;
  const b = cat.styles.find(s => s.key === (base || baseKey())) || cat.styles[0];
  return cat.labels.custom.replace('{style}', b.name);
}
// A small drawing of the style: the skin's accent, a box, the writing lines.
const SKINS = { basic: ['#1d5bd8', '#eef3fe', 'Helvetica, Arial, sans-serif'], lisible: ['#6a3fd0', '#f3effc', '"Atkinson Hyperlegible", sans-serif'],
  clean: ['#0f766e', '#e7f6f2', 'Helvetica, Arial, sans-serif'], encre: ['#16181d', '#f1f1f1', 'Helvetica, Arial, sans-serif'],
  encyclo: ['#7a1f1f', '#f6f2ea', '"TeX Gyre Termes", "Times New Roman", serif'] };
const thumb = v => { const [acc, tint] = SKINS[v.skin] || SKINS.basic; return `<span class="thumb ${v.support === 'tablet' ? 'wide' : ''}" aria-hidden="true"><i class="h" style="background:${acc}"></i><i></i><i class="bx" style="border-color:${acc};background:${tint}"></i><i></i><i style="background:none;border-bottom:1px solid #b9bdc6;height:4px"></i></span>`; };
function railItem(key, name, desc, values, on, extra = '') {
  return `<button type="button" role="radio" class="preset" aria-checked="${on}" data-p="${esc(key)}">${thumb(values)}<span><b>${esc(name)}${extra}</b>${desc ? `<small>${esc(desc)}</small>` : ''}<small class="pc" data-pc="${esc(key)}">${countText(values)}</small></span></button>`;
}
function drawStyle() {
  drawSupport();
  if (!STY) return;
  const cat = STY[LANG], lab = cat.labels, rec = recommendation(), obj = curObj(), S = choice(obj), st = styleFor(obj);
  const exact = cat.styles.find(s => same(s.values, S)), mine = MINE.find(m => same(m.valeurs, S));
  $('#squestion').textContent = lab.question;
  $('#presets').innerHTML = cat.styles.map(s => {
    const tag = rec && rec.base === s.key ? `<span class="tag">${rec.custom ? 'proche de la proposition' : 'proposé'}</span>` : '';
    return railItem(s.key, s.name, s.description, s.values, !mine && exact?.key === s.key, tag);
  }).join('');
  $('#mine').innerHTML = MINE.map(m => `<div class="mineit">${railItem('mine:' + m.key, m.nom, '', m.valeurs, mine?.key === m.key)}<button type="button" class="del" data-del="${esc(m.key)}" aria-label="Supprimer le style ${esc(m.nom)}">${icon('i-x')}</button></div>`).join('');
  $('#mineempty').hidden = MINE.length > 0;
  // the outputs
  $$('#pvtabs button').forEach(b => {
    const o = OBJ[b.dataset.v], s2 = styleFor(o);
    b.setAttribute('aria-selected', String(b.dataset.v === pvView));
    b.querySelector('small').textContent = styleLabelFor(s2.valeurs, s2.base, s2.style);
  });
  $('#lie').checked = linked();
  // the panel: the style of this output and its settings, group by group
  const name = styleLabelFor(S, st.base, st.style);
  $('#pname').textContent = name;
  const desc = mine ? `Votre style, d’après ${cat.styles.find(s => s.key === mine.base)?.name || 'Standard'}.` : exact ? exact.description : 'Un style de départ dont vous avez changé des réglages.';
  $('#pdesc').textContent = desc;
  $('#papplies').textContent = linked() ? 'S’applique au cours, à l’interro blanche et aux cartes.' : `S’applique à ${OBJ_NAME[obj]} seulement.`;
  const groups = obj === 'cartes' ? [{ key: 'text', settings: ['skin'] }] : cat.groups;
  $('#groups').innerHTML = groups.map(g => `<fieldset class="grp"><legend>${esc(lab.groups[g.key])}</legend>${g.settings.map(k => {
    const vals = cat.settings[k], axis = lab.axes[k] || k;
    if (k === 'skin') return `<label class="row"><span>${esc(axis)}</span><select data-a="skin">${vals.map(v => `<option value="${esc(v)}" ${S.skin === v ? 'selected' : ''}>${esc(lab.skins?.[v] || v)}</option>`).join('')}</select></label>`;
    // a black-and-white skin (N&B condensé) has no accent colour: the choice is not offered
    if (k === 'accent' && (cat.monochrome || []).includes(S.skin)) return '';
    if (k === 'accent') return `<div class="row" role="radiogroup" aria-label="${esc(axis)}"><span>${esc(axis)}</span><div class="seg2 acc">${vals.map(v => `<button type="button" role="radio" data-a="accent" data-val="${esc(v)}" aria-checked="${S.accent === v}">${cat.accents?.[v] ? `<i class="sw" style="background:${cat.accents[v]}" aria-hidden="true"></i>` : ''}${esc(lab.values.accent?.[v] || v)}</button>`).join('')}</div></div>`;
    return `<div class="row" role="radiogroup" aria-label="${esc(axis)}"><span>${esc(axis)}</span><div class="seg2">${vals.map(v => `<button type="button" role="radio" data-a="${k}" data-val="${esc(v)}" aria-checked="${S[k] === v}">${esc(k === 'size' ? v.replace('.', ',') : (lab.values[k]?.[v] || v))}</button>`).join('')}</div></div>`;
  }).join('')}</fieldset>`).join('') + (obj === 'cartes' ? '<p class="note">Dans Anki, seuls la police et les couleurs suivent le style : la taille du texte reste celle de l’appareil.</p>' : '');
  const la = leadingAdvice(S);  // shown at once; the render adds the engine's own advice
  if (la || $('#advicetext').textContent.startsWith('Interligne')) { $('#advice').classList.toggle('on', !!la); $('#advicetext').textContent = la; }
  const b = cat.styles.find(s => s.key === (mine?.base || st.base)) || cat.styles[0];
  const back = $('#reset'); back.hidden = !!exact || !!mine; back.textContent = `Revenir à « ${b.name} »`; back.dataset.p = b.key;
  $('#sname').value = $('#sname').value || '';
  const conf = $('#confirm');
  conf.disabled = !cur || !!PL?.confirme;
  conf.textContent = PL?.confirme ? 'Style confirmé' : 'Confirmer ce style';
  $('#tocadrage').hidden = !PL?.confirme;
  const recNote = rec && rec.custom ? `Proposition d’après le cadrage : ${rec.label} (${Object.entries(rec.changes).map(([k, v]) => `${lab.axes[k] || k} ${lab.values[k]?.[v] || v}`).join(', ')}).` : '';
  $('#pvwhat').textContent = (M ? 'Trois pages types de votre cours, rendues par le même moteur que le fichier téléchargé ; le nombre de pages vaut pour le cours entier.' : 'Trois pages types du cours d’exemple : votre cours n’est pas encore généré.') + (recNote ? ' ' + recNote : '');
  schedulePreview();
}
$('#presets').addEventListener('click', e => {
  const b = e.target.closest('.preset'); if (!b) return;
  const s = STY[LANG].styles.find(x => x.key === b.dataset.p);
  setStyle(curObj(), s.values, s.key); drawStyle(); drawMain();
});
$('#mine').addEventListener('click', async e => {
  const del = e.target.closest('.del');
  if (del) {
    const m = MINE.find(x => x.key === del.dataset.del);
    if (!del.dataset.armed) { del.dataset.armed = '1'; del.setAttribute('aria-label', `Confirmer la suppression de ${m.nom}`); del.classList.add('armed'); setTimeout(() => { delete del.dataset.armed; del.classList.remove('armed'); }, 4000); return; }
    await db.doc('styles/' + m.key).delete(); return;
  }
  const b = e.target.closest('.preset'); if (!b) return;
  const m = MINE.find(x => 'mine:' + x.key === b.dataset.p);
  setStyle(curObj(), m.valeurs, m.base, m.nom); drawStyle(); drawMain();
});
$('#groups').addEventListener('click', e => {
  const b = e.target.closest('button[data-a]'); if (!b) return;
  setStyle(curObj(), { ...choice(), [b.dataset.a]: b.dataset.val }, baseKey()); drawStyle(); drawMain();
});
$('#groups').addEventListener('change', e => {
  const k = e.target.dataset.a; if (!k) return;
  const next = { ...choice(), [k]: e.target.value };
  if (k === 'skin' && (STY[LANG].monochrome || []).includes(next.skin)) next.accent = fineDefaults().accent;  // black and white
  setStyle(curObj(), next, baseKey()); drawStyle(); drawMain();
});
$('#reset').addEventListener('click', e => { const s = STY[LANG].styles.find(x => x.key === e.target.dataset.p); setStyle(curObj(), s.values, s.key); drawStyle(); drawMain(); });
$('#lie').addEventListener('change', e => {
  if (e.target.checked) { const c = styleFor('cours'); writePlan({ lie: true, objets: undefined, valeurs: c.valeurs, base: c.base, confirme: false }); delete PL.objets; }
  else { const c = styleFor('cours'); writePlan({ lie: false, objets: { cours: c, interro: { ...c }, cartes: { ...c } }, confirme: false }); }
  drawStyle(); drawMain();
});
$('#ssave').addEventListener('click', async () => {
  const nom = $('#sname').value.trim().slice(0, 40), msg = $('#smsg');
  if (!nom) { msg.textContent = 'Donnez un nom au style.'; $('#sname').focus(); return; }
  const key = nom.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40) || 'style';
  await db.doc('styles/' + key).set({ schema: 'style/1', nom, base: baseKey(), valeurs: { ...choice() }, cree: nowIso() });
  setStyle(curObj(), choice(), baseKey(), nom);
  $('#sname').value = ''; msg.textContent = `Style « ${nom} » enregistré : il est proposé pour tous vos cours.`;
});
$('#confirm').addEventListener('click', () => { writePlan({ confirme: true, confirmeLe: nowIso() }); drawStyle(); drawMain(); });
$('#pvtabs').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { pvView = b.dataset.v; pvPage = 1; drawStyle(); } });
function watchMine() { db.collection('styles').onSnapshot(s => { MINE = s.docs.map(d => ({ key: d.id, ...d.data() })).filter(m => m.valeurs).sort((a, b) => a.nom.localeCompare(b.nom)); drawStyle(); }); }

// ---- the engine and the preview ------------------------------------------------------------------
let engine = null;
function startEngine() {
  if (engine) return engine;
  engine = createEngine(p => {
    const box = $('#pv');
    if (p.done || !box.querySelector('.progress')) { if (p.done) return; box.innerHTML = '<div><p class="note" id="engmsg"></p><div class="progress"><i id="engbar"></i></div></div>'; }
    $('#engbar').style.width = Math.round(100 * p.received / p.total) + '%';
    $('#engmsg').textContent = `Chargement du moteur de rendu : ${(p.received / 1e6).toFixed(0)} sur ${(p.total / 1e6).toFixed(0)} Mo (${p.what})`;
  });
  engine.ready.catch(err => { $('#pv').innerHTML = `<div class="diag err">Le moteur de rendu n’a pas pu démarrer : ${esc(err?.message || err)}</div>`; });
  return engine;
}
function sourceDir() {
  if (M && compDir) return compDir;
  return LANG === 'fr' ? '/w/skill/examples/fractions-fr/Components' : '/w/skill/examples/ddd-en/Components';
}
let pvTimer = 0;
function schedulePreview() {
  if ($('#v-style').hidden) return;
  clearTimeout(pvTimer); pvTimer = setTimeout(preview, 250);
}
function renderOptions(S) {
  const o = { support: S.support, size: S.size, density: S.density, writing: S.writing }, d = fineDefaults();
  for (const k of FINE) if (S[k] && S[k] !== d[k]) o[k] = S[k];  // left alone: the page as before them
  return [S.skin, o];
}
// A line height under 1.4 for a reader under 16 or who struggles: advice, never a block (scenario 2).
function leadingAdvice(S) {
  if (!['1.2', '1.3'].includes(S.leading)) return '';
  const why = [];
  if (['8-11', '12-15'].includes(answers.A2)) why.push('l’apprenant a moins de 16 ans');
  if (D4 === 'struggling') why.push('l’apprenant est en difficulté');
  if (S.skin === 'lisible') why.push('l’habillage « Lisible » est fait pour les lecteurs en difficulté');
  return why.length ? `Interligne ${S.leading.replace('.', ',')} déconseillé ici : ${why.join(' ; ')}. Choisissez 1,4 ou 1,5. Le rendu continue.` : '';
}
// Pages of each style, measured by the same engine on the same source (the course once written,
// the example before): the exact effect of a choice on the number of pages.
const pageCache = new Map();
function pvSource() { return pvView === 'card' ? null : sourceDir() + (pvView === 'mock' ? '/mock-exam.md' : '/course.md'); }
function pageKey(S) { const md = pvSource(); return md && md + '|' + JSON.stringify(renderOptions(S)); }
function unit(S, n) { return S.support === 'tablet' ? `${n} écran${n > 1 ? 's' : ''}` : `${n} page${n > 1 ? 's' : ''}`; }
function countText(S) { const n = pageCache.get(pageKey(S)); return n ? unit(S, n) : (pvSource() ? 'pages : calcul…' : ''); }
function deltaText(S) {
  const n = pageCache.get(pageKey(S)), b = STY[LANG].styles.find(x => x.key === baseKey()) || STY[LANG].styles[0];
  if (!n || same(b.values, S)) return '';
  const m = pageCache.get(pageKey(b.values)); if (!m) return '';
  const d = n - m; return d === 0 ? ` · autant que ${b.name}` : ` · ${Math.abs(d)} de ${d > 0 ? 'plus' : 'moins'} que ${b.name} (${unit(b.values, m)})`;
}
async function countPresets(eng, token) {
  const all = STY[LANG].styles.map(s => [s.key, s.values]).concat(MINE.map(m => ['mine:' + m.key, m.valeurs]));
  for (const [key, S2] of all) {
    const k = pageKey(S2);
    if (!k || pageCache.has(k)) continue;
    const r = await eng.render(pvSource(), ...renderOptions(S2));
    if (token !== pvToken) return;
    if (r.code === 0) pageCache.set(k, r.info.pages);
    const el = document.querySelector(`[data-pc="${CSS.escape(key)}"]`); if (el) el.textContent = countText(S2);
  }
  for (const [key, S2] of all) { const el = document.querySelector(`[data-pc="${CSS.escape(key)}"]`); if (el) el.textContent = countText(S2); }
  const d = $('#pvfactsd'); if (d) d.textContent = deltaText(choice());
}
async function preview() {
  const token = ++pvToken, eng = startEngine(), S = choice();
  try { await eng.ready; } catch { return; }
  if (token !== pvToken) return;
  await ensureComponents();
  const dir = sourceDir();
  if (pvView === 'card') return drawCard(dir, token);
  const md = pvSource();
  if (!(await eng.exists(md))) { $('#pv').innerHTML = '<p class="note">Pas d’interro blanche dans ce dossier.</p>'; $('#thumbs').innerHTML = ''; $('#pvfacts').textContent = ''; return; }
  $('#pvfacts').textContent = 'Rendu en cours…';
  const [skin, opts] = renderOptions(S);
  const t0 = performance.now();
  const r = await eng.render(md, skin, opts);
  if (r.code === 0 && M && pvView === 'course') pdfDone = { pages: r.info.pages, ms: performance.now() - t0, at: nowIso() };
  if (token !== pvToken) return;
  const adv = [leadingAdvice(S), ...(r.out || '').split('\n').filter(l => l.startsWith('advice:') && !l.includes('line height')).map(l => l.slice(7).trim())].filter(Boolean);
  $('#advice').classList.toggle('on', adv.length > 0); $('#advicetext').textContent = adv.join(' ');
  if (r.code !== 0) { $('#pv').innerHTML = `<div class="diag err">${esc(r.out)}</div>`; $('#thumbs').innerHTML = ''; $('#pvfacts').textContent = ''; return; }
  pv?.destroy(); pv = await pdfPages(r.pdf);
  // the standard pages: the start of the notions section (by its title, else the third section)
  const per = r.info.per_section || [];
  const ix = Math.max(0, per.findIndex(([n, t]) => n >= 0 && /notion|concept/i.test(t)));
  const at = per.findIndex(([n]) => n === 2), cut = ix > 0 ? ix : at > 0 ? at : 0;
  pvPage = Math.min(Math.max(1, pv.count - 2), 1 + per.slice(0, cut).reduce((a, x) => a + x[2], 0));
  await drawPage(token);
  const n = r.info.pages;
  pageCache.set(pageKey(S), n);
  $('#pvfacts').innerHTML = esc(`${styleLabelFor(S)} · ` + (S.support === 'tablet' ? `${n} écrans, à lire sur tablette` : `${n} pages A4, soit ${Math.ceil(n / 2)} feuilles en recto verso`) + (M ? '' : ' (sur le cours d’exemple)')) + '<span id="pvfactsd"></span>';
  $('#pvfactsd').textContent = deltaText(S);
  const th = $('#thumbs'); th.innerHTML = '';
  // no thumbnails: the three standard pages are the preview (spike A, 16/12)
  countPresets(eng, token);
}
// Three standard pages side by side (from the first notion page), in a view that pans and zooms.
let ZV = null;
function zoomView() {
  if (ZV) return ZV;
  const vp = $('#stage'), c = $('#pv'), v = { x: 0, y: 0, z: 1 };
  vp.insertAdjacentHTML('beforeend', '<div class="zoom"><button type="button" data-z="-" aria-label="Zoom arrière">−</button><span></span><button type="button" data-z="+" aria-label="Zoom avant">+</button><button type="button" data-z="fit">Ajuster</button></div>');
  const out = vp.querySelector('.zoom span');
  const apply = () => { c.style.transform = `translate(${v.x}px,${v.y}px) scale(${v.z})`; out.textContent = Math.round(v.z * 100) + ' %'; };
  const at = (f, px, py) => { const z = Math.min(4, Math.max(.15, v.z * f)); v.x = px - (px - v.x) * z / v.z; v.y = py - (py - v.y) * z / v.z; v.z = z; apply(); };
  const fit = () => { const w = c.scrollWidth, h = c.scrollHeight; if (!w || !vp.clientWidth) return; v.z = Math.min(vp.clientWidth / w, vp.clientHeight / h, 1.2); v.x = (vp.clientWidth - w * v.z) / 2; v.y = Math.max(0, (vp.clientHeight - h * v.z) / 2); apply(); };
  vp.addEventListener('wheel', e => { e.preventDefault(); const r = vp.getBoundingClientRect(); at(Math.exp(-e.deltaY * (e.ctrlKey ? .01 : .0015)), e.clientX - r.left, e.clientY - r.top); }, { passive: false });
  const pts = new Map(); let last = null, pinch = null;
  vp.addEventListener('pointerdown', e => { if (e.target.closest('.zoom')) return; vp.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); vp.classList.add('drag'); last = [e.clientX, e.clientY]; });
  vp.addEventListener('pointermove', e => {
    if (!pts.has(e.pointerId)) return; pts.set(e.pointerId, [e.clientX, e.clientY]);
    if (pts.size === 2) { const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]), r = vp.getBoundingClientRect(); if (pinch) at(d / pinch, (a[0] + b[0]) / 2 - r.left, (a[1] + b[1]) / 2 - r.top); pinch = d; return; }
    v.x += e.clientX - last[0]; v.y += e.clientY - last[1]; last = [e.clientX, e.clientY]; apply();
  });
  const up = e => { pts.delete(e.pointerId); if (pts.size < 2) pinch = null; if (!pts.size) vp.classList.remove('drag'); const p = [...pts.values()][0]; if (p) last = p; };
  vp.addEventListener('pointerup', up); vp.addEventListener('pointercancel', up);
  vp.addEventListener('dblclick', fit);
  vp.tabIndex = 0;
  vp.addEventListener('keydown', e => { const m = [vp.clientWidth / 2, vp.clientHeight / 2]; if (e.key === '+' || e.key === '=') at(1.25, ...m); else if (e.key === '-') at(.8, ...m); else if (e.key === '0') fit(); });
  vp.querySelector('.zoom').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.z === 'fit') fit(); else at(b.dataset.z === '+' ? 1.25 : .8, vp.clientWidth / 2, vp.clientHeight / 2); });
  addEventListener('resize', fit);
  ZV = { fit, v, apply }; return ZV;
}
async function drawPage(token) {
  const box = $('#pv'); box.innerHTML = '';
  const last = Math.min(pv.count, pvPage + 2);
  for (let i = pvPage; i <= last; i++) {
    const cv = document.createElement('canvas'); cv.setAttribute('role', 'img'); cv.setAttribute('aria-label', `Page ${i} de l’aperçu`);
    box.append(cv);
    if (token !== pvToken) return;
    await pv.draw(i, cv, 620);
  }
  if (token === pvToken) zoomView().fit();
  $$('#thumbs button').forEach(b => b.setAttribute('aria-current', String(+b.dataset.page === pvPage)));
}
$('#thumbs').addEventListener('click', e => { const b = e.target.closest('button'); if (b && pv) { pvPage = +b.dataset.page; drawPage(pvToken); } });
async function drawCard(dir, token) {
  let cards = null;
  try { cards = JSON.parse(await engine.readText(dir + '/cards.json')); } catch {}
  if (token !== pvToken) return;
  const c = cards?.cards?.[0], [acc, , ff] = SKINS[choice().skin] || SKINS.basic;
  $('#thumbs').innerHTML = '';
  $('#pv').innerHTML = c ? `<div class="card" style="font-family:${ff};--cacc:${acc}"><div>${esc(c.front)}</div><hr><div>${esc(c.back)}</div>${c.extra ? `<small>${esc(c.extra)}</small>` : ''}</div>` : '<p class="note">Pas de cartes dans ce dossier.</p>';
  $('#pvfacts').textContent = cards ? `${cards.cards.length} cartes, dans la police et les couleurs du style. Dans Anki, la taille du texte suit les réglages de l’appareil ; les formules s’affichent avec MathJax.` : '';
}

// ---- Components deposited by the agent -------------------------------------------------------------
let compLoading = null, compLoadingFor = null;
// One load at a time, for the open Dossier only. A load started for another Dossier (the page opened
// on the demo, then the user picked their course) never sets M and compDir for the one now open: that
// race served the demo course under the user's name (2026-12-15).
const wantDir = () => (D?.version && cur ? `/w/d/${cur}/v${D.version}` : null);
async function ensureComponents() {
  let want = wantDir();
  if (!want || compDir === want) return;
  if (compLoading && compLoadingFor !== want) await compLoading.catch(() => {});
  want = wantDir();
  if (!want || compDir === want) return;
  if (compLoading && compLoadingFor === want) return compLoading;
  const path = `${base()}/composants/v${D.version}`, version = D.version, partBase = base();
  compLoadingFor = want;
  compLoading = (async () => {
    const eng = startEngine(); await eng.ready;
    const ms = await db.doc(path).get();
    if (!ms.exists) return;
    const man = ms.data();
    if (man.transport === 'fichier') {
      const r = await fetch('./' + man.fichier);
      if (!r.ok) throw new Error(`${man.fichier}: HTTP ${r.status}`);
      await eng.unpack(await r.text(), want);
    } else {
      const parts = [];
      for (let i = 0; i < man.parties; i++) {
        const s = await db.doc(`${partBase}/composants/v${version}-${String(i).padStart(3, '0')}`).get();
        if (!s.exists) throw new Error(`partie ${i} absente : la version ${version} est peut-être encore en cours de dépôt`);
        parts.push(s.data().texte);
      }
      await eng.join(man, parts, want);
    }
    if (wantDir() === want) { M = man; compDir = want; }  // still the open Dossier
  })().catch(err => { $('#diag').hidden = false; $('#diag').className = 'diag err'; $('#diag').textContent = 'Le cours déposé n’a pas pu être lu : ' + (err?.message || err); }).finally(() => { compLoading = null; compLoadingFor = null; });
  return compLoading;
}

// ---- Sorties -------------------------------------------------------------------------------------
function drawSorties() {
  if (!INTAKE) return;
  const chosen = chosenOuts();
  $('#uses').innerHTML = `<ul class="chosen">${chosen.map(k => { const o = INTAKE.outputs.find(x => x.key === k); return `<li><b>${esc(L(o?.use || k))}</b> <small>${esc(L(o?.what || ''))}</small></li>`; }).join('')}</ul>`
    + (editable() ? `<p class="note">Choisies au Cadrage. <a href="#cadrage" data-goout>Les changer</a> (possible jusqu’à la validation du cadrage).</p>` : '<p class="note">Choisies au Cadrage et figées à sa validation.</p>');
  const has = !!D?.version && ['a-relire', 'relu', 'livre'].includes(D.statut);
  const files = [['course', 'Cours, PDF'], ['mock', 'Interro blanche, PDF'], ['answers', 'Corrigé de l’interro, PDF'], ['deck', 'Cartes Anki (.apkg dans un .zip)'], ['components', 'Composants, .zip']];
  $('#dl').innerHTML = files.map(([k, t]) => `<button class="btn sec" type="button" data-file="${k}" ${has && downloads ? '' : 'disabled'}><svg class="i"><use href="#i-down"/></svg>${esc(t)}</button>`).join('');
  $('#filesnote').textContent = !downloads ? 'Le téléchargement n’est pas disponible dans cette vue (ouvrez l’Atelier dans claude.ai, connecté).'
    : has ? `Version ${D.version} déposée par l’agent. Chaque fichier est rendu ici, ${PL?.confirme ? 'dans la mise en forme confirmée' : 'dans la mise en forme proposée (non confirmée : voyez l’étape 4, Mise en forme)'}.` : 'Disponibles quand l’agent aura généré et fait relire le cours, et que vous aurez choisi la mise en forme.';
  $('#relu').innerHTML = D?.statut === 'a-relire' ? `<div class="wnav"><button class="btn" type="button" id="reluok">J’ai relu le cours</button></div>` : D?.statut === 'relu' ? '<p class="note">Relu. Une erreur trouvée plus tard : dites-la à l’agent dans la conversation, il corrige et redépose.</p>' : '';
}
$('#uses').addEventListener('click', e => { if (e.target.closest('[data-goout]')) { step = OUT(); drawMain(); } });
const NAMES = { course: ['course.md', 'Course.pdf'], mock: ['mock-exam.md', 'MockExam.pdf'], answers: ['mock-exam-answers.md', 'MockExam_Answers.pdf'] };
document.querySelector('#v-fichiers').addEventListener('click', async e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.id === 'reluok') {
    b.disabled = true; D = { ...D, statut: 'relu' };
    await saveNow(base(), { statut: 'relu', maj: nowIso(), par: 'page' }, true); drawAll(); return;
  }
  const k = b.dataset.file; if (!k) return;
  const diag = $('#diag'); diag.hidden = false; diag.className = 'diag'; diag.textContent = 'Préparation du fichier…';
  b.disabled = true;
  try {
    const eng = startEngine(); await eng.ready; await ensureComponents();
    if (!compDir || compDir !== wantDir()) throw new Error('le cours déposé n’est pas lisible');
    const stem = `${M.date}_${M.sujet}_`;
    let data, name;
    if (NAMES[k]) {
      const [skin, opts] = renderOptions(choice(k === 'course' ? 'cours' : 'interro'));
      const md = `${compDir}/${NAMES[k][0]}`;
      if (!(await eng.exists(md))) throw new Error(`${NAMES[k][0]} absent de la version déposée`);
      const t0 = performance.now();
      const r = await eng.render(md, skin, opts);
      if (r.code === 0 && k === 'course') pdfDone = { pages: r.info.pages, ms: performance.now() - t0, at: nowIso() };
      if (r.code !== 0) { diag.className = 'diag err'; diag.textContent = `Le rendu s’est arrêté. Copiez ce message à l’agent dans la conversation :\n${r.out}`; return; }
      data = r.pdf; name = stem + NAMES[k][1];
    } else if (k === 'deck') {
      const apkgName = stem + 'Deck.apkg';
      const r = await eng.deck(`${compDir}/cards.json`, '/w/' + apkgName, choice('cartes').skin);
      if (r.code !== 0) { diag.className = 'diag err'; diag.textContent = `Le paquet Anki n’a pas pu être construit. Copiez ce message à l’agent :\n${r.out}`; return; }
      data = await eng.zipOne('/w/' + apkgName, apkgName); name = stem + 'Deck.zip';
    } else {
      const head = await eng.header(choice('cours'), baseKey('cours'));
      data = await eng.zipComponents(compDir, 'Components', head); name = stem + 'Components.zip';
    }
    const res = await downloads.save({ filename: name, data: new Blob([data]) });
    diag.textContent = res?.status === 'saved' ? `Enregistré : ${name}` + (k === 'deck' ? '. Ouvrez le .zip : le fichier .apkg à l’intérieur s’ouvre avec Anki.' : '') : `Envoyé : ${name}`;
  } catch (err) {
    diag.className = 'diag' + (err?.code === 'declined' ? '' : ' err');
    diag.textContent = err?.code === 'declined' ? 'Téléchargement annulé.' : 'Échec : ' + (err?.message || err?.code || err);
  } finally { b.disabled = false; }
});


// ---- Suivi: who works, and how -------------------------------------------------------------------
// The steps and their nature (ia: Claude searches or writes; calc: a program; you) come from
// templates/steps.json; the agent adds one event per step to dossiers/{id}/journal (dossier.py event).
// The page never guesses progress: no percentage, only the last real event and its age.
const STALE_MIN = 10;
const KB = { ia: ['k-ia', 'i-spark'], calc: ['k-calc', 'i-chip'], you: ['k-you', 'i-person'] };
const icon = id => `<svg class="i"><use href="#${id}"/></svg>`;
const kb = nature => `<span class="kb ${KB[nature][0]}">${icon(KB[nature][1])}${esc(L(STEPS.natures[nature]))}</span>`;
const allSteps = () => STEPS.groups.flatMap(g => g.steps);
const minutesSince = iso => Math.max(0, Math.floor((Date.now() - new Date(iso).getTime()) / 60000));
const ORDER = ['cadrage', 'cadrage-valide', 'perimetre', 'perimetre-valide', 'redaction', 'a-relire', 'relu', 'livre'];
const atLeast = st => ORDER.indexOf(D?.statut || 'cadrage') >= ORDER.indexOf(st);
function stepState(key) {
  const evs = J.filter(e => e.etape === key), last = evs[evs.length - 1];
  const fromJournal = last ? (last.etat === 'fait' ? 'done' : last.etat === 'erreur' ? 'err' : last.etat === 'attente' ? 'wait' : 'cur') : null;
  switch (key) {
    case 'cad': return C?.valide ? 'done' : D?.statut === 'cadrage' ? 'wait' : 'todo';
    case 'sty': return PL?.confirme ? 'done' : atLeast('a-relire') ? 'wait' : 'todo';
    case 'per': return P?.valide ? 'done' : D?.statut === 'perimetre' ? 'wait' : 'todo';
    case 'pdf': return pdfDone ? 'done' : atLeast('a-relire') ? 'todo' : 'todo';
    case 'hum': return atLeast('relu') ? 'done' : D?.statut === 'a-relire' ? 'wait' : 'todo';
  }
  const g = STEPS.groups.find(x => x.steps.some(st => st.key === key));
  // A round is over once the Dossier moved past it: its steps are done even if an event was missed.
  if (g?.key === 'tour1' && atLeast('perimetre')) return fromJournal === 'err' ? 'err' : 'done';
  if (g?.key === 'tour2' && atLeast('a-relire')) return fromJournal === 'err' ? 'err' : 'done';
  return fromJournal || 'todo';
}
function drawSuivi() {
  if (!STEPS) return;
  const lastOf = {};
  J.forEach(e => { lastOf[e.etape] = e; });
  if (pdfDone) lastOf.pdf = { detail: `${pdfDone.pages} pages compilées ici en ${(pdfDone.ms / 1000).toFixed(1).replace('.', ',')} s.`, a: pdfDone.at };
  $('#svlist').innerHTML = STEPS.groups.filter(g => !['page', 'end'].includes(g.key)).map(g => `<li class="grp"><b>${esc(L(g.title))}</b><span>${esc(L(g.sub))}</span></li>` + g.steps.map(st => {
    const state = stepState(st.key), e = lastOf[st.key];
    const dot = state === 'done' ? '<svg viewBox="0 0 24 24"><path d="m6 12.5 4 4 8-9"/></svg>' : state === 'err' ? '<svg viewBox="0 0 24 24"><path d="m7 7 10 10M17 7 7 17"/></svg>' : state === 'cur' ? '<span class="pulse"></span>' : '';
    return `<li class="st ${state}"><span class="dot">${dot}</span><span><b>${esc(L(st.name))}</b><small>${esc(L(st.what))}</small>${e ? `<span class="det">${state === 'err' ? 'Erreur : ' : ''}${esc(e.detail)}</span>` : ''}</span><span class="meta">${kb(st.nature)}<span class="where">${st.where === 'page' ? 'dans cette page' : 'dans la conversation'}${e?.a ? ' · ' + esc(hhmm(e.a)) : ''}</span></span></li>`;
  }).join('')).join('');
  $('#svjournal').innerHTML = J.slice(-20).reverse().map(e => {
    const st = allSteps().find(x => x.key === e.etape);
    return `<li>${esc(hhmm(e.a))} · ${esc(L(st?.name) || e.etape)} : ${esc(e.detail)}</li>`;
  }).join('') || '<li>Aucun événement pour l’instant.</li>';
  const ex = $('#svechanges'); if (ex) ex.innerHTML = exchangesHTML();
  const now = $('#svnow');
  if (!D) { now.className = 'svnow'; now.innerHTML = '<h2>Aucun cours ouvert</h2>'; return; }
  const st = D.statut, agentTurn = ['cadrage-valide', 'perimetre-valide', 'redaction'].includes(st);
  const last = J[J.length - 1];
  const since = [last?.a, D.commande?.le].filter(Boolean).sort().pop();
  const quiet = since ? minutesSince(since) : 0;
  let cls = 'you', html;
  const oq = openQ();
  if (oq) html = `<h2>À vous : l’agent vous pose une question</h2>${qCardHTML(oq)}`;
  else if (st === 'cadrage') html = `<h2>À vous : finissez le cadrage</h2><p>Décrivez le sujet et choisissez les sorties. L’agent ne commence qu’après votre validation.</p><div class="phrase"><a class="btn" href="#cadrage">Aller au cadrage</a></div>`;
  else if (st === 'perimetre') html = `<h2>À vous : vérifiez le périmètre</h2><p>${esc(last?.detail || 'L’agent a proposé les notions et les prérequis.')} Validez-les pour lancer la rédaction, qui prend 20 à 40 minutes.</p><div class="phrase"><a class="btn" href="#cadrage">Voir le périmètre</a></div>`;
  else if (['a-relire', 'relu', 'livre'].includes(st)) html = `<h2>Le cours est prêt</h2><p>L’agent ne travaille plus. Choisissez la mise en forme sur votre cours, puis téléchargez les PDF ; lisez-les avant de les donner.</p><div class="phrase"><a class="btn" href="#style">Choisir la mise en forme</a><a class="btn sec" href="#fichiers">Aller aux PDF</a></div>`;
  else if (agentTurn && D.commande?.envoi !== 'envoyee' && !J.some(e => e.a >= (D.commande?.le || ''))) {
    const statut = st === 'redaction' ? 'perimetre-valide' : st;
    html = `<h2>À vous : lancez l’agent</h2><p>La page n’a pas pu lui envoyer la commande. Écrivez cette phrase dans la conversation qui a créé l’Atelier.</p><div class="phrase"><code>${esc(commandWords(statut))}</code><button class="btn sec" type="button" data-copy="${esc(commandWords(statut))}">Copier</button>${comments ? `<button class="btn sec" type="button" data-resend="${esc(statut)}">Réessayer l’envoi</button>` : ''}</div>`;
  } else if (agentTurn && quiet >= STALE_MIN) {
    cls = 'stale';
    const lst = last && allSteps().find(x => x.key === last.etape);
    const words = commandWords(st === 'redaction' ? 'perimetre-valide' : st);
    html = `<h2>Pas de nouvelle depuis ${quiet} minutes</h2><p>L’agent attend peut-être une réponse de votre part dans la conversation, ou la conversation a été interrompue. Ouvrez la conversation de l’agent. Si elle est arrêtée, écrivez-y cette phrase : rien n’est perdu, le Dossier garde tout.</p><div class="phrase"><code>${esc(words)}</code><button class="btn sec" type="button" data-copy="${esc(words)}">Copier</button></div>${lst ? `<p class="age">Dernière étape : ${esc(L(lst.name))}, à ${esc(hhmm(last.a))}</p>` : ''}`;
  } else if (agentTurn) {
    cls = 'work';
    const cur = last && allSteps().find(x => x.key === last.etape);
    const age = quiet ? `Dernière nouvelle il y a ${quiet} min` : 'Dernière nouvelle à l’instant';
    const sent = D.commande?.le || '', after = J.filter(e => e.a >= sent);
    const receipt = after.length ? `Commande envoyée à ${esc(hhmm(sent))} · reçue par l’agent à ${esc(hhmm(after[0].a))}` : '';
    const started = cur ? after.filter(e => e.etape === cur.key)[0] : null;
    const elapsed = started && last.etat !== 'fait' ? ` · étape en cours depuis <span class="tick" data-since="${esc(started.a)}">${clock(started.a)}</span>` : '';
    const done = after.filter(e => e.etat === 'fait').map(e => allSteps().find(x => x.key === e.etape)).filter(Boolean);
    const doneList = done.length ? `<ul class="svdone">${[...new Set(done)].map(s => `<li>${icon('i-ok')}${esc(L(s.name))} : ${esc(after.filter(e => e.etape === s.key && e.etat === 'fait').pop().detail)}</li>`).join('')}</ul>` : '';
    html = cur && last.a >= sent
      ? `<h2>${last.etat === 'fait' ? '' : '<span class="pulse"></span>'}${esc(L(cur.name))} ${kb(cur.nature)}</h2><p>${esc(last.detail)}</p>${doneList}<p class="age">${age}${elapsed}</p><p class="age">${receipt}</p>`
      : `<h2><span class="pulse"></span>Commande envoyée à l’agent</h2><p>Il relit le Dossier avant de commencer. La première étape apparaîtra ici.</p><p class="age">Commande envoyée à ${esc(hhmm(D.commande?.le))}</p>`;
  } else html = '<h2>En attente</h2>';
  const aq = !oq && answeredQ();
  now.className = 'svnow ' + cls; now.innerHTML = (aq ? qCardHTML(aq) : '') + html;
  const tab = $('#tabs a[href="#suivi"]');
  if (tab) tab.dataset.state = cls;
}
$('#svnow').addEventListener('click', async e => {
  const b = e.target.closest('[data-resend]'); if (!b) return;
  b.disabled = true; await sendCommand(b.dataset.resend, b); drawAll();
});
setInterval(() => { if (!$('#v-suivi').hidden) drawSuivi(); }, 5000);
// A clock that moves every second while the agent works: the wait is never silent.
function clock(iso) {
  const s = Math.max(0, Math.floor((Date.now() - new Date(iso).getTime()) / 1000));
  const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), ss = String(s % 60).padStart(2, '0');
  return h ? `${h} h ${String(m).padStart(2, '0')} min ${ss} s` : `${m} min ${ss} s`;
}
setInterval(() => document.querySelectorAll('[data-since]').forEach(x => { x.textContent = clock(x.dataset.since); }), 1000);

// ---- wiring ---------------------------------------------------------------------------------------
let qModalOff = null;  // the question the user put aside (« Plus tard »)
function drawQModal() {
  const box = $('#qmodal'); if (!box) return;
  const q = openQ();
  if (!q || qModalOff === q.id) { box.hidden = true; box.innerHTML = ''; return; }
  box.hidden = false;
  box.innerHTML = `<div class="mbox" role="dialog" aria-modal="true" aria-label="Question de l’agent">${qCardHTML(q)}<div class="wnav"><button class="btn sec" type="button" data-qlater="${esc(q.id)}">Plus tard</button></div></div>`;
}
document.addEventListener('click', e => { const b = e.target.closest('[data-qlater]'); if (b) { qModalOff = b.dataset.qlater; drawQModal(); } });
function drawAll(focus) {
  drawQModal(); drawDossiers(); drawTurn(); drawMain(focus); drawStyle(); drawSuivi(); drawSorties(); }
$('#dsel').addEventListener('change', e => open(e.target.value));
$('#dnew').addEventListener('click', newDossier);
addEventListener('hashchange', () => { if (location.hash === '#style') { startEngine(); drawStyle(); } if (location.hash === '#fichiers') drawSorties(); });

(async () => {
  [INTAKE, STY, STEPS] = await Promise.all(['./intake.json', './styles.json', './steps.json'].map(u => fetch(u).then(r => r.json())));
  drawAll();
  if (location.hash === '#style') { startEngine(); drawStyle(); }
  claude.use('assets').catch(() => null).then(a => { assets = a; assetsAsked = true; if (step < OUT()) drawMain(); });
  db = await claude.use('db').catch(() => null);
  downloads = await claude.use('downloads').catch(() => null);
  comments = await claude.use('comments').catch(() => null);
  if (!db) { $('#wmain').innerHTML = '<div class="empty"><h2>Base indisponible</h2><p class="why2">Ouvrez l’Atelier dans claude.ai, connecté avec le compte qui l’a créé. Le cadrage, le style et les téléchargements ont besoin de la base de la page.</p></div>'; drawDossiers(); return; }
  let first = true;
  const t = setTimeout(() => { if (first) $('#dsave').textContent = 'La base ne répond pas encore…'; }, 10000);
  watchMine();
  db.collection('dossiers').onSnapshot(s => {
    dossiers = s.docs.filter(d => d.exists).map(d => ({ id: d.id, data: d.data() })).sort((a, b) => String(b.data.maj || '').localeCompare(String(a.data.maj || '')));
    if (!s.metadata.fromCache) { clearTimeout(t); if (first) $('#dsave').textContent = ''; }
    if (first) {
      first = false;
      let want = null; try { want = localStorage.getItem('atelier.dossier'); } catch {}
      open(dossiers.some(d => d.id === want) ? want : dossiers[0]?.id || null);
      return;
    }
    const fresh = dossiers.find(d => d.id === cur)?.data || null;
    const versionChanged = fresh && D && fresh.version !== D.version;
    D = fresh;
    if (versionChanged) { compDir = null; M = null; }
    if (D?.statut === 'perimetre' && step < SCOPE()) step = SCOPE();
    drawAll();
  }, err => { $('#dsave').textContent = 'Base injoignable : ' + (err?.code || err); });
})();
