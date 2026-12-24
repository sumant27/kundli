"""Remedy (upay) engine and KP significator worksheet, checked in a real browser (Chromium through Playwright).

Remedies, over 24 charts (all 12 lagnas) and all 11 concerns:
  - the remedy follows the planet's own card: a planet is strengthened only when its card calls it favourable, and
    calmed only when its card says handle with care (so no remedy contradicts the Planets and houses screen); at
    most 3 main picks
  - a gem is offered ("consider") only for a planet its card calls favourable but weak, that is a functional benefic
    owning no 6/8/12 house (lagna lord excepted) and is not Saturn; a strong lagna lord gets "not needed", never an
    automatic gem
  - the plan changes with the concern (career sees house 10, marriage house 7) and with the date (dasha boundary)
  - each pick is tied to this kundli: a seva for the house the planet sits in, a start date on the planet's weekday in
    Shukla paksha (worked out for the birth place), and its remedies listed from the easiest to the most involved
  - the same input always gives the same plan; every remedy line has text in all 9 languages, with no "undefined"
  - the screen, the HTML report and the Word report show the same planets and the same first action line
  - a saved list shows a warning when the birth details change afterwards
  - no frightening or absolute words in any remedy text
KP worksheet:
  - each level is the right lord (star, sub, sub-lord's star, sub-sub), and planet + star-lord houses equal the
    KP "houses signified" table; event result follows its rule; nothing is drawn near the poles
  - the screen fills in every language with no "undefined"
Run:  pip install playwright && python -m playwright install chromium && python tests/upay_kp_browser_test.py
"""
import asyncio, json, os, re, sys, tempfile
from playwright.async_api import async_playwright

ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []
def check(ok, msg):
    if not ok: fails.append(msg); print('FAIL', msg)
    else: print('ok  ', msg)

HOOK = ('\nwindow.__t = { go, A, get chart() { return chart; }, setChart(c) { chart = c; }, upayPlan, upGem, upayHtml, upayDocx, upItemText, upWhyLines, '
        'upChosen, upSetChosen, upFp, renderUpay, upItemsSorted, phFunctional, phPromise, phCls, grahaVichar, UP2, UP, UP_X, UP_XW, UP_XAI, upayItems, KW, kw, renderKpWork, NAMES, '
        'setUp(f, d, t) { upFocus = f; upDate = d || ""; upTrad = t || "par"; } };\n}')

def test_page():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}'), 'app block end not found'
    js = js.replace("s.viewMode === 'expert' || (!s.viewMode && s.homeMode === 'pro')", "s.viewMode !== 'saral'")   # this file reads the full technical screens (Expert view)
    js = js[:-1] + HOOK
    d = tempfile.mkdtemp(prefix='kundli-test-'); f = os.path.join(d, 'index.html')
    open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):])
    return 'file://' + f

