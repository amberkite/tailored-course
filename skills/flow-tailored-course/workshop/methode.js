// methode.js - the story of the method (scroll), copied from the validated mock-up
// (conception/atelier-maquette.html); and the routing of the five zones.
{
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const icon = id => `<svg class="i"><use href="#${id}"/></svg>`;
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const setRM = () => document.documentElement.classList.toggle('rm', reduced.matches);
setRM(); reduced.addEventListener('change', setRM);

const steps = [
  ['you', 'Cadrage et style', 'Pour qui, quoi, pourquoi, et à quoi ça ressemblera.'],
  ['agent', 'Notions', 'Le programme officiel, avec ses sources.'],
  ['agent', 'Prérequis', 'Ce qu’il faut savoir des années d’avant.'],
  ['you', 'Périmètre', 'Vous gardez, retirez ou ajoutez des notions.'],
  ['agent', 'Conception', 'L’ordre, les exemples, les pièges.'],
  ['agent', 'Rédaction', 'Deux rédacteurs, calculs revérifiés.'],
  ['agent', 'Cartes et interro', 'Cartes, interro blanche et corrigé.'],
  ['agent', 'Relecture', 'Un relecteur qui n’a rien écrit.'],
  ['you', 'Relecture humaine', 'Vous lisez le cours et signalez les erreurs à l’agent.'],
  ['page', 'Téléchargement', 'PDF, cartes et sources, rendus ici.']
];
const who = {you: ['i-person', 'Vous'], agent: ['i-agent', 'L’agent'], page: ['i-page', 'Cette page']};
$('#rail').innerHTML = steps.map(s => `<div class="step ${s[0] === 'you' ? 'cp' : s[0] === 'page' ? 'pg' : ''}"><span class="who">${icon(who[s[0]][0])}${who[s[0]][1]}</span><b>${esc(s[1])}</b><p>${esc(s[2])}</p></div>`).join('');

const whys = [
  ['Avant de lire', 'Prétest', 'Tenter une réponse avant la leçon aide à retenir la leçon, même quand la réponse est fausse.', 3, 'modérée', 'Richland, Kornell et Kao 2009'],
  ['Exemple résolu', 'Exemples résolus', 'Un débutant apprend plus vite d’un exemple complet que d’un problème seul. Les étapes sont ensuite retirées une à une.', 4, 'forte pour les débutants', 'Sweller et Cooper 1985 ; Barbieri et al. 2023'],
  ['Pourquoi cette étape ?', 'Auto-explication', 'Dire pourquoi une étape marche oblige à relier la règle à ce qu’on sait déjà.', 3, 'modérée', 'Chi et al. 1989, 1994'],
  ['Piège', 'Exemples erronés', 'Repérer une erreur typique aide, à condition qu’elle arrive après la méthode, jamais avant.', 2, 'faible à modérée', 'Adams et al. 2014'],
  ['À toi', 'Récupération', 'Chercher la réponse fixe mieux que relire. Le corrigé est à part, pour ne pas regarder trop tôt.', 4, 'forte', 'Roediger et Karpicke 2006 ; Rowland 2014']
];
$('#whys').innerHTML = whys.map((w, i) => `<div class="why" data-i="${i}"><p class="k">Bloc ${i + 1} sur 5 · ${esc(w[0])}</p><h3>${esc(w[1])}</h3><p>${esc(w[2])}</p><div class="lvl"><span>${[1,2,3,4].map(n => `<i class="${n <= w[3] ? 'on' : ''}"></i>`).join('')}</span>Preuve ${esc(w[4])}</div><p class="src">${esc(w[5])}</p></div>`).join('');
$('#dots').innerHTML = whys.map(() => '<i></i>').join('');

const ladder = [
  ['Forte', 'Récupération, espacement, exemples résolus', '100%', ''],
  ['Modérée', 'Entrelacement, auto-explication, du concret à l’abstrait, centres d’intérêt', '78%', 'mid'],
  ['Faible', 'Exemples erronés, fiche faite par l’élève', '56%', 'low'],
  ['Sans étude', 'Règles d’écriture des cartes, esprit Feynman', '40%', 'auth']
];
$('#ladder').innerHTML = ladder.map(r => `<div class="rung"><b>${esc(r[0])}</b><div class="bar ${r[3]}" style="--w:${r[2]}">${esc(r[1])}</div></div>`).join('');

const acts = $$('[data-act]');
const measure = () => { const rail = $('#rail'); rail.style.setProperty('--travel', Math.max(0, rail.scrollWidth - innerWidth + parseFloat(getComputedStyle(rail).paddingLeft)) + 'px'); };
let last = -1;
const peak = p => {
  const n = whys.length, x = p * n * 1.05;
  const cur = Math.min(n - 1, Math.floor(x));
  $$('#a5 .blk').forEach((b, i) => b.style.setProperty('--h', Math.min(1, Math.max(0, (x - i) * 1.8)).toFixed(3)));
  if (cur !== last) {
    last = cur;
    $$('#whys .why').forEach((w, i) => w.classList.toggle('on', i === cur));
    $$('#dots i').forEach((d, i) => d.classList.toggle('on', i <= cur));
  }
};
const tick = () => {
  if (!$('#v-methode').hidden && !reduced.matches) {
    const vh = innerHeight;
    for (const a of acts) {
      const r = a.getBoundingClientRect();
      if (r.bottom < -50 || r.top > vh + 50) continue;
      const p = Math.min(1, Math.max(0, -r.top / Math.max(1, a.offsetHeight - vh)));
      a.style.setProperty('--p', p.toFixed(4));
      if (a.id === 'a5') peak(p);
    }
  }
  requestAnimationFrame(tick);
};
peak(0);
if (reduced.matches) $$('#whys .why').forEach(w => w.classList.add('on'));
else {
  $$('.bar').forEach(b => b.style.setProperty('--s', .02));
  const lio = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { $$('.bar').forEach((b, i) => setTimeout(() => b.style.setProperty('--s', 1), i * 90)); lio.disconnect(); } }), {threshold: .3});
  lio.observe($('#ladder'));
}
const ro = new ResizeObserver(measure); ro.observe(document.body);
requestAnimationFrame(tick);

const names = ['methode', 'cadrage', 'style', 'suivi', 'fichiers'];
const route = () => {
  if (location.hash === '#sorties') { history.replaceState(null, '', '#fichiers'); }  // old links
  const v = location.hash.slice(1), name = names.includes(v) ? v : 'methode';
  $$('section.view').forEach(s => s.hidden = s.id !== 'v-' + name);
  $$('#tabs a').forEach(a => a.getAttribute('href') === '#' + name ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  if (names.includes(v)) scrollTo(0, 0);
  measure();
};
addEventListener('hashchange', route);
route();
window.atelierRoute = route;
}
