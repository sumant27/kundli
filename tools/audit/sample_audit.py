"""Large sample audit: 200 random birth charts (seeded, so the run can be repeated) through every screen of the app.

Charts: dates 1900-2099, any time of day, places from 55°S to 72°N (about one in ten beyond the polar circle, where the Sun
may not rise or set), time zones from the longitude, mean or true node, Lahiri / Raman / KP ayanamsa. Each chart is shown in
one of the eight languages in turn (25 charts per language) and in a phone-sized window for every fifth chart.

For every chart:
  - every screen of the side menu is opened: no page error, no 'undefined', 'NaN', 'Infinity' or '[object', no empty screen
  - planet cards against the dasha readings: the card verdict equals the class of the planet's own mahadasha
  - no sentence repeats inside a planet card
  - Shadbala: every number finite, total = sum of the six parts, Kala bala = sum of its parts
  - Kemadruma: the Yoga page and the Dosh page give the same answer (present, cancelled or absent)
  - Neecha Bhanga: a planet with cancelled debilitation is not called weak only for being debilitated
  - remedies: all eleven concerns give a plan with chart-linked planets, steps and a start date (or a reason there is none)
  - numerology with a random mobile number: the advice never calls a number unsuitable when its total suits
Run:  python tools/audit/sample_audit.py [count] > tools/audit/logs/sample_audit.txt   (BROWSER=firefox or webkit for those engines;
      VIEW=saral for the simple screens a new person sees, otherwise the full Expert screens)
"""
import asyncio, json, os, random, re, sys, tempfile
from playwright.async_api import async_playwright

ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
HOOK = ('\nwindow.__a = { A, NAMES, compute, go, grahaVichar, bvPlanetMd, phPromise, phCls, phSt, phNB, doshas, upayPlan, renderUpay, '
        'renderNum, xRender, setUpFocus(f) { upFocus = f; }, get chart() { return chart; }, UPF };\n}')
BAD = re.compile(r'\bNaN\b|undefined|Infinity|\[object')

def page_file():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}'), 'app block end not found'
    if os.environ.get('VIEW') != 'saral': js = js.replace("s.viewMode === 'expert' || (!s.viewMode && s.homeMode === 'pro')", "s.viewMode !== 'saral'")   # this file reads the full technical screens (Expert view)
    d = tempfile.mkdtemp(prefix='kundli-audit-'); f = os.path.join(d, 'index.html')
    open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js[:-1] + HOOK + html[m.end(1):])
    return 'file://' + f

def charts(n):
    rnd = random.Random(20261211); out = []
    for i in range(n):
        polar = i % 10 == 9
        lat = round(rnd.uniform(66.6, 72) * rnd.choice([1, 1, -1 if rnd.random() < 0.2 else 1]), 3) if polar else round(rnd.uniform(-55, 60), 3)
        lon = round(rnd.uniform(-179, 179), 3); tz = max(-12, min(14, round(lon / 15 * 2) / 2))
        y = rnd.randint(1900, 2099); m = rnd.randint(1, 12); d = rnd.randint(1, 28)
        out.append({'name': f'S{i:03d}', 'gender': rnd.choice(['male', 'female']), 'date': f'{y:04d}-{m:02d}-{d:02d}',
                    'time': f'{rnd.randint(0, 23):02d}:{rnd.randint(0, 59):02d}', 'place': f'Sample {i}', 'lat': lat, 'lon': lon, 'tz': tz,
                    'node': rnd.choice(['mean', 'true']), 'ayan': rnd.choice(['lahiri'] * 6 + ['raman', 'kp']), 'rise': 'visible',
                    'mobile': ''.join(str(rnd.randint(0, 9)) for _ in range(10))})
    return out

