"""3.1.1: which planet is retrograde or combust, from when to when, at birth and now (the block on the page of the planets). People are made up.

  1  The beginning and end of every stretch against Swiss Ephemeris (tests/gati-reference.json: 260 moments 1901-2096, six planets)
  2  On random births the block says the same as the planet table; "now" says the same as the list of dates on the sky page and as the muhurta page
  3  The page in nine languages, both views, on a phone and a computer: full text, nothing sticks out; the table of the simple view shows both states
  4  From the first page a button leads to it; a question typed about it ("shani kab tak vakri hai") is answered; without a kundli only the sky of now is shown
  5  Every date of the sky page for 2026, 2027 and 2028 against Swiss Ephemeris (tests/sky-dates-reference.json, made by tools/audit/se_dates_ref.py)
Run:  python tests/gati_311_browser_test.py        (PARTS=1,3 to look at a part; BROWSER=firefox)"""
import asyncio, datetime, json, os, re, sys, tempfile
from playwright.async_api import async_playwright

ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = (os.environ.get('PARTS') or '1,2,3,4,5').split(',')
ALL = ['en', 'hn', 'hi', 'sa', 'ta', 'te', 'kn', 'ml', 'ur']
fails, passes = [], []
def check(ok, msg):
    (passes if ok else fails).append(msg); print(('ok   ' if ok else 'FAIL ') + msg, flush=True)

def test_page():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}'); js = js[:-1] + '\nwindow.__t = s => eval(s);\n}'
    f = os.path.join(tempfile.mkdtemp(prefix='kundli-gati-'), 'index.html'); open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):]); return 'file://' + f

# Saturn retrograde and Mercury combust at birth; a birth with neither
ASHA = dict(id='pA', name='Asha Sample', gender='female', date='1988-08-08', time='08:08', place='New Delhi, Delhi', lat=28.6358, lon=77.2245, tz=5.5, zone='Asia/Kolkata', node='mean', ayan='lahiri', rise='visible')
BAD = re.compile(r'undefined|NaN|\{\w+\}|\[object|null')

