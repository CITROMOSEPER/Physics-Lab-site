"""The clips (imported by clips.py): the home page's, and each tutorial step done in the real app with a visible cursor.
A clip is a setup (JavaScript run in the app first, with the helpers of clips.js as H, not recorded) and the actions
(recorded), using clips.Clip as c.

Coordinates are those of a 1024 × 640 window; c.at(x, y) is a place on the board in grid steps (10 cm; in optics 10 mm). Parts are found by
name (B1), by the id a scene gave them, or as type:n ('bar:2', the second bar)."""

CLIPS = {}


def clip(name, setup='', quality=None, fps=None, start=None):
    def add(fn):
        fn.setup, fn.quality, fn.fps, fn.start = setup, quality, fps, start
        CLIPS[name] = fn
        return fn
    return add


PART = '#parts .part[data-type="{}"]'                          # a part's button in the dock
BLANK = "await H.custom('Untitled', []);\n"
FLOOR = "H.line('ground', -9, 5, 9, 5, { mu: 0.6 })"


def view(x0, y0, x1, y1):
    """The board shown from here to there, before the clip begins."""
    return f'await H.fly([{x0}, {y0}, {x1}, {y1}], 0);\n'


def row(label):
    return f'CLIP.row({label!r})'


# ---- The home page ----------------------------------------------------------------------------------
# Walking legs, and a tank with things that float. The camera starts on the legs, draws back, somebody pours water and sand
# into the tank and throws a block about, and it flies back in, so the end meets the beginning.
LEGS = "[-9.6, -4.4, 9.6, 8.4]"
ALL = "[-10, -6.4, 22.6, 9.4]"
SHOW = """
await H.custom('Watch it move', [
  ...H.scaled(H.of('Walking legs'), 0.6),
  H.tank(11.2, 0, 10, 7.6),
  H.part('block', 13, 6.6, { w: 0.24, h: 0.2, m: 0.2, color: 'Orange', mu: 0.3 }), H.part('wheel', 15.4, 6.6, { r: 0.1, m: 0.12, color: 'Purple' }),
  H.poly('shape', [[16.8, 6.1], [18, 6.1], [18, 5.2], [19, 5.2], [19, 6.1], [20.6, 6.1], [20, 7.3], [17.4, 7.3]], { m: 0.16, color: 'Red', mu: 0.3 }),
], { panel: false, graph: false, run: true, settings: { grain: 0.036 } });
H.dock('water');
"""


@clip('hero', quality=48, fps=12, start=(790, 37), setup=SHOW + "await H.fly(" + LEGS + ", 0);\nH.quiet();\n")
def _(c):
    c.js('CLIP.hide()')
    c.wait(1500)
    c.js("await H.fly(" + ALL + ", 2200)")
    c.tap(PART.format('water'), 500, after=200)
    a, b = c.at(12.6, -1.6), c.at(19.6, -1.6)
    c.move(a, 450); c.page.mouse.down()
    for q in (b, a, b, a):
        c._glide(*q, 1000)
    c.page.mouse.up()
    c.tap(PART.format('sand'), 500, after=200)
    c.move(c.at(19.4, -1.6), 400); c.page.mouse.down(); c.wait(900); c.page.mouse.up()
    c.key('Escape')
    c.move(c.part('block:1'), 500); c.page.mouse.down(); c.wait(100)
    c._glide(*c.at(15.5, -4.5), 700); c.wait(100); c.page.mouse.up()
    c.wait(900)
    c.js("CLIP.hide(); H.A().editor.sel = new Set(); H.A().selectionChanged(); H.quiet()"); c.page.mouse.move(790, 37); c.js('CLIP.hide()')
    c.js("await H.fly(" + LEGS + ", 2200)")
    c.wait(300)


# ---- Getting started --------------------------------------------------------------------------------
@clip('start-examples', "await H.example('Pendulum');\n")
def _(c):
    c.menu('examples')
    c.wait(500)
    c.tap(c.el("CLIP.text('#ex-grid .g-name', 'Crank and piston').previousElementSibling"), 700, after=1000)
    c.tap('#btn-run', 600, after=2600)


@clip('start-parts', BLANK + view(-9, -6, 9, 6))
def _(c):
    c.tap(PART.format('bar'), 600)
    c.drag(c.at(-4, 1), c.at(-2, -3), 800, after=300)
    c.drag(c.at(-2, -3), c.at(4, -1), 800, after=300)
    c.key('Escape'); c.wait(200)
    c.tap(PART.format('wheel'), 600)
    c.tap(c.at(4, -1), 600, after=300)
    c.key('Escape'); c.wait(1000)


@clip('start-joint', "await H.custom('Pendulum', [H.line('bar', 0, -4, 5, -2.5), H.line('bar', 5, -2.5, 9, 0, { color: 'Orange' }), H.part('wheel', 9, 0, { r: 0.08, m: 1 })]);\n" + view(-9, -7, 12, 8))
def _(c):
    c.tap(PART.format('anchor'), 700)
    c.tap(c.at(0, -4), 700, after=400)
    c.key('Escape'); c.wait(300)
    c.drag(c.at(5, -2.5), c.at(4, -5), 1000, after=500)
    c.tap('#btn-run', 700, after=2600)


@clip('start-run', "await H.example('Tower and wrecking ball');\n")
def _(c):
    c.tap('#btn-run', 700, after=2800)
    c.tap('#btn-run', 500, after=500)
    c.tap('#btn-reset', 500, after=900)


# ---- Building ---------------------------------------------------------------------------------------
@clip('bu-joint', "await H.example('Four-bar linkage');\nH.A().setRunning(false);\n")
def _(c):
    b = c.page.evaluate("() => { const c = CLIP.part('bar:2'), P = pointsOf(c); return P[1]; }")
    c.drag(c.at(*b), c.at(b[0] + 1.5, b[1] + 1.5), 1100, after=700)
    c.tap('#btn-run', 600, after=3200)


@clip('bu-values', "await H.custom('Two blocks', [" + FLOOR + ", H.part('block', -4, 4, { w: 0.2, h: 0.2, m: 1, color: 'Blue' }), H.part('block', 3, 4, { w: 0.2, h: 0.2, m: 1, color: 'Orange' })]);\n")
def _(c):
    c.tap(c.part('block:2'), 600, after=600)
    c.tap(c.el(row('Mass')), 600, after=200)
    c.key('Control+A'); c.type('5'); c.key('Enter'); c.wait(500)
    c.tap(c.el(row('Width')), 500, after=200)
    c.key('Control+A'); c.type('0.4'); c.key('Enter'); c.wait(700)
    c.tap(c.el(row('Color')), 500, after=700)
    c.key('Escape'); c.wait(900)