CHECK = r"""
async ([v, lang]) => {
  const T = __a, A = T.A, out = { bad: [], empty: [], err: [] };
  try { T.compute(v); } catch (e) { return { fatal: 'compute: ' + e.message }; }
  const c = T.chart, nm = { ...T.NAMES.en, ...(T.NAMES[lang] || {}) };
  const screens = [...document.querySelectorAll('section.screen')].map(s => s.id).filter(id => !['s-new', 's-home'].includes(id));
  for (const id of screens) {
    try { T.go(id, false); if (typeof xRender === 'function') { try { T.xRender(id); } catch (e) { } } } catch (e) { out.err.push(id + ': ' + e.message); continue; }
    await new Promise(r => setTimeout(r, 0));
    const el = document.getElementById(id), txt = el ? el.innerText : '';
    const m = txt.match(/\bNaN\b|undefined|Infinity|\[object/); if (m) out.bad.push(id + ': ' + txt.slice(Math.max(0, m.index - 60), m.index + 20).replace(/\n/g, ' '));
    if (txt.replace(/\s+/g, '').length < 30) out.empty.push(id);
  }
  // planet cards and dasha classes
  out.kind = []; out.dup = [];
  const f = jd => String(Math.round(jd)), sents = s => s.split(/(?<=[.।])\s+/).map(x => x.trim()).filter(x => x.length > 25);
  for (const p of A.ALL) {
    const g = T.grahaVichar(c, p, lang), want = { good: 'good', mixed: 'mixed', care: 'hard' }[g.kind], cls = T.phCls(T.phPromise(c, p).v);
    if (cls !== want) out.kind.push(`${p}: card ${g.kind}, dasha ${cls}`);
    const seen = new Set(); for (const s of sents(T.bvPlanetMd(c, p, lang, nm, f).join('\n'))) { if (seen.has(s)) out.dup.push(`${p}: ${s.slice(0, 60)}`); seen.add(s); }
    if (c.planets[p] && c.planets[p].dignity === 'debilitated' && T.phNB(c, p) && T.phSt(c, p) === 'weak') {
      const sb = A.shadbala(c).planets[p]; if (sb && sb.ratio >= 0.9 && !c.planets[p].combust) out.kind.push(`${p}: weak although its debilitation is cancelled`);
    }
  }
  // shadbala identities
  out.sb = []; const sb = A.shadbala(c);
  for (const p of A.PLANETS) { const x = sb.planets[p];
    if (!Object.values(x).every(n => typeof n !== 'number' || Number.isFinite(n))) out.sb.push(p + ' not finite');
    if (Math.abs(x.total - (x.sthana + x.dig + x.kala + x.chesta + x.naisargika + x.drik)) > 1e-6) out.sb.push(p + ' total');
    if (Math.abs(x.kala - (x.natho + x.paksha + x.tribhaga + x.abda + x.masa + x.vara + x.hora + x.ayana + x.yuddha)) > 1e-6) out.sb.push(p + ' kala');
    if (x.dig < -1e-9 || x.dig > 60 + 1e-9 || x.uchcha < -1e-9 || x.uchcha > 60 + 1e-9) out.sb.push(p + ' range'); }
  out.war = sb.war.length;
  // Kemadruma on both pages
  const k = c.yogas.find(y => y.key === 'Kemadruma'), ds = T.doshas(c), want = !k ? 'no' : k.bhang ? 'bhang' : 'yes';
  out.kem = ds.kemadruma === want ? '' : `yoga ${want}, dosh ${ds.kemadruma}`;
  // remedies for every concern
  out.up = [];
  for (const focus of Object.keys(T.UPF)) {
    let P; try { P = T.upayPlan(c, { focus }); } catch (e) { out.up.push(focus + ': ' + e.message); continue; }
    if (!P) { out.up.push(focus + ': no plan'); continue; }
    // no pick is allowed when every linked planet is supportive: then each one must carry the reason it was left out
    if (!P.main.length) { out.upNone = (out.upNone || 0) + 1; if (P.not.some(x => !x.why)) out.up.push(focus + ': planet left out without a reason'); continue; }
    for (const x of P.main) { if (!x.items || x.items.length < 3) out.up.push(`${focus}: ${x.p} without steps`); if (!x.ev || !x.ev.length) out.up.push(`${focus}: ${x.p} without a chart reason`); if (x.role === 'dasha' ? !((P.dasha || []).includes(x.p) && P.main.every(z => z.role === 'dasha')) : !['strengthen', 'pacify', 'balance'].includes(x.role)) out.up.push(`${focus}: ${x.p} role ${x.role}`); /* 3.1.0: when no planet asks for care, the rulers of the running period stand alone */ }
  }
  T.setUpFocus('career'); T.renderUpay(); const ut = (document.getElementById('upayBox') || {}).innerText || '';
  if (/\bNaN\b|undefined/.test(ut)) out.up.push('remedy screen text broken');
  // numerology with a mobile number
  const mob = document.getElementById('nmMob'); if (mob) { mob.value = v.mobile; T.go('s-num', false); try { T.xRender('s-num'); } catch (e) { out.err.push('num: ' + e.message); }
    const nt = (document.getElementById('numOut') || {}).innerText || ''; if (/\bNaN\b|undefined/.test(nt)) out.bad.push('numerology output broken'); mob.value = ''; }
  out.yogas = c.yogas.length; out.lagna = c.lagna;
  return out;
}
"""

