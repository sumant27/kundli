"""3.1.1: a second look against PyJHora, the open port of Jagannatha Hora (tests/jhora-second-reference.json, 90 random births, made by
tools/audit/jhora_second_ref.py): five conditional dashas and when they apply, Shodhya Pinda, Vimshopaka, special lagnas, Bhrigu Bindu, upagrahas,
Rahu kaal and the other times of a day, choghadiya, horas, 22 yogas whose rule is the same in both programs, Manglik from three places, two doshas.
The calculation runs on PyJHora's own longitudes where an edge would decide (it gives geometric places, the app apparent ones, up to a minute of arc apart).
Run:  python tests/jhora_second_browser_test.py [another reference file]        (BROWSER=firefox)"""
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
    f = os.path.join(tempfile.mkdtemp(prefix='kundli-jh2-'), 'index.html'); open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):]); return 'file://' + f

JS = r"""D => { const E = __t, A = E('A'), cond = E('condDasha31'), shod = E('shodhana31'), sl = E('specialLagnas'), yog = E('yogEv31'), nab = E('nabhasa31'), dos = E('doshas');
  const PL = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu'], S7 = PL.slice(0, 7), st = {}, ang = (a, b) => ((a - b + 540) % 360 + 360) % 360 - 180;
  const put = (k, ok, at, e) => { const s = st[k] = st[k] || { n: 0, bad: [], max: 0 }; s.n++; if (!ok) s.bad.push(at); else if (e != null) s.max = Math.max(s.max, Math.abs(e)); };
  const YG = { chandra_mangala: 'cm', ruchaka: 'ru', bhadra: 'bh', hamsa: 'ha', maalavya: 'ma', sasa: 'sh', nipuna: 'bu', guru_mangala: 'gm', saraswathi: 'sa' }, NB = { nala: 'nala', gadaa: 'gada', sakata: 'shakata', vihaga: 'vihaga', sringaataka: 'shringataka', hala: 'hala', naukaa: 'nauka', koota: 'kuta', chatra: 'chhatra', chaapa: 'chapa', ardha_chandra: 'ardhachandra', chakra: 'chakra', samudra: 'samudra' };
  const CHO = {}; let edges = 0;
  for (const r of D.charts) {
    const [y, m, d, hh, mm, lat, lon, tz] = r.in, at = r.in.join(' '), L = Object.fromEntries(['L', ...PL].map((p, i) => [p, r.pos[i]])); A.setAyanamsa('lahiri');
    const c = A.makeChart({ y, m, d, hh, mm, ss: 0, tz, lat, lon, name: 'x', nodeMode: 'mean', ayan: 'lahiri', rise: 'center' });   // PyJHora's sunrise: the centre of the disc
    if (['L', ...PL].some(p => Math.floor(L[p] / 30) !== Math.floor((p === 'L' ? c.ascSid : c.sid[p]) / 30))) { edges++; continue; }   // a body on two sides of the edge of a sign
    for (const k in r.cd) { const mine = cond(c, k); let last = null; for (const [q, j] of r.cd[k]) { if (j > c.jd + 119.9 * A.YR || j < c.jd - 60 * A.YR) continue; const x = mine.list.find(z => Math.abs(z.start - j) < 30); put('dashas of BPHS for some kundlis: lord and beginning (days)', x && x.lord === PL[q] && Math.abs(x.start - j) < 1, `${at} ${k} ${PL[q]}`, x ? x.start - j : null); last = x; } put('dashas of BPHS: at least one beginning', !!last, `${at} ${k}`); }
    // the lord of Vrishchika or Kumbha is one planet here; PyJHora takes the stronger of two, so those two signs are left out where the condition asks for a lord
    const co = h => [7, 10].includes((c.lagna + h - 1) % 12); for (const k in r.ap) if (!(k === 'cha' && co(10)) && !(k === 'dwi' && (co(1) || co(7)))) put('dashas of BPHS: does the condition hold', cond(c, k).ok === r.ap[k] || (k === 'pan' && Math.floor(L.L % 30 / 2.5) !== Math.floor(c.lagnaDeg / 2.5)) || (k === 'sha' && Math.floor(L.L / (10 / 3)) !== Math.floor(c.ascSid / (10 / 3))), `${at} ${k}`);
    const S = shod(c);[0, 2, 3, 4, 6].forEach(i => { const z = S.by[PL[i]]; put('Shodhya Pinda: rashi, graha and sum (Moon and Venus have other tables there)', z.r === r.sod[0][i] && z.g === r.sod[1][i] && z.t === r.sod[2][i], `${at} ${PL[i]}`); });
    const V = A.vimshopak({ sid: { ...c.sid, ...L } }); for (const g in r.vim) S7.forEach((p, i) => put('Vimshopaka in 6, 7, 10 and 16 charts', Math.abs(V[p][g] - r.vim[g][i]) < 0.001, `${at} ${p} ${g}`));
    const f = A.dayFrame(c), z = sl(c), after = f && A.jdToLocal(f.rise, tz).d === d, sun = f ? ang(A.bodySid('Sun', f.rise), c.sid.Sun) : 0;   // the Sun of sunrise here, of the birth there
    if (z && after) ['bhava', 'hora', 'ghati'].forEach((k, i) => { const e = ang(z[k], r.lag[i] + sun); put('Bhava, Hora and Ghati lagna, births after sunrise (deg)', Math.abs(e) < 0.4, `${at} ${k} ${e}`, e); });
    if (z) { const e = ang(z.sree, r.lag[3]); put('Sree lagna (deg)', Math.abs(e) < 0.03, `${at} ${e}`, e); put('Indu lagna: sign', Math.floor(z.indu / 30) === Math.floor(r.lag[4] / 30), at); }
    { const e = ang(A.bhriguBindu(c.sid), r.lag[5]); put('Bhrigu Bindu (deg)', Math.abs(e) < 0.002, `${at} ${e}`, e); }
    const U = Object.fromEntries(A.upagrahas(c).map(u => [u.name, u.lon]));['Dhuma', 'Vyatipata', 'Parivesha', 'Indrachapa', 'Upaketu'].forEach((k, i) => { const e = ang(U[k], r.sup[i]); put('upagrahas of the Sun (deg)', Math.abs(e) < 0.01, `${at} ${k} ${e}`, e); }); if (f && f.isDay) { const k = Object.keys(U).find(q => /^gulik/i.test(q)), e = ang(U[k], r.gul); put('Gulika, births by day (deg)', Math.abs(e) < 0.1, `${at} ${e}`, e); }
    A.setRiseMode('center'); const Q = A.dayLimbs(y, m, d, lat, lon, tz), T = A.muhurtaTables(y, m, d, lat, lon, tz), h0 = A.localToJd(y, m, d, 0, 0, 0, tz), near = (j, h) => { const e = (((j - h0) * 24 - h + 36) % 24) - 12; return Math.abs(e) * 3600 < 45; };
    [Q.rahu, Q.yama, Q.gulika].forEach((w, i) => put('Rahu kaal, Yamaganda and Gulika', near(w.start, r.tm[i][0]) && near(w.end, r.tm[i][1]), `${at} ${i}`)); if (Q.abhijit) put('Abhijit', near(Q.abhijit.start, r.tm[3][0]) && near(Q.abhijit.end, r.tm[3][1]), at); put('weekday', Q.weekday === r.wd, at);
    r.ho.forEach(([q, h], i) => put('hora: lord and beginning', T.horas[i].lord === PL[q] && near(T.horas[i].start, h), `${at} ${i}`)); const CH = [...T.day, ...T.night]; r.ch.forEach(([q, h], i) => { CHO[q] = CHO[q] || CH[i].name; put('choghadiya: name and beginning', CHO[q] === CH[i].name && near(CH[i].start, h), `${at} ${i}`); }); A.setRiseMode('visible');
    const Y = yog(c), N = new Set(nab(c).k); D.meta.yogas.forEach((n, i) => { const there = r.yg[i] === '1', here = YG[n] ? Y[YG[n]].on : N.has(NB[n]); put('yogas with the same rule', here === there, `${at} ${n}`); });
    const M = c.manglik, O = dos(c);[M.fromLagna, M.fromMoon, M.fromVenus, O.guruchandal === 'yes', O.shrapit === 'yes'].forEach((x, i) => put('Manglik from lagna, Moon and Venus, Guru Chandal, Shrapit', !!x === r.ds[i], `${at} ${i}`));
  }
  return { rows: Object.entries(st).map(([k, s]) => [k, s.n, s.bad.length, s.bad.slice(0, 3), +s.max.toFixed(4)]), edges, cho: CHO }; }"""