@clip('bu-turn', "await H.custom('Turn', [H.part('anchor', -3, 0), H.line('bar', -3, 0, 3, 0), H.part('block', 3, 0, { w: 0.3, h: 0.2, color: 'Orange' }), H.line('bar', -3, 0, 0, -3, { color: 'Green' }), H.line('bar', 0, -3, 3, 0, { color: 'Green' })], { panel: false });\n" + view(-9, -7, 9, 7))
def _(c):
    c.drag(c.at(-5, -5), c.at(5.5, 2.5), 900, after=600)
    k, m = c.page.evaluate("() => { const e = H.A().editor, k = e.knobOf(e.turnFrame()); return [CLIP.world(...k.knob), CLIP.world(...k.c)]; }")
    r = m[1] - k[1]
    c.move(k, 600); c.page.mouse.down(); c.wait(150)
    arc(c, m, r, -90, -52, 900)
    c.page.keyboard.down('Shift')
    arc(c, m, r, -52, 0, 1100); arc(c, m, r, 0, 45, 1000)
    c.page.mouse.up(); c.page.keyboard.up('Shift')
    c.wait(1100)


def arc(c, m, r, a0, a1, ms):
    """Round m, at the distance r, from one angle to another."""
    import math
    for i in range(1, 13):
        a = math.radians(a0 + (a1 - a0) * i / 12)
        c._glide(m[0] + r * math.cos(a), m[1] + r * math.sin(a), ms / 12)


# ---- Gears, motors and belts ------------------------------------------------------------------------
@clip('ge-mesh', "await H.custom('Gears', [H.part('gear', -3, 0, { color: 'Orange' }), H.part('anchor', -3, 0)], { panel: false });\n" + view(-8, -5, 8, 5))
def _(c):
    c.tap(PART.format('gear'), 600)
    c.move(c.at(5, -2.5), 500); c.wait(200)
    c.tap(c.at(3, 0), 700, after=300)
    c.key('Escape'); c.wait(300)
    p = c.part('gear:2')
    r = c.page.evaluate("() => [gearR(CLIP.part('gear:1')), gearR(CLIP.part('gear:2'))]")
    c.drag(p, c.at(-3 + r[0] + r[1] + 0.15, 0.1), 1000, after=1200)


@clip('ge-motor', "const g = [20, 32, 12]; let x = -4; const L = []; g.forEach((z, i) => { const r = z * 0.1; if (i) x += r + g[i - 1] * 0.1; L.push(H.part('gear', x, 0, { n: z, color: ['Orange', 'Teal', 'Purple'][i] }), ...(i ? [H.part('anchor', x, 0)] : [])); });\nawait H.custom('Gear train', L);\n")
def _(c):
    c.js("H.dock('motor')")
    c.tap(PART.format('motor'), 600)
    c.tap(c.part('gear:1'), 700, after=300)
    c.key('Escape'); c.wait(200)
    c.tap('#btn-run', 600, after=3000)


@clip('ge-belt', "await H.custom('Belt', [H.part('wheel', -4, 0, { r: 0.12, color: 'Orange' }), H.part('motor', -4, 0, { rpm: 60 }), H.part('wheel', 4, 0, { r: 0.3, m: 2, color: 'Blue' }), H.part('anchor', 4, 0)], { panel: false });\n" + view(-8, -5, 9, 5) + "H.dock('belt');\n")
def _(c):
    c.tap(PART.format('belt'), 600)
    c.drag(c.at(-4, 0), c.at(4, 0), 1000, after=400)
    c.key('Escape'); c.wait(200)
    c.tap('#btn-run', 600, after=3000)


# ---- Running ----------------------------------------------------------------------------------------
@clip('ru-pull', "await H.custom('Chain of levers', [...H.of('Chain of levers').filter((p) => p.type !== 'motor'), H.part('anchor', 0, 0)], { panel: false, run: true });\n")
def _(c):
    c.wait(300)
    for k, dx in ((7, -110), (1, 110)):
        p = c.part(f'wheel:{k}'); c.move(p, 600); c.page.mouse.down(); c.wait(120)
        c._glide(p[0] + dx, p[1] - 30, 800); c.wait(250); c.page.mouse.up()
        c.wait(2300)


@clip('ru-speed', "await H.example('Double pendulum', { panel: false, graph: false });\nH.A().setRunning(true);\n")
def _(c):
    c.wait(900)
    r = c.page.evaluate("() => { const r = H.$('#speed').getBoundingClientRect(); return [r.left, r.top + r.height / 2, r.width]; }")
    c.drag((r[0] + r[2] * 0.66, r[1]), (r[0] + r[2] * 0.36, r[1]), 900, after=1600)
    c.tap('#btn-run', 500, after=400)
    for _ in range(4):
        c.tap('#btn-step', 200, after=250)
    c.wait(700)


@clip('ru-arrows', "await H.example('Crank and piston', { panel: false, graph: false, run: true }); await H.sleep(500); H.A().openSettings(); await H.sleep(500); CLIP.row('Force arrows').scrollIntoView({ block: 'center' }); await H.sleep(300);\n")
def _(c):
    c.tap(c.el(row('Speed arrows')), 700, after=500)
    c.tap(c.el(row('Force arrows')), 500, after=700)
    c.key('Escape'); c.wait(3200)


@clip('ru-world', "await H.custom('Gravity', [" + FLOOR + ", ...[-5, 0, 5].map((x, i) => H.part('wheel', x, -6 + i, { r: 0.09, m: 0.5, e: 0.8, color: ['Blue', 'Orange', 'Green'][i] }))]);\n")
def _(c):
    c.tap(c.el(row('Gravity')), 700, after=600)
    c.tap(c.el("CLIP.text('#pick-menu .mi, #pick-menu button, [role=\"option\"], .mi', 'Moon')"), 600, after=500)
    c.tap('#btn-run', 600, after=4200)


# ---- Graphs -----------------------------------------------------------------------------------------
@clip('gp-open', "await H.example('Mass on a spring', { graph: false });\nH.A().scope.traces.length = 0; ")
def _(c):
    c.tap(c.part('block:1'), 600, after=600)
    c.tap(c.el("H.$('#insp .ro-graph')"), 700, after=600)
    c.tap('#btn-run', 600, after=3200)