LOGIC = r"""
(() => {
  const T = __t, A = T.A, out = { bad: [], n: 0, lagnas: new Set(), gemOk: 0, strongLL: 0, focusDiff: 0, kpBad: [], kpN: 0, evBad: [] };
  const FOCI = ['general', 'career', 'wealth', 'health', 'marriage', 'children', 'property', 'education', 'foreign', 'peace', 'spiritual'];
  const LANGS = ['hn', 'hi', 'en', 'sa', 'ta', 'te', 'kn', 'ml', 'ur'];
  const charts = [];
  for (let i = 0; i < 24; i++) {
    // the first 12 are two hours apart on one day (every lagna), the rest spread over dates and hours
    const hh = i < 12 ? i * 2 : (i * 7) % 24, d = i < 12 ? 15 : 1 + (i * 7) % 27, m = i < 12 ? 1 : 1 + (i * 5) % 12, y = i < 12 ? 1980 : 1950 + i * 3;
    charts.push(A.makeChart({ y, m, d, hh, mm: 17, ss: 0, tz: 5.5, lat: 28.6139, lon: 77.209, nodeMode: 'mean', ayan: 'lahiri', rise: 'visible', name: 'T' + i, gender: i % 2 ? 'female' : 'male' }));
  }
  const asOf = A.dateToJd(new Date(Date.UTC(2026, 11, 7)));
  for (const c of charts) {
    out.lagnas.add(c.lagna);
    const LL = A.SIGN_LORD[c.lagna];
    if (T.phPromise(c, LL).v >= 1.5) { out.strongLL++; if (T.upGem(c, LL) !== 'notNeeded') out.bad.push(`strong lagna lord ${LL} gem ${T.upGem(c, LL)}`); }
    let prev = null;
    for (const f of FOCI) {
      const P = T.upayPlan(c, { focus: f, asOf }), P2 = T.upayPlan(c, { focus: f, asOf });
      out.n++;
      if (JSON.stringify(P) !== JSON.stringify(P2)) out.bad.push(`not deterministic ${c.input.name} ${f}`);
      if (P.main.length > 3) out.bad.push(`more than 3 picks ${f}`);
      // nothing asks for care: the rulers of the running period are given, never an empty page; and only then
      if (!P.main.length) out.bad.push(`no remedy at all ${f}`); if (P.main.some(k => k.role === 'dasha')) { out.dasha = (out.dasha || 0) + 1; if (P.main.some(k => k.role !== 'dasha' || !P.dasha.slice(0, 2).includes(k.p))) out.bad.push(`dasha remedy without need ${f}`); }
      if (prev && JSON.stringify(prev.houses) !== JSON.stringify(P.houses)) out.focusDiff++;
      prev = P;
      if (f === 'career' && !P.houses.some(x => x.h === 10)) out.bad.push('career without house 10');
      if (f === 'marriage' && !P.houses.some(x => x.h === 7)) out.bad.push('marriage without house 7');
      for (const k of [...P.main, ...P.extra]) {
        const node = k.p === 'Rahu' || k.p === 'Ketu', Fv = node ? null : T.phFunctional(c, k.p).v;
        const card = T.grahaVichar(c, k.p, 'en').kind;
        if (k.role === 'strengthen' && (node || card !== 'good')) out.bad.push(`strengthen of ${k.p} lagna ${c.lagna}, card ${card}`);
        if (k.role === 'pacify' && card !== 'care') out.bad.push(`calming of ${k.p} lagna ${c.lagna}, card ${card}`);
        if (k.role === 'balance' && card !== 'mixed') out.bad.push(`balance of ${k.p} lagna ${c.lagna}, card ${card}`);
        if (k.gem === 'consider') {
          out.gemOk++;
          const owns = [1,2,3,4,5,6,7,8,9,10,11,12].filter(h => A.SIGN_LORD[(c.lagna + h - 1) % 12] === k.p);
          const gv = T.grahaVichar(c, k.p, 'en');
          if (k.role !== 'strengthen' || gv.kind !== 'good' || gv.st !== 'weak' || k.p === 'Saturn' || Fv < 0.8 || (k.p !== LL && (owns.includes(6) || owns.includes(8) || (owns.includes(12) && !owns.some(h => [1, 4, 5, 7, 9, 10].includes(h)))))) out.bad.push(`gem offered wrongly ${k.p} lagna ${c.lagna} role ${k.role} F ${Fv} owns ${owns}`);
        }
      }
      for (const k of P.main) {
        if (!k.items.length) out.bad.push('pick without items');
        // tied to this kundli: seva for the house the planet sits in, and a start on its weekday in Shukla paksha, not before the date asked
        if (!k.items.includes(`${k.p}.seva.${k.role === 'dasha' ? 'balance' : k.role}.${c.planets[k.p].house}`)) out.bad.push(`no seva for ${k.p} in house ${c.planets[k.p].house}`);
        const st = k.start, DAY = { Sun: 0, Moon: 1, Mars: 2, Mercury: 3, Jupiter: 4, Venus: 5, Saturn: 6, Rahu: 6, Ketu: 2 };
        if (!st || st.b <= asOf || st.a - asOf > 70) out.bad.push(`start of ${k.p}: ${JSON.stringify(st)}`);
        else { const l = A.jdToLocal(st.a, c.input.tz), dp = A.dayPanchang(l.y, l.m, l.d, c.input.lat, c.input.lon, c.input.tz);
          if (dp.weekday !== DAY[k.p] || dp.tithi > 15) out.bad.push(`start of ${k.p} on weekday ${dp.weekday}, tithi ${dp.tithi}`); }
        const eff = k.items.map(key => T.upItemText(key, 'hn')[2]), ord = { dE: 0, dM: 1, dB: 2, dC: 3 };
        const sorted = T.upItemsSorted(k.items, 'hn').map(x => ord[x[2]]);
        if (sorted.some((v, i) => i && v < sorted[i - 1])) out.bad.push(`items of ${k.p} not easiest first`);
        if (P.trad !== 'lk' && !k.items.includes(`${k.p}.ped`)) out.bad.push(`no plant remedy for ${k.p}`);
        if (k.items.includes(`${k.p}.daan`) && !T.upItemText(`${k.p}.daan`, 'hn')[3].includes(T.UP_X.hn[k.p].to)) out.bad.push(`daan of ${k.p} without whom to give`);
        for (const L of LANGS) {
          for (const key of k.items) { const it = T.upItemText(key, L); if (!it || !it[3] || /undefined|NaN/.test(it[3] + (it[4] || ''))) out.bad.push(`item text ${key} ${L}`); }
          k.focus = P.focus; const w = T.upWhyLines(c, k, L); if (!w.length || w.some(x => !x || /undefined|NaN/.test(x))) out.bad.push(`why text ${k.p} ${L}`);
        }
      }
    }
    // KP worksheet
    const kq = A.kp(c), W = A.kpWork(kq);
    if (!W) { out.kpBad.push('no worksheet'); continue; }
    for (const p of A.ALL) {
      out.kpN++;
      const r = W.planets[p], l = kq.lords[p];
      if (r.nl.p !== l.star || r.sl.p !== l.sub || r.ssl.p !== l.subsub || r.slnl.p !== kq.lords[l.sub].star) out.kpBad.push(`levels ${p}`);
      const u = [...new Set([...r.self.h, ...r.nl.h])].sort((a, b) => a - b).join();
      if (u !== kq.sig[p].join()) out.kpBad.push(`sig ${p}: ${u} vs ${kq.sig[p]}`);
      if (!r.self.h.includes(kq.occ[p])) out.kpBad.push(`own house ${p}`);
    }
    for (let h = 1; h <= 12; h++) { const r = W.cusps[h]; if (r.csl.p !== kq.cuspLords[h].sub || r.ssl.p !== kq.cuspLords[h].subsub || r.nl.p !== kq.lords[r.csl.p].star) out.kpBad.push(`cusp ${h}`); }
    for (const [e, r] of Object.entries(W.events)) {
      const want = r.nlHit.length ? (r.slHit.length ? 'strong' : 'yes') : (r.slHit.length || r.selfHit.length ? 'partial' : 'none');
      if (r.level !== want || r.csl !== kq.cuspLords[r.cusp].sub) out.evBad.push(e);
      if (r.sig.some(p => !W.planets[p].nl.h.some(h => r.g.includes(h)))) out.evBad.push(e + ' sig');
    }
  }
  // dasha boundary: the plan follows the date
  const c = charts[3], cd = A.currentDasha(c, asOf), b = cd.ad.end;
  const before = T.upayPlan(c, { asOf: b - 1 }), after = T.upayPlan(c, { asOf: b + 1 });
  out.boundary = before.dasha[1] !== after.dasha[1] && before.dasha[1] === A.currentDasha(c, b - 1).ad.lord && after.dasha[1] === A.currentDasha(c, b + 1).ad.lord;
  // near the poles there are no Placidus cusps: no worksheet, no error
  const polar = A.makeChart({ y: 1990, m: 6, d: 1, hh: 12, mm: 0, ss: 0, tz: 1, lat: 70.5, lon: 25.7, nodeMode: 'mean', ayan: 'lahiri', rise: 'visible' });
  out.polar = A.kp(polar) === null && A.kpWork(A.kp(polar)) === null;
  out.lagnas = out.lagnas.size;
  // text tables: the same keys in every language
  const keysOf = o => Object.keys(o).sort().join();
  out.kwKeys = Object.keys(T.KW).every(l => keysOf(T.KW[l]) === keysOf(T.KW.en) && T.KW[l].kwCols.length === 6 && T.KW[l].kwCCols.length === 5 && T.KW[l].kwECols.length === 6 && keysOf(T.KW[l].kwEv) === keysOf(A.KP_EVENTS));
  // the remedy library: the same fields in every language, no line said twice, and the puja line with its offering first
  out.upxBad = [];
  for (const L of Object.keys(T.UP_X)) for (const p of A.ALL) {
    const x = T.UP_X[L][p];
    if (!x || keysOf(x) !== keysOf(T.UP_X.en[p])) out.upxBad.push(`fields ${L} ${p}`);
  }
  for (const L of LANGS) for (const p of A.ALL) {
    const it = T.upayItems(p, L), txt = it.map(x => x[3]);
    const dup = txt.filter((x, i) => txt.indexOf(x) !== i); if (dup.length) out.upxBad.push(`repeated ${L} ${p}: ${dup[0].slice(0, 40)}`);
    const pz = it.find(x => x[0] === p + '.p0'), xl = T.UP_X[L] ? L : (L === 'sa' ? 'hi' : L === 'ur' ? 'hn' : 'en');
    if (T.UP_X.en[p].arch && pz[3] !== T.UP_X[xl][p].arch) out.upxBad.push(`puja line first ${L} ${p}`);
    if (!it.some(x => x[0] === p + '.ped')) out.upxBad.push(`plant ${L} ${p}`);
  }
  // the traditional Budh remedies a reader expects, in Hinglish
  const bu = T.upayItems('Mercury', 'hn').map(x => x[3]).join(' ');
  out.budh = ['Tulsi', 'durva', 'kinnar', 'Vishnu Sahasranama', 'gaay', 'moong', 'Budhvar'].filter(w => !bu.toLowerCase().includes(w.toLowerCase()));
  out.upKeys = Object.keys(T.UP2).filter(l => keysOf(T.UP2[l]) !== keysOf(T.UP2.en));
  // words that must not appear in any remedy or worksheet text
  const strings = []; const walk = (o, path) => { if (typeof o === 'string') strings.push([path, o]); else if (typeof o === 'function') { try { strings.push([path, String(o(1, 'X', 'Y', 'Z'))]); } catch (e) {} } else if (o && typeof o === 'object') for (const k in o) walk(o[k], path + '.' + k); };
  walk(T.UP2, 'UP2'); walk(T.UP, 'UP'); walk(T.UP_X, 'UP_X'); walk(T.KW, 'KW');
  const BAN = /\bdeath\b|\bdie\b|\bmaut\b|\bmarega\b|मृत्यु(?!ंजय|ञ्जय)|मौत|guarantee|100 ?%|pakka (phal|fayda)|nishchit roop|पंडित|\bpandit\b|claude|anthropic/i;
  out.banned = strings.filter(([p, s]) => BAN.test(s)).map(([p, s]) => p + ': ' + s.slice(0, 80));
  out.nStrings = strings.length;
  return out;
})()
"""