async def main():
    D = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'tests', 'jhora-second-reference.json'))); errs = []
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get('BROWSER', 'chromium')).launch(); c = await b.new_context(viewport={'width': 1200, 'height': 900}); await c.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', body='{"results":[]}'))
        g = await c.new_page(); g.set_default_timeout(3000000); g.on('pageerror', lambda e: errs.append(str(e)[:200])); await g.goto(test_page()); await g.wait_for_timeout(400); r = await g.evaluate(JS, D); n = 0
        for k, m, bad, where, mx in r['rows']: n += m; check(m > 20 and not bad, f"{k}: {m} compared, {bad} unlike{f', largest difference {mx}' if mx else ''} {where if bad else ''}")
        check(len(r['rows']) == 18 and n > 100 * len(D['charts']) and r['cho'] == {'0': 'Udveg', '1': 'Char', '2': 'Labh', '3': 'Amrit', '4': 'Kaal', '5': 'Shubh', '6': 'Rog'}, f"{n} values of {len(D['charts'])} births, {r['edges']} of them left out (a body on the edge of a sign) {len(r['rows'])}")
        check(not errs, f'no page errors {errs[:3]}'); await b.close()
    print(f'\n{len(passes)} ok, {len(fails)} failed'); sys.exit(1 if fails else 0)

asyncio.run(main())