@clip('gp-bands', "await H.example('Crank and piston');\nH.A().setRunning(true);\n")
def _(c):
    c.wait(900)
    c.tap('#scope-split', 700, after=1600)
    c.tap('#scope-freeze', 500, after=700)
    r = c.page.evaluate("() => { const r = H.$('#scope-canvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    c.hover([(r[0] + r[2] * 0.8, r[1] + r[3] * 0.4), (r[0] + r[2] * 0.4, r[1] + r[3] * 0.4), (r[0] + r[2] * 0.6, r[1] + r[3] * 0.4)], 1800)
    c.wait(500)


@clip('gp-pen', "await H.custom('Pen', H.of('Four-bar linkage').filter((p) => p.type !== 'pen'), { panel: false });\nH.dock('pen');\n")
def _(c):
    q = c.page.evaluate("() => pointsOf(CLIP.part('plate:1'))[2]")
    c.tap(PART.format('pen'), 600)
    c.tap(c.at(*q), 700, after=300)
    c.key('Escape'); c.wait(200)
    c.tap('#btn-run', 600, after=3400)


# ---- Water, sand and jelly --------------------------------------------------------------------------
@clip('wa-draw', "await H.custom('Tank', [H.tank(-7, -2, 14, 7), H.part('block', 3, -4, { w: 0.24, h: 0.24, m: 0.3, color: 'Orange' })], { panel: false });\nH.dock('water');\n")
def _(c):
    c.tap(PART.format('water'), 600, after=300)
    c.draw([c.at(-6.6, -1.6), c.at(-1.5, -1.7), c.at(-1.3, 1), c.at(-1.6, 4.6), c.at(-6.5, 4.7), c.at(-6.7, 1.5), c.at(-6.6, -1.4)], 1900, after=300)
    c.key('Escape'); c.wait(200)
    c.tap('#btn-run', 600, after=3000)


@clip('wa-pour', "await H.custom('Sandbox', [H.tank(-8, -3, 16, 8), H.part('block', -3, 4, { w: 0.24, h: 0.2, m: 0.25, color: 'Orange' }), H.part('block', 3, 4, { w: 0.2, h: 0.2, m: 0.2, color: 'Purple' })], { run: true });\nH.dock('sand');\n")
def _(c):
    c.tap(PART.format('water'), 500, after=250)
    a, b = c.at(-6, -5), c.at(3, -5)
    c.move(a, 450); c.page.mouse.down(); c._glide(*b, 1500); c._glide(*a, 1500); c.page.mouse.up()
    c.tap(PART.format('sand'), 600, after=250)
    c.move(c.at(5.5, -5), 450); c.page.mouse.down(); c.wait(1500); c.page.mouse.up()
    c.key('Escape'); c.move((880, 160), 400); c.wait(1500)


@clip('wa-tap', "await H.custom('Tap', [H.tank(-3, 0, 10, 5), H.part('tap', -4.2, -3, { v: 0.7, wide: 0.12 })]);\n")
def _(c):
    c.tap(c.part('tap:1'), 600, after=500)
    c.tap(c.el(row('Material')), 600, after=500)
    c.tap(c.el("CLIP.text('#pick-menu .mi, #pick-menu button, [role=\"option\"], .mi', 'Honey')"), 600, after=500)
    c.tap('#btn-run', 600, after=2200)
    h = c.page.evaluate("() => { const t = CLIP.part('tap:1'); return CLIP.world(...spot(t, -0.5, -tapHalf(t) - 0.35)); }")
    c.tap(h, 600, after=1500)                               # closed …
    c.tap(h, 150, after=1500)                               # … and open again


# ---- Shapes -----------------------------------------------------------------------------------------
@clip('sh-draw', "await H.custom('Shapes', [" + FLOOR + "], { panel: false });\n" + view(-10, -8, 10, 7))
def _(c):
    import math
    c.tap(PART.format('shape'), 600, after=300)
    pts = []
    for i in range(61):                                     # a rounded, wobbly stone
        a = -math.pi / 2 + i / 60 * math.tau
        r = 2.3 + 0.5 * math.sin(3 * a + 0.6)
        pts.append(c.at(-3 + r * math.cos(a), -3 + r * 0.85 * math.sin(a)))
    c.draw(pts, 1800, after=400)
    c.key('Escape'); c.wait(200)
    c.tap('#btn-run', 600, after=2600)


@clip('sh-corners', "await H.custom('Marbles', [H.tank(-9, 1.6, 18, 4), ...[0, 1, 2].map((i) => H.part('wheel', -7 + i * 1.7, -7 + i * 0.3, { r: 0.07, m: 0.3, color: ['Blue', 'Orange', 'Green'][i] }))]);\n")
def _(c):
    c.tap(PART.format('shape'), 600, after=300)
    P = [(-8, -4), (3, -0.5), (3, 0.3), (-8, -3)]
    for q in P + [P[0]]:
        c.tap(c.at(*q), 450, after=120)
    c.key('Escape'); c.wait(300)
    if not c.page.evaluate("() => H.A().editor.sel.size"):
        c.tap(c.part('shape:2'), 500, after=400)
    c.tap(c.el(row('Fixed')), 600, after=500)
    c.tap('#btn-run', 600, after=2800)


# ---- Load analysis ----------------------------------------------------------------------------------
@clip('lo-mode', "await H.example('Plank on two supports', { panel: false });\nH.A().setMode('run'); H.A().editor.fit(false);\n")
def _(c):
    c.tap('#btn-mode', 700, after=600)
    c.tap(c.el("CLIP.text('#mode-menu .mi', 'Load analysis')"), 600, after=1000)
    c.tap('#res-kinds [data-value]:nth-of-type(1)', 600, after=1000)
    c.tap('#res-kinds [data-value]:nth-of-type(2)', 500, after=1000)
    c.tap('#res-kinds [data-value]:nth-of-type(4)', 500, after=1300)


@clip('lo-move', "await H.example('Plank on two supports', { panel: false });\n")
def _(c):
    p = c.part('block:1')
    c.move(p, 600); c.page.mouse.down(); c.wait(120)
    s = c.page.evaluate('() => H.A().editor.scale')
    c._glide(p[0] + 3 * s, p[1], 1500); c.wait(300); c._glide(p[0] + s, p[1], 1200)
    c.page.mouse.up(); c.wait(1000)


@clip('lo-sheet', "await H.example('Plank on two supports', { panel: false });\n")
def _(c):
    c.tap('#res-table', 700, after=900)
    r = c.page.evaluate("() => { const r = H.$('#ld-canvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    y = r[1] + r[3] * 0.4
    c.hover([(r[0] + r[2] * 0.15, y), (r[0] + r[2] * 0.9, y), (r[0] + r[2] * 0.5, y)], 3200)
    c.wait(900)


# ---- Optics -----------------------------------------------------------------------------------------
@clip('op-new', "await H.example('Four-bar linkage', { graph: false });\n")
def _(c):
    c.menu('new')
    c.tap('#sheet-kind [data-value="optics"]', 700, after=700)
    c.tap('#sheet-infinite', 700, after=700)
    c.js('H.quiet()')
    c.tap(PART.format('laser'), 600, after=250); c.tap(c.at(-2, 1), 600, after=600)
    c.tap(PART.format('lens'), 600, after=250); c.tap(c.at(8, 1), 600, after=900)
    c.key('Escape'); c.wait(1000)


@clip('op-align', "await H.custom('Periscope', [H.part('laser', -9, 3, { w: 1.5 }), H.part('prism', 0, 3, { kind: '90', glass: 'N-BK7' }, { rot: -45 }), H.part('lens', 7, -1, { f: 60 }, { rot: 90 })], { optics: true, panel: false });\n" + view(-12, -8, 12, 7))
def _(c):
    p = c.part('prism:1'); c.move(p, 600); c.page.mouse.down(); c.wait(150)
    c._glide(p[0], p[1] - 60, 800); c.wait(300); c._glide(p[0], p[1] + 14, 900); c.wait(500); c.page.mouse.up(); c.wait(500)
    x = c.page.evaluate("() => { const b = app.editor.beamsNow(new Set()).find(([a, b]) => Math.abs(a[0] - b[0]) < 0.01 && Math.abs(a[1] - b[1]) > 4); return CLIP.world(b[0][0], -3); }")
    p = c.part('lens:1'); c.move(p, 700); c.page.mouse.down(); c.wait(150)
    c._glide(x[0] + 60, x[1], 1000); c._glide(x[0] + 3, x[1], 900); c.wait(900); c.page.mouse.up(); c.wait(600)
    c.key('Escape'); c.wait(1100)


@clip('op-turn', "await H.example('Three polarizers', { panel: true });\nawait H.select('polarizer:2');\n")
def _(c):
    for v in ('0', '20', '45', '70', '45'):
        c.tap(c.el(row('Axis')), 450, after=100); c.key('Control+a'); c.type(v); c.key('Enter'); c.wait(850)
    c.wait(700)


@clip('op-waves', "await H.custom('Two slits', [H.part('laser', 0, 0, { w: 2 }), H.part('slits', 5, 0, { n: 2, w: 40, d: 250 }), H.part('screen', 22, 0, { w: 8, h: 4, view: 'both', cs: 16, cx: -7, cy: -8 })], { optics: true, panel: true });\nawait H.select('slits:1');\n")
def _(c):
    for lab, v in (('Between their middles', '400'), ('Between their middles', '150'), ('Width', '20')):
        c.tap(c.el(row(lab)), 600, after=150); c.key('Control+a'); c.type(v); c.key('Enter'); c.wait(1400)


# ---- Space ------------------------------------------------------------------------------------------
@clip('sp-orbit', "await H.custom('Up to a higher orbit', [H.part('planet', 0, 0), H.part('craft', 7.2, 0, {}, { name: 'K1' })], { kind: 'space', panel: true, graph: false, settings: { unit: 1e6, rate: 1800 } });\nawait H.fly([-34, -26, 16, 26], 0); await H.select('K1'); CLIP.text('#insp button', 'Transfer to a height').scrollIntoView({ block: 'center' }); await H.sleep(300);\n")
def _(c):
    c.wait(300); c.tap(c.text('#insp button', 'Transfer to a height'), 700, after=600)
    c.key('Control+a'); c.type('20000'); c.wait(250); c.key('Enter'); c.wait(1400)
    c.tap('#btn-run', 800, after=300); c.wait(6500)


@clip('sp-along', "await H.example('Lagrange points', { run: true, panel: false }); await H.frame(); await H.sleep(1500);\n")
def _(c):
    c.wait(2300); c.tap('#view-chip button:last-child', 700, after=400); c.wait(3600)
    c.tap('#view-chip button:first-child', 600, after=400); c.wait(1800)


@clip('sp-follow', "await H.example('To the Moon', { run: false, panel: false, graph: false }); H.A().track(H.A().scene.settings.follow, false); await H.frame(); H.quiet();\n")
def _(c):
    c.tap(c.part('craft:1'), 700, after=600); c.tap('#sel-follow', 700, after=500); c.key('Escape')
    c.move(c.part('craft:1'), 500)
    for _i in range(5):
        c.wheel(0, -200); c.wait(110)
    c.tap('#btn-run', 700, after=200); c.wait(6500)


# ---- Rockets ----------------------------------------------------------------------------------------
FLY = "await H.example('Fly it yourself', { panel: false, graph: false }); H.quiet();\n"
SHOP = FLY + "H.A().flight.workshop(H.A().scene.components.find((c) => c.type === 'rocket')); await H.sleep(500); H.quiet();\n"
# (a flight that is already so many seconds old: the world runs ahead before the clip begins)
AHEAD = "const ahead = (T, d = 1, until = () => false) => { const w = H.A().world; w.budget = 1e4; w.paced = false; const end = w.t + T; while (w.t < end && !until(w)) w.advance(d); w.budget = 0; }, zoomed = (z) => { const f = H.A().flight; f.want = f.z = z; };\n"


def spot(c, x, y):
    """A place on the drawing, given in its metres."""
    return tuple(c.js(f"const r = document.querySelector('#ws-canvas').getBoundingClientRect(), S = app.flight.fitted_(); return [r.left + S.x + ({x}) * S.s, r.top + S.y - ({y}) * S.s]"))


def piece(c, k, side=False):
    """The middle of a part of a kind on the drawing: the lowest, or one at the right side."""
    p = c.js(f"const L = app.flight.plan.parts.filter((p) => p.k === '{k}').sort((a, b) => {'b.x - a.x' if side else 'a.y - b.y'})[0]; return [L.x, L.y]"); return spot(c, *p)


def shelf(c, tab, kind, nth=0):
    """A part on its shelf, brought into sight."""
    c.tap(f'#ws-tabs [data-k="{tab}"]', 420, after=520)
    x, y = c.js(f"const b = document.querySelectorAll('.ws-part[data-k={kind}]')[{nth}], l = document.querySelector('#ws-parts'), r = b.getBoundingClientRect(), q = l.getBoundingClientRect(); if (r.bottom > q.bottom - 4) l.scrollTop += r.bottom - q.bottom + 10; const s = b.getBoundingClientRect(); return [s.left + s.width / 2, s.top + s.height / 2]")
    return x, y


@clip('ws-door', FLY)
def _(c):
    c.wait(500); d = c.js('return app.flight.door'); p = (d[0] + d[2] / 2, d[1] + d[3] * 0.6)
    c.move(p, 1000); c.wait(1100); c.dbl(p, 60, after=2600)


@clip('ws-build', SHOP + "{ const f = H.A().flight; f.plan = { parts: [], stages: null }; f.picked.clear(); f.keep(); }\n")
def _(c):
    for tab, kind, nth, x, y in (('Tanks', 'tank', 2, 0.1, 4.1), ('Command', 'capsule', 0, 0.3, 9.9), ('Rocket engines', 'engine', 1, 0.3, -1.8), ('Boosters', 'ssep', 0, 2.2, 4), ('Boosters', 'srb', 1, 3, 4.1), ('Stages and landing', 'chute', 0, 0.2, 12)):
        p = shelf(c, tab, kind, nth); c.drag(p, spot(c, x, y), 850, after=450)
    c.wait(500); c.tap('#ws-fly', 700, after=1500); c.key('Space'); c.wait(2300)


@clip('ws-size', SHOP)
def _(c):
    c.tap(piece(c, 'tank'), 700, after=500)
    for k in ('h', 'w'):
        g = c.js("const r = document.querySelector('#ws-canvas').getBoundingClientRect(), g = app.flight.grips.find((q) => q.k === '" + k + "'); return [r.left + g.x, r.top + g.y]")
        c.drag(tuple(g), (g[0] + 14, g[1]) if k == 'w' else (g[0], g[1] + 70), 1100, after=700)
    c.tap(c.text('#ws-values .dd', 'White'), 600, after=350); c.tap(c.text('#pick-menu .mi', 'Orange foam'), 500, after=700)
    p = piece(c, 'capsule'); c.drag(p, (p[0] + 110, p[1] + 90), 900, after=1000); c.tap('#ws-tools [data-t="undo"]', 600, after=1000)


@clip('ws-stages', "await H.example('A rocket of your own', { panel: false, graph: false }); H.quiet(); H.A().setRunning(false); H.A().resetSim(); H.A().flight.workshop(H.A().scene.components.find((c) => c.type === 'rocket')); await H.sleep(500); H.quiet(); document.querySelector('#ws-order').scrollIntoView({ block: 'center' }); await H.sleep(200);\n")
def _(c):
    mid = "const r = {}.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]"
    c.move(tuple(c.js(mid.format("document.querySelectorAll('#ws-order .st-row')[1].querySelector('.st-chip')"))), 700); c.wait(800)
    a = c.js(mid.format("document.querySelectorAll('#ws-order .st-row')[2].querySelectorAll('.st-chip')[1]")); b = c.js(mid.format("document.querySelectorAll('#ws-order .st-row')[0]")); c.drag(tuple(a), tuple(b), 1000, after=900)
    c.js("document.querySelector('#ws-suggest').scrollIntoView({ block: 'center', behavior: 'smooth' })"); c.wait(900); a = c.js(mid.format("document.querySelectorAll('#ws-order .st-row')[1].querySelector('.st-chip')")); c.move(tuple(a), 600); c.wait(500); c.tap('#ws-suggest', 700, after=1800)


@clip('ro-fly', FLY)
def _(c):
    c.wait(300); c.tap('#flight-hud .fh-stage', 800, after=3300)
    c.move('#flight-hud [data-turn="-1"]', 500); c.page.mouse.down(); c.wait(650); c.page.mouse.up(); c.wait(2600)


@clip('ro-deck', FLY + AHEAD + "{ const a = H.A(), e = a.world.els.get('r'); a.world.stage(e); ahead(30); e.th -= 0.35; e.hold = 'f'; ahead(28); zoomed(0.012); } H.A().setRunning(true);\n")
def _(c):
    c.wait(900); c.tap('#flight-hud [data-act="cut"]', 700, after=900); c.tap('.fd-modes [data-hold="b"]', 600, after=1300); c.tap('.fd-modes [data-hold="f"]', 500, after=900); c.tap('#flight-hud [data-act="full"]', 600, after=900)
    c.tap('#btn-flight', 700, after=1300); c.tap('#btn-flight', 300, after=900)


@clip('ro-stage', "await H.example('Into orbit', { panel: false, graph: false });\n" + AHEAD + "{ const a = H.A(); ahead(400, 0.5, (w) => w.shedding.length || ((v) => { const g = v.tanks[v.parts.find((p) => p.on)?.feed?.[0]]; return g && g.fuel / g.cap < 0.03; })(w.els.get('r').veh)); a.scene.settings.rate = 1; zoomed(3.4); a.updateSpeedTitle(); } H.quiet(); H.A().setRunning(true);\n")
def _(c):
    c.page.wait_for_function("() => app.world.shedding.length", timeout=15000)
    c.wait(1500); c.tap('.fh-watch .dd', 700, after=500); c.tap(c.text('#pick-menu .mi', 'Stage 1'), 500, after=2200)
    c.tap('.fh-watch .dd', 500, after=450); c.tap(c.text('#pick-menu .mi', 'R1'), 500, after=1500)


@clip('ro-fairing', "await H.example('Into orbit', { panel: false, graph: false }); { const a = H.A(), c = a.scene.components.find((q) => q.type === 'rocket'); c.props.which = 'explorer'; c.props.h = 300; c.props.color = 'Teal'; a.commit(); a.resetSim(); a.flight.open(c.id); }\n" + AHEAD + "{ const a = H.A(); ahead(400, 0.5, (w) => w.els.get('r').see?.h > 85.5e3); a.scene.settings.rate = 1; zoomed(6.2); a.updateSpeedTitle(); } H.quiet(); H.A().flight.toggleDeck(false); H.A().setRunning(true);\n")
def _(c):
    c.page.wait_for_function("() => app.world.shedding.some((o) => o.of?.shell)", timeout=20000); c.move((760, 520), 300); c.wait(2600); c.wheel(0, 260); c.wait(2200)


@clip('ro-map', quality=58, fps=11, setup="await H.example('Into orbit', { panel: false, graph: false });\n" + AHEAD + "ahead(330); zoomed(1); H.quiet(); H.A().setRunning(true);\n")
def _(c):
    c.move((512, 250), 500)
    for _i in range(60):
        if not c.js('return app.flight.on'): break
        c.wheel(0, 160); c.wait(70)
    c.wait(2200); c.move(c.part('rocket:1'), 700)
    for _i in range(60):
        if c.js('return app.flight.on'): break
        c.wheel(0, -200); c.wait(60)
    for _i in range(90):
        if c.js('return app.flight.want * app.flight.size(app.flight.el)[0] > 170'): break
        c.wheel(0, -160); c.wait(70)
    c.wait(1900)


@clip('ro-land', "await H.example('Down onto the Moon', { panel: false, graph: false });\n" + AHEAD + "ahead(3000, 0.5, (w) => w.els.get('r').see?.h < 95); H.A().scene.settings.rate = 2; H.A().updateSpeedTitle(); zoomed(17); H.quiet(); H.A().setRunning(true);\n")
def _(c):
    c.move((300, 180), 300); c.page.wait_for_function("() => app.world.els.get('r').landed", timeout=40000); c.wait(2400); c.move('#flight-report [data-r="again"]', 700); c.wait(1500)


@clip('sp-near', "await H.example('A satellite that stands still', { panel: false, graph: false, run: true }); H.quiet(); await H.sleep(600);\n", quality=58, fps=11)
def _(c):
    c.move(c.part('craft:1'), 800)
    for _i in range(60):
        if c.js('return app.flight.on'): break
        c.wheel(0, -200); c.wait(70)
    for _i in range(40):
        if c.js('return app.flight.want * 7 > 150'): break
        c.wheel(0, -160); c.wait(70)
    c.wait(2600)


# ---- Heat and engines -------------------------------------------------------------------------------
@clip('he-engine', "await H.example('Petrol engine', { panel: false, graph: false }); await H.frame(); H.quiet();\n")
def _(c):
    c.tap('#btn-run', 700, after=300); c.move((512, 560), 500); c.wait(6500)


@clip('he-mix', "await H.example('Hot and cold mix', { panel: false, graph: false }); await H.frame(); H.quiet();\n")
def _(c):
    c.wait(400); c.tap('#btn-run', 700, after=300); c.move((512, 560), 500); c.wait(6500)


@clip('he-wall', "await H.example('One pane or two', { panel: false, graph: false }); await H.frame(); H.zoom(0.86); H.quiet();\n")
def _(c):
    c.wait(400); c.tap('#btn-run', 700, after=300); c.move((512, 560), 500); c.wait(6000)


# ---- Fields and waves -------------------------------------------------------------------------------
@clip('fi-charge', "await H.example('Two opposite charges', { panel: false }); await H.fly([-14, -9, 14, 9], 0); H.quiet();\n")
def _(c):
    a = c.part('charge:1'); c.move(a, 700); c.page.mouse.down(); c.wait(150)
    for dx, dy in ((60, -110), (-60, 60), (90, 90)):
        c._glide(a[0] + dx, a[1] + dy, 1100)
    c.wait(100); c.page.mouse.up(); c.wait(1500)


@clip('fi-beam', "await H.example('Cathode ray tube', { panel: false, graph: false, run: true }); await H.frame(); H.quiet();\n")
def _(c):
    c.wait(5000)


@clip('fi-waves', "await H.example('Two sources', { panel: false, graph: false, run: true }); await H.fly([-20, -13, 20, 13], 0); H.quiet(); await H.sleep(2500);\n")
def _(c):
    c.wait(1500); a = c.part('wsource:1'); c.drag(a, (a[0], a[1] - 70), 1300, after=300); c.key('Escape'); c.wait(3500)


# ---- Pneumatics, hydraulics and step charts ---------------------------------------------------------
CALM = "H.A().settings.tooltips = false; H.quiet();\n"                       # (nothing covers what moves)


def port(c, name, n):
    """A port of a part (fluidics) on the screen."""
    return tuple(c.page.evaluate("([a, n]) => { const q = KINDS.fluid.portsOf(CLIP.part(a)).find((o) => o.n === n); return CLIP.world(q.x, q.y); }", [name, n]))


def pick(c, label, name):
    """A name chosen from the menu beside a value."""
    c.tap(c.el(f"[...document.querySelectorAll('#insp .irow')].find((r) => r.offsetParent && r.dataset.key === {label!r}).querySelector('.combo > button')"), 650, after=450)
    c.tap(c.el(f"[...document.querySelectorAll('#pick-menu .mi')].find((e) => e.textContent.trim() === {name!r})"), 500, after=600)


@clip('fl-join', "await H.custom('Air', [H.part('cyl', 0, -8, {}, { name: 'A' }), H.part('v52', 0, 1, { l: 'button', r: 'spring' }, { name: '1V1' }), H.part('airsrc', 0, 6, {}, { name: '0Z1' })], { kind: 'fluid', panel: false, graph: false });\n" + view(-11, -11, 13, 8.5) + "H.A().toldEnds = true; " + CALM)
def _(c):
    for a, b in ((('0Z1', '1'), ('1V1', '1')), (('1V1', '4'), ('A', '1')), (('1V1', '2'), ('A', '2'))):
        c.drag(port(c, *a), port(c, *b), 850, after=250)
    c.js("H.A().editor.sel.clear(); H.A().selectionChanged();")
    c.tap('#btn-run', 650, after=400)
    c.move(c.at(-7, 1), 600); c.page.mouse.down(); c.wait(1300); c.page.mouse.up(); c.wait(1100)


@clip('fl-press', "await H.example('How fast it goes', { panel: false, graph: false }); { const a = H.A(), v = CLIP.part('1V1'); v.props.l = 'button'; a.commit(); } " + view(-12, -16, 13, 9.5) + CALM + "H.A().setRunning(true); await H.sleep(700);\n")
def _(c):
    p = c.at(-7, 0)
    c.move(p, 700); c.page.mouse.down(); c.wait(2300); c.page.mouse.up(); c.wait(200)
    c.move(c.at(-9, 5), 500); c.wait(1500); c.tap(p, 600, after=2600)


@clip('fl-label', "await H.example('To and fro', { panel: true, graph: false }); { const a = H.A(), k = CLIP.part('A'), v = CLIP.part('1S2'); k.props.marks = 'A0 0'; v.props.ml = 'A0'; a.commit(); } H.A().settings.tooltips = false; await H.fly([-34, -22, 23, 24], 0); await H.select('A'); H.$('#insp .labels').scrollIntoView({ block: 'center' }); H.quiet(); await H.sleep(300);\n")
def _(c):
    c.tap(c.el("CLIP.text('#insp .labels button', 'Add a label')"), 800, after=900)
    c.tap(c.at(12, 9), 800, after=600)
    pick(c, 'ml', 'A1'); c.wait(300)
    c.tap('#btn-run', 700, after=300); c.tap(c.at(-18, 15), 800, after=4200)


@clip('fl-relay', "await H.example('Relay that holds itself', { panel: false, graph: false, run: true }); await H.frame(); " + CALM)
def _(c):
    c.wait(300); c.tap(c.part('S1'), 800, after=1900); c.tap(c.part('S2'), 800, after=1700)


@clip('fl-oil', "await H.example('Clamp first, then drill', { panel: false, graph: false, run: true }); await H.frame(); " + CALM)
def _(c):
    c.wait(300); p = c.at(-5.3, 5); c.tap(p, 800, after=300); c.move(c.at(8, 14), 600); c.wait(6300)


@clip('gc-build', "await H.custom('A chart', [H.part('v52', 14, 12, { l: 'coil', yl: '1M1', r: 'spring' }, { name: '1V1' }), H.part('ebutton', 14, 0, {}, { name: 'S1' }), H.part('gstep', 0, 0, { first: true }, { name: '1' })], { kind: 'fluid', panel: true, graph: false }); H.A().setRunning(false); H.A().resetSim(); " + view(-19, -7, 23, 16) + "await H.select('1'); " + CALM)
def _(c):
    press = lambda t: c.tap(c.el(f"CLIP.text('#insp button', {t!r})"), 650, after=500)
    press('Add the next step'); pick(c, 'cond', 'S1')
    c.tap(c.part('2'), 650, after=350); press('Add an action'); pick(c, 'what', '1M1')
    c.tap(c.part('2'), 550, after=350); press('Add the next step'); c.wait(1200)


@clip('gc-run', "await H.example('Two things at once', { panel: false, graph: false, run: true }); await H.frame(); " + CALM)
def _(c):
    c.wait(400); c.tap(c.part('S1'), 800, after=2700); c.tap(c.part('S1'), 300, after=2900)


# ---- Measurements and solutions ---------------------------------------------------------------------
@clip('me-sheet', "await H.example('Magneto-optics: TGG crystal', { panel: false }); await H.frame();\n")
def _(c):
    c.wait(700)
    p = c.page.evaluate("() => { const q = SHEET_PILL(cardBox(CLIP.part('sheet:1'))); return CLIP.world(q[0] + q[2] / 2, q[1] + q[3] / 2); }")
    c.tap(p, 800, after=1800)
    c.js("H.$('#bn-how-box').scrollIntoView({ behavior: 'smooth', block: 'center' });")
    c.move(c.el("H.$('#bn-how-box')"), 900); c.wait(2600)


@clip('me-sweep', "await H.example('Potassium permanganate, thinner and thinner', { panel: false });\nH.A().bench.change((t) => { t.rows = []; delete t.res; }); await H.sleep(300); H.A().openBench(); await H.sleep(500); H.$('#bn-go').scrollIntoView({ block: 'center' }); await H.sleep(300);\n")
def _(c):
    c.tap('#bn-go', 800, after=300)
    c.page.wait_for_function("() => !app.bench.busy", timeout=15000)
    c.wait(400); c.js("H.$('#bn-canvas').scrollIntoView({ behavior: 'smooth', block: 'center' })"); c.wait(2200)


@clip('me-micro', "await H.custom('Under the microscope', [H.part('microscope', 0, 0, { cs: 16, cx: 13, cy: 0, what: 'lines', obj: '20' })], { optics: true, panel: true });\nawait H.select('microscope:1');\n")
def _(c):
    for v in ('5×', '50×', '100× / 1.3'):
        c.tap(c.el(row('Objective')), 600, after=450)
        c.tap(c.el(f"[...document.querySelectorAll('.mi, [role=option]')].filter((e) => e.offsetParent).find((e) => e.textContent.trim().startsWith({v!r}))"), 500, after=1300)


@clip('me-mix', "await H.custom('Acid and lye', H.of('Acid, lye and an indicator').filter((p) => p.type !== 'text' && p.type !== 'sheet'), { optics: true, panel: true });\nawait H.select('cuvette:1'); CLIP.row('Its volume').scrollIntoView({ block: 'center' }); await H.sleep(300);\n")
def _(c):
    for v in ('8', '10', '12'):
        c.tap(c.el(row('Its volume')), 600, after=150); c.key('Control+a'); c.type(v); c.key('Enter'); c.wait(1500)


# ---- Nova -------------------------------------------------------------------------------------------
@clip('nv-key', "await H.example('Crank and piston', { graph: false });\nH.A().openSettings(); await H.sleep(500); H.$('#ai-group').scrollIntoView({ block: 'center' }); await H.sleep(300);\n")
def _(c):
    c.tap('#ai-provider [data-value="anthropic"]', 700, after=700)
    c.tap('#ai-provider [data-value="openai"]', 600, after=700)
    c.tap('#ai-provider [data-value="gemini"]', 600, after=700)
    c.tap('#ai-key', 600, after=1200)


@clip('nv-open', "await H.example('Crank and piston', { panel: false, graph: false });\n")
def _(c):
    c.menu('nova')
    c.wait(1200)
    c.move(c.el("document.querySelector('.nv-chip')"), 700); c.wait(700)
    c.move(c.el("document.querySelectorAll('.nv-chip')[1]"), 500); c.wait(1200)


@clip('nv-ask', "await H.example('Crank and piston', { panel: false, graph: false });\n")
def _(c):
    c.tap(c.part('bar:1'), 700, after=600)
    c.tap('#sel-ai', 700, after=2200)


# ---- Groups and stickers ----------------------------------------------------------------------------
CART = "[H.line('ground', -9, 5, 9, 5), H.part('block', -3, 3, { w: 0.5, h: 0.14, color: 'Blue' }, { id: 'cart' }), H.part('wheel', -4.6, 4.2, { r: 0.08, color: 'Orange' }), H.part('wheel', -1.4, 4.2, { r: 0.08, color: 'Orange' }), H.part('pin', -4.6, 3.5), H.part('pin', -1.4, 3.5)]"


@clip('gr-group', "await H.custom('Cart', " + CART + ", { panel: false });\n")
def _(c):
    c.drag(c.at(-7, 1), c.at(0.5, 5.8), 900, after=500)
    if c.page.evaluate("() => H.A().editor.sel.has(CLIP.part('ground:1').id)"):
        c.page.evaluate("() => { const s = H.A().editor.sel; s.delete(CLIP.part('ground:1').id); H.A().selectionChanged(); }")
    c.tap('#sel-group', 600, after=700)
    p = c.part('cart')
    c.drag(p, (p[0] + 190, p[1] - 90), 1000, after=1000)


@clip('gr-sticker', "await H.custom('Cart', " + CART + ", { panel: false });\nawait H.keepIn(() => WB.stickers.open());\nH.A().editor.sel = new Set(H.A().scene.components.filter((c) => c.type !== 'ground').map((c) => c.id)); H.A().selectionChanged(); H.quiet();\n")
def _(c):
    c.tap('#sel-sticker', 700, after=1200)
    c.tap(c.text('#gallery button', 'Save here'), 700, after=1500)


@clip('gr-place', BLANK + "await H.keepIn(() => WB.stickers.open());\n")
def _(c):
    c.tap('#btn-sticker', 700, after=1200)
    c.tap(c.el("document.querySelector('#gallery .g-icon')"), 700, after=1200)
    c.tap(c.el("document.querySelector('#gallery .g-icon')"), 700, after=1200)
    c.tap((560, 330), 700, after=700)
    c.key('Escape')
    c.tap('#btn-run', 600, after=2200)


# ---- Saving and sharing -----------------------------------------------------------------------------
@clip('sv-menu', "await H.example('Walking legs', { graph: false });\nawait H.keepIn(() => H.$('[data-act=\"gallery\"]').click());\nH.quiet();\n")
def _(c):
    c.menu()
    c.tap('#mi-save-gallery', 600, after=1200)
    c.menu('gallery')
    c.wait(1800)


@clip('sv-export', "await H.example('Walking legs', { graph: false });\n")
def _(c):
    c.menu('export')
    c.wait(400)
    c.tap('[data-seg="format"] [data-value="svg"]', 700, after=600)
    c.tap('[data-seg="style"] [data-value="print"]', 600, after=600)
    c.tap('[data-seg="format"] [data-value="pdf"]', 600, after=1400)


@clip('sv-share', "await H.example('Walking legs', { graph: false });\n")
def _(c):
    c.menu('share')
    c.wait(1000)
    c.tap('#share-copy', 700, after=1600)


# ---- Live boards ------------------------------------------------------------------------------------
@clip('li-laser', "await H.example('Planetary gears', { panel: false, graph: false, run: true });\n")
def _(c):
    c.tap('[data-tool="laser"]', 450, after=250)
    c.js('CLIP.quiet(true)')
    x, y = c.page.evaluate("() => { const b = H.A().scene.components.map(worldBox), m = (i, f) => f(...b.map((q) => q[i])); return CLIP.world((m(0, Math.min) + m(2, Math.max)) / 2, (m(1, Math.min) + m(3, Math.max)) / 2); }")
    c.hover([(x + 60, y - 40), (x, y - 90), (x - 80, y), (x, y + 90), (x + 90, y), (x + 20, y - 80)], 2400)
    c.wait(900)
    c.js('CLIP.quiet(false)')


@clip('li-people', "await H.example('Planetary gears', { graph: false });\nawait H.menu('share'); await H.sleep(1200); H.A().closeSheets(); await H.sleep(400); H.quiet();\n")
def _(c):
    c.tap('#live-pill', 700, after=1600)
    c.key('Escape'); c.wait(300)
    c.menu('share')
    c.wait(1500)


# ---- Look and language ------------------------------------------------------------------------------
SETTINGS = "await H.example('Walking legs', { graph: false });\nH.A().openSettings(); await H.sleep(500);\n"


@clip('lk-theme', SETTINGS)
def _(c):
    t = c.page.evaluate("() => H.dark() ? 'light' : 'dark'")
    back = 'dark' if t == 'light' else 'light'
    c.tap(f'[data-seg="theme"] [data-value="{t}"]', 700, after=1200)
    c.tap(f'[data-seg="theme"] [data-value="{back}"]', 600, after=900)
    c.tap('[data-seg="grid"] [data-value="lines"]', 600, after=1200)


@clip('lk-lang', SETTINGS)
def _(c):
    c.tap('#lang-btn', 700, after=700)
    c.tap('#lang-menu [data-lang="hu"]', 700, after=1600)
    c.tap('#lang-btn', 600, after=600)
    c.tap('#lang-menu [data-lang="en"]', 600, after=1200)


@clip('ro-dock', "await H.example('Two ships dock', { panel: false, graph: false });\n" + AHEAD + "{ const a = H.A(); ahead(300, 0.2, (w) => { const r = w.els.get('r'), t = w.els.get('station'); return Math.hypot(r.X - t.X, r.Y - t.Y) < 17; }); a.scene.settings.rate = 2; a.updateSpeedTitle(); zoomed(15); } H.quiet(); H.A().setRunning(true);\n")
def _(c):
    c.move((700, 170), 300); c.page.wait_for_function("() => app.world.els.get('r').docked || app.world.els.get('station').docked", timeout=40000); c.wait(3000)


@clip('ro-burn', "await H.example('Home without a heat shield', { panel: false, graph: false });\n" + AHEAD + "ahead(3000, 1, (w) => w.t > 1640); H.A().scene.settings.rate = 10; H.A().updateSpeedTitle(); zoomed(26); H.quiet(); H.A().setRunning(true);\n")
def _(c):
    c.move((620, 345), 300); c.page.wait_for_function("() => app.world.els.get('r').down || !app.world.els.get('r').veh.ctrl", timeout=40000); c.wait(3200)


# (time that passes as in the app, with the marks one can go back to)
KEPT = "const along = (T) => { const a = H.A(), w = a.world; w.budget = 1e4; w.paced = false; const end = w.t + T; while (w.t < end) { w.advance(Math.min(2, end - w.t + 1e-3)); a.keepTime(); } w.budget = 0; };\n"


@clip('ro-plan', "await H.example('Plan it yourself', { panel: false, graph: false }); H.quiet();\n")
def _(c):
    c.wait(500); c.tap('[data-ft="plan"]', 800, after=1700); c.tap('.fd-target [data-to]', 700, after=600)
    c.page.wait_for_function("() => app.world.one('r').F > 0", timeout=40000); c.wait(2600)


@clip('ro-more', "await H.example('Build a space station', { panel: false, graph: false });\n" + AHEAD + "{ const a = H.A(); ahead(9000, 20, (w) => w.els.get('r').docked || w.els.get('station').docked); a.setRunning(false); a.scene.settings.rate = 2; a.updateSpeedTitle(); zoomed(11); } H.quiet();\n")
def _(c):
    c.wait(1300); c.tap('#flight-chip [data-new]', 800, after=1500); c.tap('#ws-fly', 800, after=1100); c.tap('#btn-run', 700, after=3600)


@clip('ro-rewind', "await H.example('Into orbit', { panel: false, graph: false });\n" + KEPT + "{ const a = H.A(), f = a.flight; a.setRunning(false); along(620); for (const T of [190, 0]) { f.another(); a.closeSheet('#workshop'); if (T) along(T); } f.open(a.flights[1].id); f.want = f.z = 3.2; a.setRunning(false); a.scene.settings.rate = 3; a.updateSpeedTitle(); } H.quiet();\n")
def _(c):
    c.wait(500); c.tap('#btn-reset', 800, after=1300); c.move(c.text('#rw-list .mi', 'To the last event'), 600); c.wait(600)
    p = c.js("const r = document.querySelector('#rw-track').getBoundingClientRect(); return [r.left + r.width * 0.55, r.top + r.height / 2, r.width]"); c.drag((p[0], p[1]), (p[0] - p[2] * 0.4, p[1]), 1300, after=700)
    c.tap(c.text('#rw-list .mi', 'To the last launch'), 800, after=1000); c.tap('#btn-run', 700, after=3000)
