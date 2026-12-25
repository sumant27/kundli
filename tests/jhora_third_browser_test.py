"""3.1.1 (build 31102): a third look against PyJHora, the open port of Jagannatha Hora (tests/jhora-third-reference.json, 200 random births, made by
tools/audit/jhora_third_ref.py): the ties between lords that make a Raja yoga and Dharma-Karmadhipati, in the engine and on the cards, the five-fold
friendship, whom a planet looks at, the sign drishti of Jaimini, the yearly Mudda dasha, all planets on one side of the nodes, Gand Mool, argala on
the lagna, and which planets close in on each other by the Tajik rule.
Run:  python tests/jhora_third_browser_test.py [another reference file]        (BROWSER=firefox)"""
import asyncio, json, os, re, sys, tempfile
from playwright.async_api import async_playwright

ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails, passes = [], []
def check(ok, msg):
    (passes if ok else fails).append(msg); print(('ok   ' if ok else 'FAIL ') + msg, flush=True)

def test_page():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}'); js = js[:-1] + '\nwindow.__t = s => eval(s);\n}'
    f = os.path.join(tempfile.mkdtemp(prefix='kundli-jh3-'), 'index.html'); open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):]); return 'file://' + f

JS = r"""D => { const E = __t, A = E('A'), yog = E('yogEv31'), dos = E('doshas'), look = E('aspHouses23'), rashi = E('rashiDrishti'), mudda = E('muddaDasha'), gand = E('gandMool31'), arg = E('argalaOn'), taj = E('tajikYogas'), ORB = E('TJ_ORB');
  const PL = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu'], st = {}, STEP = { 'great-friend': 4, friend: 3, neutral: 2, enemy: 1, 'great-enemy': 0 }; let edges = 0;
  const put = (k, ok, at) => { const s = st[k] = st[k] || { n: 0, bad: [] }; s.n++; if (!ok) s.bad.push(at); }, no = p => PL.indexOf(p), sorted = a => a.slice().sort((x, y) => x - y).join(), pairs = l => [...new Set(l.map(([a, b]) => sorted([no(a), no(b)]).replace(',', '+')))].sort().join(' ');
  for (const r of D.charts) {
    const [y, m, d, hh, mm, lat, lon, tz] = r.in, at = r.in.join(' '), c = A.makeChart({ y, m, d, hh, mm, ss: 0, tz, lat, lon, name: 'x', nodeMode: 'true', ayan: 'lahiri' }), S = p => c.planets[p].sign, sg = i => Math.floor(r.pos[i + 1] / 30);
    if (c.lagna !== Math.floor(r.pos[0] / 30) || PL.some((p, i) => S(p) !== sg(i)) || Math.abs(((r.pos[2] * 3 / 40 + .5) % 1) - .5) < 1e-3) { edges++; continue; }   // a body on two sides of the edge of a sign, or the Moon within a minute of arc of the edge of a nakshatra
    const want = r.rj.map(p => p.join('+')).sort().join(' '), Y = yog(c);
    put('Raja yoga: which lords are tied, in the engine', pairs(c.yogas.filter(z => /^rj/.test(z.t)).map(z => z.a)) === want, at);
    put('Raja yoga: which lords are tied, on the cards', (Y.rj.on ? pairs(Y.rj.f.map(z => [z[2].p, z[2].q])) : '') === want && c.yogas.some(z => z.key === 'Raja Yoga') === !!Y.rj.on, at);
    put('Dharma-Karmadhipati, in the engine and on the cards', !!Y.dk.on === r.dk && c.yogas.some(z => z.t === 'dk') === r.dk, at);
    const pro = A.proDetails(c), M = pro.maitri, sp = z => pro.planets[z].speed; for (let a = 0; a < 7; a++) for (let b = 0; b < 7; b++) if (a !== b) put('friendship in five steps', STEP[M[PL[a]][PL[b]]] === +r.cr[a][b], `${at} ${PL[a]} ${PL[b]}`);
    for (let a = 0; a < 7; a++) { const hs = look(c, PL[a]); put('whom a planet looks at', sorted(PL.map((q, i) => i !== a && hs.includes(c.planets[q].house) ? i : -1).filter(i => i >= 0)) === sorted(r.gd[a]), `${at} ${PL[a]}`); }
    for (let a = 0; a < 9; a++) put('sign drishti of Jaimini', sorted(rashi(S(PL[a]))) === sorted(r.rd[a]), `${at} ${PL[a]}`);
    const v = A.varshphal(c, r.age - 1), md = mudda(c, v); put('Mudda dasha: lords of the year in order', md.slice(0, 9).map(x => no(x.lord)).join() === r.mu.map(x => x[0]).join(), `${at} year ${r.age}`);
    for (let i = 1; i < 8; i++) put('Mudda dasha: days of a period', Math.abs(md[i].end - md[i].start - (r.mu[i + 1][1] - r.mu[i][1])) < 0.03, `${at} ${i}`);
    const K = dos(c).kaalsarp === 'yes', share = A.PLANETS.some(p => S(p) === S('Rahu') || S(p) === S('Ketu')); put('all planets on one side of the nodes', share ? !K || r.ks : K === r.ks, at);   // there by signs, here by degrees too
    put('Gand Mool', !!gand(c) === r.gm, at);
    for (const x of arg(c, c.lagna)) { const i = D.meta.argala[0].indexOf(x.g); put('argala on the lagna and what obstructs it', D.meta.argala[1][i] === x.v && sorted(x.a.map(no)) === sorted(r.ar[0][i]) && sorted(x.o.map(no)) === sorted(r.ar[1][i]), `${at} ${x.g}`); }
    // there each planet must lie in the other's own orb, the order of speed is fixed and planets in neighbouring signs count too; here the orb is the mean of the two, the speed is that of the moment
    // and places 2, 6, 8 and 12 have no Tajik drishti (Tajika Neelakanthi): compared where both ask the same
    const T = taj({ positions: c.planets, motion: Object.fromEntries(PL.map(p => [p, sp(p)])) }), slowFirst = [6, 4, 2, 0, 5, 3, 1];
    for (let a = 0; a < 7; a++) for (let b = a + 1; b < 7; b++) { const p = PL[a], q = PL[b]; if ([1, 11].includes((S(q) - S(p) + 12) % 12)) continue; const x = T.find(z => [z.fast, z.slow].includes(p) && [z.fast, z.slow].includes(q)), gap = Math.abs(c.planets[p].deg - c.planets[q].deg), lo = Math.min(ORB[p], ORB[q]) - 0.1, hi = Math.max(ORB[p], ORB[q]) + 1.1, usual = sp(p) > 0 && sp(q) > 0 && (sp(p) > sp(q)) === (slowFirst.indexOf(a) > slowFirst.indexOf(b)), t = r.tj.find(z => z[0] === a && z[1] === b);
      if (gap < lo && usual && gap > 0.05) put('Tajik: closing in, moving apart or no aspect', !!x === !!t && (!x || (x.type === 'itthasala') === !!t[2]), `${at} ${p} ${q}`); else if (gap > hi) put('Tajik: closing in, moving apart or no aspect', !x && !t, `${at} ${p} ${q}`); }
  }
  return { rows: Object.entries(st).map(([k, s]) => [k, s.n, s.bad.length, s.bad.slice(0, 3)]), edges }; }"""

async def main():
    D = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'tests', 'jhora-third-reference.json'))); errs = []
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get('BROWSER', 'chromium')).launch(); c = await b.new_context(viewport={'width': 1200, 'height': 900}); await c.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', body='{"results":[]}'))
        g = await c.new_page(); g.set_default_timeout(3000000); g.on('pageerror', lambda e: errs.append(str(e)[:200])); await g.goto(test_page()); await g.wait_for_timeout(400); r = await g.evaluate(JS, D); n = 0
        for k, m, bad, where in r['rows']: n += m; check(m > 20 and not bad, f"{k}: {m} compared, {bad} unlike {where if bad else ''}")
        check(len(r['rows']) == 12 and n > 80 * len(D['charts']), f"{n} values of {len(D['charts'])} births, {r['edges']} of them left out (a body on the edge of a sign or nakshatra) {len(r['rows'])}")
        check(not errs, f'no page errors {errs[:3]}'); await b.close()
    print(f'\n{len(passes)} ok, {len(fails)} failed'); sys.exit(1 if fails else 0)

asyncio.run(main())
