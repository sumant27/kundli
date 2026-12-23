"""One chart, one verdict: the planet cards (Planets and houses) and the readings (Past, present and future; dasha phal)
must not contradict each other, and no card may say the same sentence twice. Checked in a real browser on 12 charts
(one for each lagna) and in every language.

  - a planet's card verdict (favourable / mixed / handle with care) matches the class of its own mahadasha
  - a favourable planet that is weak reads "good, but slowly" on its card and wherever its mahadasha or antardasha is
    judged; a favourable planet that is not weak never gets that note
  - no sentence repeats inside a planet card or a house card (a planet ruling two houses gets one sentence for both)
  - a life area (career, marriage ...) is never the opposite of its main house's card (well supported against needs care)
  - no empty or broken values in any language
Run:  pip install playwright && python -m playwright install chromium && python tests/consistency_browser_test.py
"""
import asyncio, json, os, re, sys, tempfile
from playwright.async_api import async_playwright

ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []
def check(ok, msg):
    if not ok: fails.append(msg); print('FAIL', msg)
    else: print('ok  ', msg)

HOOK = ('\nwindow.__t = { A, NAMES, grahaVichar, bvPlanetMd, bvHouseMd, phalaReportMd, ruleReport, phSt, phPromise, phCls, phW, '
        'pxArea, bhavaVichar, setChart(c) { chart = c; } };\n}')

def test_page():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}'), 'app block end not found'
    js = js.replace("s.viewMode === 'expert' || (!s.viewMode && s.homeMode === 'pro')", "s.viewMode !== 'saral'")   # this file reads the full technical screens (Expert view)
    js = js[:-1] + HOOK
    d = tempfile.mkdtemp(prefix='kundli-test-'); f = os.path.join(d, 'index.html')
    open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):])
    return 'file://' + f

CHECK = r"""
(lang) => {
  const T = __t, A = T.A, out = { n: 0, lagnas: new Set(), dup: [], kindBad: [], slowMissing: [], slowWrong: [], broken: [], weakGood: 0 };
  const nm = { ...T.NAMES.en, ...(T.NAMES[lang] || {}) }, f = jd => String(Math.round(jd)), W = T.phW(lang);
  const sents = s => s.split(/(?<=[.।])\s+/).map(x => x.trim()).filter(x => x.length > 25);
  // one chart for each lagna: the first quarter hour of 15 January 1980 (Delhi) that has it
  const charts = {};
  for (let q = 0; q < 96 && Object.keys(charts).length < 12; q++) {
    const c = A.makeChart({ y: 1980, m: 1, d: 15, hh: Math.floor(q / 4), mm: (q % 4) * 15 + 5, ss: 0, tz: 5.5, lat: 28.6139, lon: 77.209, nodeMode: 'mean', ayan: 'lahiri', rise: 'visible', name: 'L' + q });
    if (!(c.lagna in charts)) charts[c.lagna] = c;
  }
  for (const c of Object.values(charts)) {
    T.setChart(c); out.lagnas.add(c.lagna);
    const reading = T.phalaReportMd(lang, nm, f) + '\n' + T.ruleReport(lang);
    if (/undefined|NaN/.test(reading)) out.broken.push('reading ' + c.lagna);
    for (const p of A.ALL) {
      out.n++;
      const g = T.grahaVichar(c, p, lang), card = T.bvPlanetMd(c, p, lang, nm, f).join('\n');
      if (/undefined|NaN/.test(card)) out.broken.push(`${p} card, lagna ${c.lagna}`);
      const ss = sents(card), seen = new Set();
      for (const s of ss) { if (seen.has(s)) out.dup.push(`${p}, lagna ${c.lagna}: ${s.slice(0, 70)}`); seen.add(s); }
      const cls = T.phCls(T.phPromise(c, p).v), want = { good: 'good', mixed: 'mixed', care: 'hard' }[g.kind];
      if (cls !== want) out.kindBad.push(`${p}, lagna ${c.lagna}: card ${g.kind}, dasha ${cls}`);
      const slow = W.slow(nm.planets[p]);
      if (g.kind === 'good' && g.st === 'weak') {
        out.weakGood++;
        const md = c.vimshottari.periods.find(m => m.lord === p && m.end > c.jd && (m.start - c.jd) / 365.25 < 110);
        if (md && !reading.includes(slow)) out.slowMissing.push(`${p}, lagna ${c.lagna}`);
      } else if (T.phSt(c, p) !== 'weak' && reading.includes(slow)) out.slowWrong.push(`${p}, lagna ${c.lagna}`);
    }
    for (const [a, h] of Object.entries({ career: 10, wealth: 2, marriage: 7, children: 5, property: 4, health: 1, foreign: 12, spirit: 9 })) {
      const av = T.pxArea(c, a, lang).verdict, hv = T.bhavaVichar(c, h, lang).verdict;
      if ((av === 'strong' && hv === 'weak') || (av === 'weak' && hv === 'strong')) out.kindBad.push(`${a}, lagna ${c.lagna}: area ${av}, house ${h} ${hv}`);
    }
    for (let h = 1; h <= 12; h++) {
      const lines = T.bvHouseMd(c, h, lang, nm, f).lines.join('\n'), seen = new Set();
      if (/undefined|NaN/.test(lines)) out.broken.push(`house ${h}, lagna ${c.lagna}`);
      for (const s of sents(lines)) { if (seen.has(s)) out.dup.push(`house ${h}, lagna ${c.lagna}: ${s.slice(0, 70)}`); seen.add(s); }
    }
  }
  out.lagnas = out.lagnas.size; return out;
}
"""

async def main():
    page = test_page()
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body='{"results":[]}'))
        await pg.goto(page); await pg.wait_for_timeout(800)
        for lang in ['en', 'hn', 'hi', 'sa', 'ta', 'te', 'kn', 'ml', 'ur']:
            r = await pg.evaluate(CHECK, lang)
            check(r['lagnas'] == 12, f'{lang}: 12 lagnas, {r["n"]} planet cards')
            check(not r['dup'], f'{lang}: no sentence repeated in a card: ' + ' | '.join(r['dup'][:3]))
            check(not r['kindBad'], f'{lang}: card verdict = mahadasha class, life areas never opposite their house: ' + ' | '.join(r['kindBad'][:3]))
            check(not r['slowMissing'], f'{lang}: favourable but weak planets ({r["weakGood"]}) read "good, but slowly" in the dasha reading: ' + ', '.join(r['slowMissing'][:4]))
            check(not r['slowWrong'], f'{lang}: no "slowly" note for planets that are not weak: ' + ', '.join(r['slowWrong'][:4]))
            check(not r['broken'], f'{lang}: no empty or broken values: ' + ', '.join(r['broken'][:4]))
        check(not errs, 'no page errors: ' + '; '.join(errs[:3]))
        await b.close()
    print(f"\n{len(fails)} failed" if fails else '\nall passed')
    sys.exit(1 if fails else 0)

asyncio.run(main())
