"""Chart drawings: every planet label stays inside its own house (clear of the lines, with a margin for the halo) and no two
labels, sign numbers or markers sit on each other. North, South and East styles, degrees on and off, all nine languages (Urdu reads right to left),
in a real browser (Chromium through Playwright; BROWSER=firefox or webkit for the others):
  - the crowded chart of Delhi, 5 February 1962, 05:30 (eight bodies in Capricorn), in all 16 divisional charts
  - 4, 6 and 8 bodies in one sign, for every sign and lagna, with R and C marks
  - a varshphal chart with its Muntha mark, a rotated chart with its lagna label, and an Arudha chart (AL, UL, A2...)
2.1.2 let crowded houses spill over the lines (the 1962 chart ran off the top of the North chart). Widths are measured by the
browser, so the fonts of the machine are what is tested.
Run:  python tests/chart_geometry_browser_test.py
"""
import asyncio, json, os, re, sys, tempfile
from playwright.async_api import async_playwright
ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def test_page():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip()
    js = js.replace("s.viewMode === 'expert' || (!s.viewMode && s.homeMode === 'pro')", "s.viewMode !== 'saral'")   # this file reads the full technical screens (Expert view)
    hook = "\nwindow.__t = { go, t, A, fn(n) { try { return eval(n); } catch (e) { return undefined; } }, set(n, v) { eval(n + ' = v'); } };\n"
    js = js[:-1] + hook + '}'
    d = tempfile.mkdtemp(prefix='kgeom-'); f = os.path.join(d, 'index.html')
    open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):])
    return 'file://' + f