async def main():
    page = test_page(); errs = []
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get('BROWSER', 'chromium')).launch()
        async def opened(lang='hn', w=390, h=860, view='saral', people=(ASHA,), day=(2026, 12, 25)):
            c = await b.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Kolkata'); await c.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', body='{"results":[]}'))
            g = await c.new_page(); g.on('pageerror', lambda e: errs.append(f'{lang}: {str(e)[:200]}')); await g.clock.install(time=datetime.datetime(*day, 6, 0, tzinfo=datetime.timezone.utc))
            await g.goto(page); await g.evaluate("([p, l, v]) => localStorage.setItem('kundli-maker-v1', JSON.stringify({ profiles: p, curId: p.length ? p[0].id : null, ui: l, viewMode: v }))", [list(people), lang, view]); await g.reload(); await g.wait_for_timeout(500); return c, g
        if '1' in PARTS:
            R = json.load(open(os.path.join(ROOT, 'tests', 'gati-reference.json')))['cases']; c, g = await opened()
            r = await g.evaluate("""R => { const E = __t, gSpan31 = E('gSpan31'), gRet31 = E('gRet31'), gCom31 = E('gCom31'), ST = E('GSTEP31'), bad = []; let n = 0, on = 0, wr = 0, wc = 0;
              for (const [j, o] of R) for (const [p, [r, m]] of Object.entries(o)) for (const [f, z, st, k] of [[gRet31, r, ST[p][0], 0], [gCom31, m, ST[p][1], 1]]) { if (!z) continue; n++; const s = gSpan31(f(p), j, st, true), y = f(p)(j); if (y !== !!z[0]) { bad.push([p, j, 'at the moment']); continue; } if (z.length < 3) continue; if (!s) { bad.push([p, j, 'none']); continue; } if (s.on) on++; const d = Math.max(Math.abs(s.start - z[1]), Math.abs(s.end - z[2])) * 1440; if (k) wc = Math.max(wc, d); else wr = Math.max(wr, d); if (d > 10) bad.push([p, j, k ? 'combust' : 'retrograde', d]); }
              return [n, on, bad.slice(0, 5), +wr.toFixed(1), +wc.toFixed(1)]; }""", R)
            check(r[0] > 2700 and r[1] > 500 and not r[2], f'1 {r[0]} stretches against Swiss Ephemeris ({r[1]} running at the moment): retrograde within {r[3]} minutes, combust within {r[4]} minutes {r[2]}'); await c.close()
        if '2' in PARTS:
            c, g = await opened()
            r = await g.evaluate("""() => { const E = __t, A = E('A'), gN = E('gNatal31'), S = E('gSpan31'); let s = 4711; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, bad = []; let n = 0, k = 0;
              for (let i = 0; i < 400; i++) { const c = A.makeChart({ y: 1935 + Math.floor(rnd() * 90), m: 1 + Math.floor(rnd() * 12), d: 1 + Math.floor(rnd() * 28), hh: Math.floor(rnd() * 24), mm: Math.floor(rnd() * 60), ss: 0, tz: 5.5, lat: 8 + rnd() * 28, lon: 68 + rnd() * 28, ayan: 'lahiri', nodeMode: 'mean' }), L = Object.fromEntries(gN(c).map(z => [z.p, z]));
                for (const p of ['Moon', 'Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn']) { n++; const q = c.planets[p], z = L[p], has = (x, y) => !x || (y && y.start <= c.jd + 0.3 && y.end >= c.jd - 0.3); if (!!z !== (q.retro || q.combust) || (z && (!has(q.retro, z.r) || !has(q.combust, z.m) || (!q.retro && z.r) || (!q.combust && z.m)))) bad.push([i, p, q.retro, q.combust]); if (z) k++; } }
              return [n, k, bad.slice(0, 5)]; }""")
            check(r[0] == 2400 and r[1] > 400 and not r[2], f'2 {r[0]} planets of 400 random births: the block says the same as the planet table ({r[1]} retrograde or combust) {r[2]}')
            # the sky page lists the same turns: every beginning and end of the year is in its list, to the day
            r = await g.evaluate("""() => { const E = __t, A = E('A'); E('go')('s-khagol'); const j0 = A.localToJd(2027, 1, 1, 0, 0, 0, 5.5), j1 = A.localToJd(2028, 1, 1, 0, 0, 0, 5.5), bad = [], M = []; let n = 0;
              for (const p of ['Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn']) for (const [f, st] of [[E('gRet31')(p), 0], [E('gCom31')(p), 1]]) { let j = j0; for (let k = 0; k < 12 && j < j1; k++) { const z = E('gSpan31')(f, j, E('GSTEP31')[p][st], true); if (!z) break; for (const q of [z.start, z.end]) if (q > j0 && q < j1) M.push([p, st, q]); j = z.end + 1; } }
              return M; }""")
            ev = await g.evaluate("() => __t('khEvents')(2027, { lat: 28.6358, lon: 77.2245, tz: 5.5 }).filter(e => e.cats.includes('vakri') || e.cats.includes('ast')).map(e => [e.cats.includes('ast') ? 'ast' : 'vakri', e.jd])")
            miss = [m for m in r if not any((e[0] == 'ast') == (m[1] == 1) and abs(e[1] - m[2]) < 0.02 for e in ev)]
            check(len(r) > 20 and len(ev) == len(r) and not miss, f'2 the sky page lists the same {len(r)} turns of 2027 ({len(ev)} there), to the half hour {miss[:3]}')
            # Jupiter and Venus out of sight: the note on this page and the closed days of the muhurta page, at the same place
            r = await g.evaluate("""() => { const E = __t, A = E('A'), bad = [], inp = E('chart').input; let n = 0; for (let y = 2026; y < 2036; y++) for (const [p, k] of [['Jupiter', 'guru'], ['Venus', 'shukra']]) { const j0 = A.localToJd(y, 1, 1, 0, 0, 0, 5.5); for (const z of E('taraAst31')(p, j0, j0 + 365, inp)) { if (z.a < j0 || z.b > j0 + 365) continue; n++; const L = E('mhRunsFull')(z.a + 1, z.b - 1, [k], inp); if (L.length !== 1 || L[0].k !== k || Math.abs(L[0].a + 3 - z.a) > 0.002 || Math.abs(L[0].b - 3 - z.b) > 0.002) bad.push([y, p, z, L]); } } return [n, bad.slice(0, 2)]; }""")
            t = await g.evaluate("() => { __t('go')('s-planets'); return document.querySelector('#gatiBox').innerText; }")
            check(r[0] > 15 and not r[1] and 'Guru 17 Aug 2027 se 13 Sep 2027 tak; Shukra 21 Jul 2027 se 9 Sep 2027 tak' in t, f'2 Jupiter and Venus out of sight, {r[0]} stretches in ten years: the days that the muhurta page leaves out (with three days before and after), and the published ones of 2027 {r[1]}'); await c.close()
        if '3' in PARTS:
            bad = []; seen = set()
            for l in ALL:
                for view, w in (('saral', 360), ('expert', 1280)) if l in ('hn', 'ur', 'ta') else (('saral', 390),):
                    c, g = await opened(l, w, view=view); await g.evaluate("__t('go')('s-planets')"); await g.wait_for_timeout(350)
                    z = await g.evaluate("""() => { const b = document.querySelector('#gatiBox'), vis = e => e && e.getClientRects().length > 0; return { t: b.innerText, on: vis(b), rows: b.querySelectorAll('table tbody tr').length, tags: b.querySelectorAll('table .tag').length, years: (b.innerText.match(/1988/g) || []).length, over: document.documentElement.scrollWidth - innerWidth, pt: [...document.querySelectorAll('#tPlanets .tag')].filter(vis).length, out: [...b.querySelectorAll('td, p, h3, h4')].filter(e => vis(e) && e.scrollWidth > e.clientWidth + 2).length }; }""")
                    seen.add(z['t'][:60])
                    # Mercury combust, Saturn retrograde, both nodes: four marks in the table; now (25 Dec 2026) Mercury combust and Jupiter retrograde
                    if not z['on'] or z['rows'] != 9 or z['tags'] != 2 or z['years'] != 4 or z['over'] > 0 or z['pt'] != 4 or z['out'] or BAD.search(z['t']) or len(z['t']) < 900: bad.append((l, view, w, {k: v for k, v in z.items() if k != 't'}, z['t'][:80]))
                    await c.close()
            check(not bad and len(seen) == len(ALL), f'3 the block in nine languages, on a phone and a computer, in both views {bad[:3]}')
            c, g = await opened('hn'); await g.evaluate("__t('go')('s-planets')"); await g.wait_for_timeout(300); t = await g.inner_text('#gatiBox')
            want = ['Budh (Kark 27°24\'): Ast, 21 Jul 1988 se 17 Aug 1988 tak (Surya se 5.3°)', 'Shani (Dhanu 2°37\'): Vakri, 11 Apr 1988 se 30 Aug 1988 tak', 'abhi, 13 Apr 2027 tak', 'agla: 9 Aug 2027 se 24 Dec 2027 tak', 'agla: 10 Jan 2027 se 1 Apr 2027 tak', 'Pitra dosh nahi hai']
            check(all(x in t for x in want), f'3 the published turns: Saturn 1988 and 2027, Jupiter direct 13 Apr 2027, Mars 10 Jan to 1 Apr 2027 {[x for x in want if x not in t]}'); await c.close()
        if '4' in PARTS:
            c, g = await opened('hn'); await g.locator('#bGati').click(); await g.wait_for_timeout(400); z = await g.evaluate("() => [__t('screen'), Math.round(document.querySelector('#gatiBox').getBoundingClientRect().top)]")
            await g.evaluate("__t('go')('s-qa')"); out = []
            for q, w in (('shani kab tak vakri hai', '11 Apr 1988'), ('kaunsa grah ast hai', '23 Jan 2027'), ('guru kitni degree par hai', "Simha 2°"), ('shukra ast kab hai', '21 Jul 2027'), ('guru ast kab hoga', '17 Aug 2027')):
                await g.fill('#iAsk', q); await g.click('#bQa23'); await g.wait_for_timeout(150); a = await g.inner_text('#qAns')
                if w not in a: out.append((q, w, a[:160]))
            check(z[0] == 's-planets' and -5 < z[1] < 160 and not out, f'4 the button on the first page leads to the block, and typed questions are answered {z} {out[:2]}'); await c.close()
            c, g = await opened('hn', people=()); await g.evaluate("__t('go')('s-planets')"); await g.wait_for_timeout(300); a = await g.inner_text('#gatiBox'); await g.evaluate("__t('go')('s-qa')"); await g.fill('#iAsk', 'budh vakri kab hai'); await g.click('#bQa23'); await g.wait_for_timeout(150); q = await g.inner_text('#qAns')
            check('Janm ke samay' not in a and 'abhi, 13 Apr 2027 tak' in a and 'Janm ke samay' not in q and '9 Feb 2027' in q, f'4 without a kundli: the sky of now only {a[:60]!r} {q[:80]!r}'); await c.close()
        if '5' in PARTS:
            D = json.load(open(os.path.join(ROOT, 'tests', 'sky-dates-reference.json'))); c, g = await opened(w=1200, lang='en')
            r = await g.evaluate("""D => { const E = __t, A = E('A'), en = E('N')(), ev31 = E('khEvents'), pl = { lat: 28.6358, lon: 77.2245, tz: 5.5, h: 0, tzAt: () => 5.5 }, LIM = { rashi: 40, sank: 1, nak: 45, vakri: 8, elong: 8, opp: 3, yuti: 8, moon: 0.5, season: 1, apsis: 40 }, bad = [], mx = {}; let n = 0;
              const cat = { rashi: e => e.c === 'rashi', sank: e => e.c === 'sun+rashi', nak: e => e.c === 'nak', vakri: e => e.c === 'vakri', elong: e => e.c === 'khagol' && /farthest from the Sun/.test(e.s), opp: e => e.c === 'khagol' && /pposi/.test(e.s), yuti: e => e.c === 'yuti', moon: e => e.c === 'moon', season: e => e.c === 'sun', apsis: e => e.c === 'khagol' && / km/.test(e.s) };
              for (const y in D) { const ev = ev31(+y, pl).map(e => ({ jd: e.jd, c: e.cats.join('+'), s: e.mk(en) })); for (const k in cat) { const L = ev.filter(cat[k]).map(e => e.jd), R = D[y][k]; if (L.length !== R.length) { bad.push([y, k, L.length + ' here', R.length + ' there']); continue; } for (const t of R) { const e = Math.min(...L.map(x => Math.abs(x - t))) * 1440; n++; mx[k] = Math.max(mx[k] || 0, +e.toFixed(1)); if (e > LIM[k]) bad.push([y, k, A.iso(t, 5.5), e]); } } }
              return [n, bad.slice(0, 6), mx]; }""", D)
            check(r[0] > 700 and not r[1], f'5 the sky page 2026 to 2028: {r[0]} dates as in Swiss Ephemeris; the largest differences in minutes {r[2]} {r[1]}'); await c.close()
        await b.close()
    check(not errs, f'no page errors {errs[:3]}')
    print(f'\n{len(passes)} ok, {len(fails)} failed'); [print('FAIL', f) for f in fails]; sys.exit(1 if fails else 0)
asyncio.run(main())