async def make_chart(pg, name, date, time, place='Jaipur'):
    await pg.click('#bNewTop'); await pg.wait_for_timeout(80)
    await pg.fill('#iName', name); await pg.fill('#iDate', date); await pg.fill('#iTime', time)
    await pg.type('#iPlace', place, delay=5); await pg.wait_for_timeout(150); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(100)
    await pg.click('#f button[type=submit]'); await pg.wait_for_timeout(500)

async def main():
    page = test_page()
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 412, 'height': 900})
        await ctx.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body='{"results":[]}'))
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(page); await pg.wait_for_timeout(800)

        r = await pg.evaluate(LOGIC)
        check(r['lagnas'] == 12, f"charts cover all 12 lagnas ({r['lagnas']})")
        check(not r['bad'], f"remedy rules hold for {r['n']} plans: " + '; '.join(r['bad'][:5]))
        check(r['strongLL'] > 0, f"strong lagna lords seen and none got an automatic gem ({r['strongLL']})")
        check(r['gemOk'] > 0, f"gems offered only where every rule allows ({r['gemOk']} offers)")
        check(r.get('dasha', 0) > 0, f"a plan is never empty: the rulers of the running period are given when nothing asks for care ({r.get('dasha')})")
        check(r['focusDiff'] > 100, f"the concern changes the houses looked at ({r['focusDiff']})")
        check(r['boundary'], 'the plan follows the dasha on each side of a boundary date')
        check(r['polar'], 'no KP worksheet near the poles, and no error')
        check(not r['kpBad'], f"KP worksheet levels and houses for {r['kpN']} planet rows: " + '; '.join(r['kpBad'][:5]))
        check(not r['evBad'], 'KP event results follow their rule: ' + ', '.join(r['evBad'][:5]))
        check(not r['upxBad'], 'remedy library: same fields in all languages, nothing repeated, puja line first: ' + '; '.join(r['upxBad'][:5]))
        check(not r['budh'], 'Mercury remedies include the traditional ones: missing ' + ', '.join(r['budh']))
        check(r['kwKeys'], 'KP worksheet texts complete in all languages')
        check(not r['upKeys'], 'remedy texts have the same keys in all languages: ' + ', '.join(r['upKeys']))
        check(not r['banned'], f"no frightening or absolute words in {r['nStrings']} texts: " + ' | '.join(r['banned'][:4]))

        # same plan on the screen, in the HTML report and in the Word report
        await make_chart(pg, 'Surface', '1985-03-14', '06:20')
        for focus in ['general', 'career', 'health']:
            # the way a user does it: pick the concern and the date on the screen
            await pg.evaluate("__t.go('s-upay')"); await pg.wait_for_timeout(200)
            await pg.select_option('#upayBox .upfocus', focus); await pg.wait_for_timeout(200)
            await pg.fill('#upayBox .update', '2026-12-07'); await pg.dispatch_event('#upayBox .update', 'change'); await pg.wait_for_timeout(250)
            check(await pg.eval_on_selector('#upayBox .upfocus', 'e => e.value') == focus, f'{focus}: the concern picker keeps the choice')
            screen = await pg.eval_on_selector_all('#upayBox .upcard', 'els => els.map(e => e.dataset.p)')
            plan = await pg.evaluate("(() => { const P = __t.upayPlan(__t.chart, { focus: '%s', asOf: __t.A.dateToJd(new Date(Date.UTC(2026, 11, 7, 6, 30))) }); return P.main.map(k => k.p); })()" % focus)
            html = await pg.evaluate("__t.upayHtml('hn')")
            word = await pg.evaluate("(() => { const out = []; const D = { h: x => out.push(x), p: x => out.push(x), bullet: x => out.push(x) }; __t.upayDocx(D, k => k, __t.NAMES.hn, 'hn'); return out.join('\\n'); })()")
            first = await pg.evaluate("(() => { const k = document.querySelector('#upayBox .upcard .upchk'); return k ? k.closest('label').querySelector('span').textContent : ''; })()")
            names = await pg.evaluate("ps => ps.map(p => __t.NAMES.hn.planets[p] || p)", screen)
            check(screen == plan, f'{focus}: screen picks = engine picks {screen}')
            check(all(n in html and n in word for n in names), f'{focus}: the HTML and Word reports name the same planets')
            check(not first or (first[:40] in html and first[:40] in word), f'{focus}: the first action line is the same everywhere')
        # saved list warns after the birth details change
        await pg.evaluate("__t.setUp('general', '2026-12-07', 'par')"); await pg.evaluate("__t.go('s-upay')"); await pg.wait_for_timeout(300)
        box = pg.locator('#upayBox .upchk').first
        if await box.count():
            await box.check(); await pg.wait_for_timeout(200)
            check('class="small bad"' not in (await pg.inner_html('#upayBox .upmine')), 'no warning right after saving the list')
            await pg.evaluate("(() => { const c = __t.chart, i = { ...c.input, mm: (c.input.mm + 20) % 60 }; __t.setChart(__t.A.makeChart(i)); __t.renderUpay(); })()"); await pg.wait_for_timeout(200)
            check('class="small bad"' in (await pg.inner_html('#upayBox .upmine')), 'warning shows after the birth time changes')
        # KP screen in every language
        await pg.evaluate("__t.go('s-kp')"); await pg.wait_for_timeout(300)
        for lang in ['hn', 'hi', 'en', 'sa', 'ta', 'te', 'kn', 'ml', 'ur']:
            await pg.select_option('#uiSel', lang); await pg.wait_for_timeout(250)
            await pg.evaluate("__t.go('s-kp')"); await pg.wait_for_timeout(200)
            txt = await pg.inner_text('#kpWork')
            rows = await pg.locator('#tKpWE tbody tr').count()
            check(rows == 7 and 'undefined' not in txt and 'NaN' not in txt, f'KP worksheet screen in {lang}: {rows} event rows')
            await pg.evaluate("__t.go('s-upay')"); await pg.wait_for_timeout(200)
            ut = await pg.inner_text('#upayBox')
            check('undefined' not in ut and 'NaN' not in ut and len(ut) > 300, f'remedy screen in {lang}')
        check(not errs, 'no page errors: ' + '; '.join(errs[:3]))
        await b.close()
    print(f"\n{len(fails)} failed" if fails else '\nall passed')
    sys.exit(1 if fails else 0)

asyncio.run(main())