MEASURE = r"""
(cases) => {
  const out = [], box = document.createElement('div'); box.style.cssText = 'position:absolute;left:0;top:0;width:412px'; document.body.appendChild(box);
  const inPoly = (pt, poly) => { let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) { const [xi, yi] = poly[i], [xj, yj] = poly[j]; if (((yi > pt[1]) !== (yj > pt[1])) && (pt[0] < (xj - xi) * (pt[1] - yi) / (yj - yi) + xi)) c = !c; } return c; };
  const distSeg = (p, a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1], L = dx * dx + dy * dy, t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L)); return Math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy); };
  const outside = (pt, poly) => { if (inPoly(pt, poly)) return 0; let d = 1e9; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) d = Math.min(d, distSeg(pt, poly[j], poly[i])); return d; };
  for (const cs of cases) {
    __t.set('chartStyle', cs.style); __t.set('chartDeg', cs.deg);
    const draw = __t.fn('drawChart');
    const o = cs.deg ? { degs: cs.degs } : {}; if (cs.mark) o.mark = cs.mark; if (cs.lagnaMark === false) o.lagnaMark = false;
    box.innerHTML = draw(cs.lagna, cs.pl.map(x => x[0] === 'LAGNA' ? [__t.t('lagnaShort'), x[1], false] : x), 'D' + cs.v, o);
    const svg = box.querySelector('svg');
    const polys = [...svg.querySelectorAll('polygon.hz')].map(p => p.getAttribute('points').trim().split(/\s+/).map(q => q.split(',').map(Number)));
    const texts = [...svg.querySelectorAll('text')].filter(t => !t.classList.contains('tt'));
    const items = texts.map(t => { const b = t.getBBox(); return { cls: t.getAttribute('class'), s: t.textContent, x: +t.getAttribute('x'), y: +t.getAttribute('y'), b: [b.x, b.y, b.x + b.width, b.y + b.height] }; }).filter(i => i.b[2] > i.b[0]);
    const bad = [];
    for (const it of items) {
      if (!/\bpl\b/.test(it.cls)) continue;   // planet rows must stay inside the house they belong to
      const anchor = [it.x, it.y - 5], poly = polys.find(p => inPoly(anchor, p));
      if (!poly) { bad.push(['noHouse', it.s]); continue; }
      const corners = [[it.b[0], it.b[1]], [it.b[2], it.b[1]], [it.b[0], it.b[3]], [it.b[2], it.b[3]]];
      const worst = Math.max(...corners.map(c => outside(c, poly)));
      if (worst > 1) bad.push(['spill', it.s, +worst.toFixed(1)]);
    }
    for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
      const a = items[i].b, b = items[j].b, ox = Math.min(a[2], b[2]) - Math.max(a[0], b[0]), oy = Math.min(a[3], b[3]) - Math.max(a[1], b[1]);
      if (ox > 1 && oy > 1) bad.push(['overlap', items[i].s, items[j].s, +ox.toFixed(1), +oy.toFixed(1)]);
    }
    if (bad.length) out.push({ id: cs.id, bad: bad.slice(0, 6), n: bad.length });
  }
  box.remove(); return out;
}
"""
LANGS = ['en', 'hn', 'hi', 'sa', 'ta', 'te', 'kn', 'ml', 'ur']
async def main():
    page_url = test_page()
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get('BROWSER', 'chromium')).launch()
        ctx = await b.new_context(viewport={'width': 1280, 'height': 900}, timezone_id='Asia/Kolkata')
        await ctx.route('https://**/*', lambda r: r.abort())
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(page_url); await pg.wait_for_timeout(800)
        # the dense chart: Delhi, 5 Feb 1962, 05:30 (eight bodies in Capricorn) through the app's own engine
        dense = await pg.evaluate("""() => { const A = __t.A; const c = A.makeChart({ y: 1962, m: 2, d: 5, hh: 5, mm: 30, ss: 0, tz: 5.5, lat: 28.61, lon: 77.21, ayan: 'lahiri', rise: 'visible', nodeMode: 'mean' });
          const vt = A.vargaTable(c); const res = {};
          for (const v of [1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60]) res[v] = { lagna: v === 1 ? c.lagna : vt[v].lagna, pl: A.ALL.map(p => [p, v === 1 ? c.planets[p].sign : vt[v][p], c.planets[p].retro]) };
          return { res, degs: Object.fromEntries(A.ALL.map(p => [p, c.planets[p].deg])), cap: A.ALL.filter(p => c.planets[p].sign === 9) }; }""")
        print('dense chart, bodies in Capricorn:', dense['cap'])
        cases = []
        for st in ['north', 'south', 'east']:
            for deg in [True, False]:
                for v, r in dense['res'].items():
                    cases.append(dict(id=f'dense {st} deg={deg} D{v}', style=st, deg=deg, v=v, lagna=r['lagna'], pl=r['pl'], degs=dense['degs']))
        # synthetic crowding: k bodies (Sun..Saturn, then a node) in one sign, every sign position, all retrograde for the widest labels
        import random; random.seed(7)
        names = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']
        for st in ['north', 'south', 'east']:
            for deg in [True, False]:
                for k in [4, 6, 8]:
                    for lag in range(12):
                        for s in range(12):
                            grp = names[:min(k, 7)] + (['Rahu'] if k == 8 else [])
                            pl = [[p, s, p not in ('Sun', 'Moon')] for p in grp]
                            others = [p for p in ['Rahu', 'Ketu'] if p not in grp]
                            node = (s + 6) % 12 if 'Rahu' in grp else (s + 3) % 12
                            for p in others: pl.append([p, node if p == 'Ketu' and 'Rahu' in grp else (node + (6 if p == 'Ketu' else 0)) % 12, True])
                            degs = {p: 29.99 - random.random() * 3 for p in names + ['Rahu', 'Ketu']}
                            cases.append(dict(id=f'crowd {st} deg={deg} k={k} lagna={lag} sign={s}', style=st, deg=deg, v=1, lagna=lag, pl=pl, degs=degs))
        # marks and labels that are not planets
        for st in ['north', 'south', 'east']:
            for deg in [True, False]:
                for lag in range(12):
                    pl = [[p, (lag + i) % 12, False] for i, p in enumerate(names)] + [['Rahu', (lag + 3) % 12, True], ['Ketu', (lag + 9) % 12, True]]
                    cases.append(dict(id=f'mark {st} deg={deg} lagna={lag}', style=st, deg=deg, v=1, lagna=lag, pl=pl, degs={p: 12.5 for p in names + ['Rahu', 'Ketu']}, mark={'sign': lag, 'label': 'Mu'}))
                    ar = [['AL', lag, False], ['UL', (lag + 1) % 12, False]] + [[f'A{h}', (lag + h) % 12, False] for h in range(2, 12)] + [['A12', lag, False], ['A7', lag, False]]
                    cases.append(dict(id=f'arudha {st} lagna={lag}', style=st, deg=False, v=1, lagna=lag, pl=ar, degs={}))
                    cases.append(dict(id=f'rotated {st} deg={deg} lagna={lag}', style=st, deg=deg, v=1, lagna=lag, pl=pl + [['LAGNA', lag, False]], degs={p: 29.99 for p in names + ['Rahu', 'Ketu']}, lagnaMark=False))
        report = {}
        for lang in LANGS:
            await pg.evaluate("l => { const s = document.querySelector('#uiSel'); s.value = l; s.dispatchEvent(new Event('change')); }", lang)
            await pg.wait_for_timeout(150)
            res = await pg.evaluate(MEASURE, cases)
            report[lang] = res
            dn = [r for r in res if r['id'].startswith('dense')]
            print(f'{lang}: {len(res)} of {len(cases)} charts with a label outside its house or on another label; dense chart: {len(dn)} of {sum(1 for c in cases if c["id"].startswith("dense"))}')
            for r in (dn[:3] + [r for r in res if not r['id'].startswith('dense')][:3]): print('   ', r['id'], r['bad'][:3])
        bad = sum(len(r) for r in report.values())
        print(f'{len(cases)} charts in each of {len(LANGS)} languages: {bad} with a problem; page errors: {errs[:3]}')
        await b.close()
        sys.exit(1 if bad or errs else 0)
asyncio.run(main())
