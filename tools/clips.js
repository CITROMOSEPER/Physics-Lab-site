/* Runs inside the Physics Lab app while a clip is recorded (see clips.py; the Whiteboard and Circuit Lab sites' recorder).
   H sets scenes up; CLIP shows a visible cursor that follows the real (Playwright-driven) mouse: a soft dot that presses in
   and sends out a ripple on each tap, so a viewer can see where to tap and what to drag. */
window.H = (() => {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const $ = (s) => document.querySelector(s);
  const A = () => window.app;
  const dark = () => document.documentElement.dataset.theme === 'dark';
  /* The first element matching sel whose text (trimmed) is, or starts with, text. */
  const byText = (sel, text) => [...document.querySelectorAll(sel)].find((e) => e.textContent.trim() === text)
    || [...document.querySelectorAll(sel)].find((e) => e.textContent.trim().startsWith(text));

  /* What a scene is put together from (all in grid steps, y down: 10 cm in mechanics, 10 mm in optics), as in the app's js/examples.js. */
  let n = 0;
  const part = (type, x, y, props = {}, more = {}) => ({ id: 'k' + (n++).toString(36), type, x, y, props, ...more });
  const line = (type, x1, y1, x2, y2, props = {}, more = {}) => part(type, x1, y1, props, { q: [[x2 - x1, y2 - y1]], ...more });
  const poly = (type, P, props = {}, more = {}) => part(type, ...P[0], props, { q: P.slice(1).map(([a, b]) => [a - P[0][0], b - P[0][1]]), ...more });
  const tank = (x, y, w, h, t = 0.6) => poly('shape', [[x - t, y], [x, y], [x, y + h], [x + w, y + h], [x + w, y], [x + w + t, y], [x + w + t, y + h + t], [x - t, y + h + t]], { fixed: true, color: 'Grey' });
  const of = (name) => EXAMPLES.find((x) => x.name === name).build().components;
  const scaled = (list, k) => list.map((c) => ({ ...c, x: c.x * k, y: c.y * k, ...(c.q ? { q: c.q.map(([x, y]) => [x * k, y * k]) } : {}) }));

  /* An example by its name, or a scene of the clip's own, fitted to the room the panels leave. */
  async function load(ex, { run = false, graph = null, panel: side = null, most = 0 } = {}) {
    A().loadExample(ex); await sleep(500);
    if (graph !== null && !!A().settings.scope !== graph) A().toggleScope(graph);
    if (side !== null) panel(side);
    if (!A().loadMode && !A().optics) { A().resetSim(); A().setRunning(run); }          // (an example starts by itself)
    await sleep(300);
    A().editor.fit(false); if (most && A().editor.scale > most) zoom(most / A().editor.scale);
    await sleep(300);
    $('#toast').classList.remove('on');
  }
  const example = (name, o) => load(EXAMPLES.find((x) => x.name === name), o);
  const custom = (name, components, o = {}) => load({ name, mode: o.mode, optics: o.optics, ...(o.kind ? { of: o.kind } : {}), build: () => ({ ...(o.optics ? { kind: 'optics' } : o.kind ? { kind: o.kind } : {}), title: name, components, ...(o.settings ? { settings: o.settings } : {}), ...(o.traces ? { scope: { timeDiv: o.timeDiv || 0.5, traces: o.traces } } : {}) }) }, o);
  /* Zoom the view by k around the middle of the room the panels leave. */
  function zoom(k) {
    const ed = A().editor, ins = A().insets();
    const cx = ins.left + (ed.W - ins.left - ins.right) / 2, cy = ins.top + (ed.H - ins.top - ins.bottom) / 2;
    ed.animateTo(ed.scale * k, cx - (cx - ed.ox) * k, cy - (cy - ed.oy) * k, false);
  }
  /* The camera over the board: from the area on screen to [x0, y0, x1, y1] (grid steps), in ms, eased. */
  function fly(to, ms) {
    const ed = A().editor, view = ([l, t, r, b]) => {
      const X0 = 20, X1 = innerWidth - X0, Y0 = 74, Y1 = innerHeight - 84, k = Math.min((X1 - X0) / (r - l), (Y1 - Y0) / (b - t));
      return [k, (X0 + X1) / 2 / k - (l + r) / 2, (Y0 + Y1) / 2 / k - (t + b) / 2];
    };
    ed.viewAnim = null;                                             // (the app's own fitting, if it is still under way)
    const v = view(to), u = [ed.scale, ed.ox / ed.scale, ed.oy / ed.scale], t0 = performance.now();
    return new Promise((done) => {
      const step = () => {
        const q = ms ? Math.min(1, (performance.now() - t0) / ms) : 1, e = q * q * q * (q * (6 * q - 15) + 10);
        const k = Math.exp(Math.log(u[0]) + (Math.log(v[0]) - Math.log(u[0])) * e), f = Math.abs(v[0] - u[0]) < 1e-6 ? e : (1 / k - 1 / u[0]) / (1 / v[0] - 1 / u[0]);
        ed.animateTo(k, (u[1] + (v[1] - u[1]) * f) * k, (u[2] + (v[2] - u[2]) * f) * k, false);
        if (q < 1) requestAnimationFrame(step); else done();
      };
      step();
    });
  }
  /* Everything on the board, as large as the window lets it be. */
  const frame = () => { const b = A().scene.components.map((c) => A().editor.boxNow(c)); return fly([Math.min(...b.map((q) => q[0])) - 0.6, Math.min(...b.map((q) => q[1])) - 0.6, Math.max(...b.map((q) => q[2])) + 0.6, Math.max(...b.map((q) => q[3])) + 0.6], 0); };
  const panel = (on) => { A().settings.inspector = on; A().applyPanels(); };
  const select = async (...refs) => { A().editor.sel = A().withGroups(new Set(refs.map((r) => CLIP.part(r).id))); A().selectionChanged(); await sleep(350); };
  /* The dock scrolled so that this part's button is in the middle of it. */
  const dock = (type) => { const d = $('#parts'), e = d.querySelector(`.part[data-type="${type}"]`); d.scrollLeft += e.getBoundingClientRect().left + e.offsetWidth / 2 - d.getBoundingClientRect().left - d.clientWidth / 2; };
  const menu = async (act) => { $('#btn-menu').click(); await sleep(300); if (act) { $(`[data-act="${act}"]`).click(); await sleep(500); } };
  /* The gallery (or the stickers) kept in this browser, chosen before the clip. */
  const keepIn = async (open) => { open(); await sleep(800); const k = byText('#gallery button', 'Keep it in this browser'); if (k) { k.click(); await sleep(900); } A().closeSheets(); await sleep(300); };
  const quiet = () => $('#toast').classList.remove('on');
  return { sleep, $, A, dark, byText, part, line, poly, tank, of, scaled, example, custom, zoom, fly, frame, panel, select, dock, menu, keepIn, quiet };
})();

