// engine.js - the rendering engine of the Atelier: typst.ts (patched for PDF/UA-1) and Pyodide running
// the repository's own Python (render_typst.py, styles.py, dossier.py, build_deck.py), plus pdf.js to
// show the pages. Every file comes from the artifact itself (assets.json lists them): no other host.
// The PDF is the same, byte for byte, as `render_pdf.py` gives on the agent's machine (spike of
// 2026-12-13; see docs/adr/0003-atelier-claude-ai-page.md).

const b64bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));

// fetch with progress: onBytes(n) is called with each chunk's size.
async function fetchBytes(url, onBytes) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`);
  if (!r.body || !r.body.getReader) { const b = new Uint8Array(await r.arrayBuffer()); onBytes(b.length); return b; }
  const reader = r.body.getReader(), chunks = []; let n = 0;
  for (;;) { const { done, value } = await reader.read(); if (done) break; chunks.push(value); n += value.length; onBytes(value.length); }
  const out = new Uint8Array(n); let o = 0; for (const c of chunks) { out.set(c, o); o += c.length; }
  return out;
}
const text = u8 => new TextDecoder().decode(u8);

export function createEngine(onProgress) {
  let assets = null, received = 0, total = 1;
  const tick = (n, what) => { received += n; onProgress?.({ received, total, what }); };
  let py = null, tc = null, shadowRoot = null;

  const ready = (async () => {
    assets = await (await fetch('./assets.json')).json();
    total = assets.files.reduce((s, f) => s + f.bytes, 0);
    const get = (path, what) => fetchBytes('./' + path, n => tick(n, what));
    // typst.ts
    const tcMod = await import('./tc/typst_ts_web_compiler.mjs');
    tick(assets.files.find(f => f.path === 'tc/typst_ts_web_compiler.mjs')?.bytes || 0, 'compilateur');
    await tcMod.default({ module_or_path: await get('tc/typst_ts_web_compiler_bg.wasm', 'compilateur Typst') });
    const mem = new Map();
    const b = new tcMod.TypstCompilerBuilder();
    await b.set_access_model(mem, p => (mem.has(p) ? 1 : 0), p => mem.has(p), p => p, p => mem.get(p));
    await b.set_package_registry({}, spec => {
      const d = `/@memory/pkgs/${spec.namespace}/${spec.name}/${spec.version}`;
      for (const k of mem.keys()) if (k.startsWith(d + '/')) return d;
      return undefined;
    });
    const fontBytes = new Map();  // also written under /w/skill/assets/fonts/: render_typst.py checks them there
    for (const f of assets.files.filter(f => f.path.startsWith('fonts/'))) {
      const bytes = await get(f.path, 'polices');
      fontBytes.set(f.path.slice(6), bytes);
      await b.add_raw_font(bytes);
    }
    tc = await b.build();
    // Pyodide, its standard library (base64 in JSON: a .zip is not served), then the bundle of the skill.
    const { loadPyodide } = await import('./py/pyodide.mjs');
    for (const p of ['py/pyodide.mjs', 'py/pyodide.asm.js', 'py/pyodide.asm.wasm', 'py/pyodide-lock.json'])
      tick(assets.files.find(f => f.path === p)?.bytes || 0, 'Python');
    const stdlib = b64bytes(JSON.parse(text(await get('py/stdlib.json', 'Python'))));
    py = await loadPyodide({ indexURL: new URL('./py/', location.href).href, stdLibURL: URL.createObjectURL(new Blob([stdlib])) });
    const bundle = JSON.parse(text(await get('engine.json', 'scripts du cours')));
    for (const [p, data] of Object.entries(bundle)) {
      const full = '/w/' + p, dir = full.slice(0, full.lastIndexOf('/'));
      py.FS.mkdirTree(dir); py.FS.writeFile(full, b64bytes(data));
    }
    py.FS.mkdirTree('/w/skill/assets/fonts');
    for (const [n, bytes] of fontBytes) py.FS.writeFile('/w/skill/assets/fonts/' + n, bytes);
    const walk = (dir, cb) => {
      for (const n of py.FS.readdir(dir)) {
        if (n === '.' || n === '..') continue;
        const p = dir + '/' + n;
        py.FS.isDir(py.FS.stat(p).mode) ? walk(p, cb) : cb(p);
      }
    };
    const PK = '/w/skill/assets/typst-packages';
    walk(PK, p => mem.set('/@memory/pkgs' + p.slice(PK.length), py.FS.readFile(p)));
    const prep = (doc, root) => {
      if (root !== shadowRoot) {
        tc.reset_shadow();
        if (root) walk(root, p => tc.map_shadow(p.slice(root.length), py.FS.readFile(p)));
        shadowRoot = root;
      }
      tc.add_source('/__main__.typ', doc);
      return tc.snapshot('/', '/__main__.typ', null);
    };
    // Called by typst_shim.py (the `typst` module render_typst.py imports).
    globalThis.tsQuery = (doc, root, sel, field) => {
      const w = prep(doc, root);
      try {
        const c = w.compile(0, 2);
        if (c && c.diagnostics && c.diagnostics.length && JSON.stringify(c.diagnostics).includes('rror')) throw new Error(JSON.stringify(c.diagnostics));
        return w.query(0, sel, field ?? null);
      } finally { w.free(); }
    };
    globalThis.tsCompile = (doc, root, ua) => {
      const w = prep(doc, root);
      try {
        const r = w.get_artifact(ua ? 3 : 1, 2);  // 3 = PDF/UA-1 (tools/typst-ts/0.7.0-pdfua.patch)
        if (!r || !r.result) throw new Error(JSON.stringify(r?.diagnostics || r));
        return r.result;
      } finally { w.free(); }
    };
    await py.runPythonAsync(`import sys; sys.path[:0] = ["/w", "/w/skill/scripts", "/w/site"]`);
    py.FS.writeFile('/w/typst.py', py.FS.readFile('/w/workshop/typst_shim.py'));
    py.FS.writeFile('/w/atelier_py.py', py.FS.readFile('/w/workshop/atelier_py.py'));
    await py.runPythonAsync('import atelier_py');
    onProgress?.({ received: total, total, what: 'prêt', done: true });
    return true;
  })();

  // One Python call at a time: renders and builds share /w/out.*.
  let queue = Promise.resolve();
  const call = (fn, ...args) => {
    const run = async () => {
      await ready;
      py.globals.set('_args', py.toPy(args));
      const out = await py.runPythonAsync(`import atelier_py\natelier_py.${fn}(*_args)`);
      return JSON.parse(out);
    };
    const p = queue.then(run, run);
    queue = p.catch(() => {});
    return p;
  };
  const readFile = path => py.FS.readFile(path);
  const writeFiles = (root, files) => {  // files: {rel: string}
    for (const [rel, v] of Object.entries(files)) {
      const full = root + '/' + rel, dir = full.slice(0, full.lastIndexOf('/'));
      py.FS.mkdirTree(dir); py.FS.writeFile(full, v);
    }
  };
  const exists = path => { try { py.FS.stat(path); return true; } catch { return false; } };
  const listDir = root => { const out = []; const walk = d => { for (const n of py.FS.readdir(d)) { if (n === '.' || n === '..') continue; const p = d + '/' + n; py.FS.isDir(py.FS.stat(p).mode) ? walk(p) : out.push(p.slice(root.length + 1)); } }; if (exists(root)) walk(root); return out; };

  return {
    ready,
    assets: () => assets,
    // Render a Markdown source in a style; resolves {code, out, info, pdf}.
    async render(md, skin, options) {
      const r = await call('render', md, skin || '', JSON.stringify(options || {}));
      r.pdf = r.code === 0 ? readFile('/w/out.pdf').slice() : null;
      return r;
    },
    async deck(cards, apkg, skin) {
      const r = await call('deck', cards, apkg, skin || '');
      r.apkg = r.code === 0 ? readFile(apkg).slice() : null;
      return r;
    },
    async zipComponents(dir, prefix, headerLines) {
      await call('zip_components', dir, prefix, JSON.stringify(headerLines || []));
      return readFile('/w/out.zip').slice();
    },
    async zipOne(path, name) { await call('zip_one', path, name); return readFile('/w/out.zip').slice(); },
    recommend: (learner, lang) => call('recommend', JSON.stringify(learner), lang),
    describe: (choice, base, lang) => call('describe', JSON.stringify(choice), base || '', lang),
    header: (choice, base) => call('header', JSON.stringify(choice), base || ''),
    join: (manifest, parts, dir) => call('join', JSON.stringify(manifest), JSON.stringify(parts), dir),
    unpack: (bundleText, dir) => call('unpack', bundleText, dir),
    writeFiles: async (root, files) => { await ready; writeFiles(root, files); },
    exists: async p => { await ready; return exists(p); },
    listDir: async root => { await ready; return listDir(root); },
    readText: async p => { await ready; return text(readFile(p)); },
  };
}

// pdf.js (cdnjs, pinned 3.11.174; its worker is loaded as a script, so it runs in the page).
export async function pdfPages(bytes) {
  const lib = globalThis.pdfjsLib;
  if (!lib) throw new Error('pdf.js absent');
  const doc = await lib.getDocument({ data: bytes.slice(), isEvalSupported: false }).promise;
  return {
    count: doc.numPages,
    async draw(n, canvas, cssWidth) {
      const page = await doc.getPage(n);
      const v1 = page.getViewport({ scale: 1 });
      const ratio = Math.min(2, globalThis.devicePixelRatio || 1);
      const scale = (cssWidth / v1.width) * ratio;
      const v = page.getViewport({ scale });
      canvas.width = Math.round(v.width); canvas.height = Math.round(v.height);
      canvas.style.width = cssWidth + 'px';
      await page.render({ canvasContext: canvas.getContext('2d'), viewport: v }).promise;
    },
    destroy: () => doc.destroy(),
  };
}