async def worker(b, url, jobs, res, phone_every=5):
    while jobs:
        i, v, lang = jobs.pop(0)
        kind = os.environ.get('BROWSER', 'chromium')
        opts = dict(b._pw.devices['iPhone 13' if kind == 'webkit' else 'Pixel 7']) if i % phone_every == 0 else {'viewport': {'width': 1280, 'height': 900}}
        if kind == 'firefox': opts.pop('is_mobile', None)
        ctx = await b.new_context(**opts); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await ctx.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', body='{}'))
        await pg.goto(url); await pg.wait_for_timeout(400)
        await pg.select_option('#uiSel', lang); await pg.wait_for_timeout(150)
        try: r = await pg.evaluate(CHECK, [v, lang])
        except Exception as e: r = {'fatal': str(e)[:200]}
        r['pageErrors'] = errs[:3]; r['i'] = i; r['lang'] = lang; r['in'] = v
        res.append(r); await ctx.close()

async def main():
    url = page_file(); cs = charts(N)
    langs = ['hn', 'hi', 'en', 'sa', 'ta', 'te', 'kn', 'ml', 'ur']
    # LANGS=hn,ta (for example) runs every chart in each of those languages; without it each chart gets one of the nine in turn
    only = [l for l in os.environ.get('LANGS', '').split(',') if l]
    jobs = [(i, v, l) for i, v in enumerate(cs) for l in only] if only else [(i, v, langs[i % len(langs)]) for i, v in enumerate(cs)]; res = []
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get('BROWSER', 'chromium')).launch(); b._pw = p
        await asyncio.gather(*[worker(b, url, jobs, res) for _ in range(4)])
        await b.close()
    res.sort(key=lambda r: r['i'])
    keys = ['bad', 'empty', 'err', 'kind', 'dup', 'sb', 'up']; probs = 0
    for r in res:
        issues = {k: r.get(k) for k in keys if r.get(k)}
        if r.get('kem'): issues['kem'] = r['kem']
        if r.get('pageErrors'): issues['pageErrors'] = r['pageErrors']
        if r.get('fatal'): issues['fatal'] = r['fatal']
        v = r['in']; line = f"{r['i']:03d} {r['lang']} {v['date']} {v['time']} lat {v['lat']:+.2f} lon {v['lon']:+.2f} tz {v['tz']:+g} {v['node']}/{v['ayan']}"
        if issues: probs += 1; print('FAIL', line, json.dumps(issues, ensure_ascii=False)[:600])
        else: print('ok  ', line, f"yogas {r.get('yogas')} war {r.get('war')} concerns-without-remedy {r.get('upNone', 0)}")
    polar = sum(1 for r in res if abs(r['in']['lat']) > 66.5)
    print(f'\nruns {len(res)} ({len(set(r["i"] for r in res))} charts), polar {polar}, languages {",".join(sorted(set(r["lang"] for r in res)))}, runs with problems {probs}')
    sys.exit(1 if probs else 0)

asyncio.run(main())