(() => {
  const css = document.createElement('style');
  css.textContent = `
    #clip-cursor { position: fixed; left: 0; top: 0; width: 26px; height: 26px; margin: -13px 0 0 -13px; border-radius: 50%;
      background: rgba(20, 20, 24, 0.28); border: 2.5px solid rgba(255, 255, 255, 0.95); box-shadow: 0 2px 10px rgba(0, 0, 0, 0.35);
      z-index: 100000; pointer-events: none; transition: transform 120ms ease, background-color 120ms ease, opacity 200ms ease; opacity: 0; }
    #clip-cursor.on { opacity: 1; }
    #clip-cursor.down { transform: scale(0.72); background: rgba(26, 107, 255, 0.55); }
    .clip-ripple { position: fixed; width: 26px; height: 26px; margin: -13px 0 0 -13px; border-radius: 50%; border: 3px solid rgba(26, 107, 255, 0.85);
      z-index: 99999; pointer-events: none; animation: clip-ripple 520ms ease-out forwards; }
    @keyframes clip-ripple { from { transform: scale(0.6); opacity: 1; } to { transform: scale(2.6); opacity: 0; } }`;
  document.head.appendChild(css);
  const c = document.createElement('div');
  c.id = 'clip-cursor';
  document.body.appendChild(c);
  const at = (e) => { c.style.transform = ''; c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; c.classList.add('on'); };
  addEventListener('pointermove', at, true);
  addEventListener('pointerdown', (e) => {
    at(e); c.classList.add('down');
    const r = document.createElement('div'); r.className = 'clip-ripple'; r.style.left = e.clientX + 'px'; r.style.top = e.clientY + 'px';
    document.body.appendChild(r); setTimeout(() => r.remove(), 600);
  }, true);
  addEventListener('pointerup', () => c.classList.remove('down'), true);
  window.CLIP = {
    hide: () => c.classList.remove('on'),
    /* While a tool shows its own pointer (the laser), the cursor dot stays out of the way. */
    quiet: (on) => { c.style.visibility = on ? 'hidden' : ''; },
    /* The centre of an element (a selector or an element), for the mouse to go to. */
    at: (t, dx = 0, dy = 0) => { const e = typeof t === 'string' ? document.querySelector(t) : t; const r = e.getBoundingClientRect(); return [r.left + r.width / 2 + dx, r.top + r.height / 2 + dy]; },
    /* A point of the board (grid steps) on the screen. */
    world: (x, y) => { const ed = app.editor; return [x * ed.scale + ed.ox, y * ed.scale + ed.oy]; },
    /* A part, by its name (B1) or as type:n ('bar:2'): itself. */
    part: (ref) => {
      const seen = {};
      return app.scene.components.find((c) => { seen[c.type] = (seen[c.type] || 0) + 1; return c.name === ref || c.id === ref || `${c.type}:${seen[c.type]}` === ref; });
    },
    /* The middle of a part on the screen, where it is now, nudged by (dx, dy) screen pixels. */
    partAt: (ref, dx = 0, dy = 0) => { const b = app.editor.boxNow(CLIP.part(ref)); const p = CLIP.world((b[0] + b[2]) / 2, (b[1] + b[3]) / 2); return [p[0] + dx, p[1] + dy]; },
    /* The box, menu or switch beside a label in the parameters. */
    row: (label) => [...document.querySelectorAll('#insp .irow, .sheet .row')].find((r) => r.offsetParent && r.textContent.trim().startsWith(label)).querySelector('input, textarea, button, [role="slider"], [role="switch"], .switch'),
    /* The first element matching sel whose text is, or starts with, text. */
    text: (sel, text) => [...document.querySelectorAll(sel)].find((e) => e.textContent.trim() === text) || [...document.querySelectorAll(sel)].find((e) => e.textContent.trim().startsWith(text)),
  };
})();
