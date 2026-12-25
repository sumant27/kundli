"""3.1.1: the simple view and the full view say the same thing, on every page where a thing is said twice. People are made up.

  1  Jupiter and Saturn of now: "Past, present and future" uses the sentence of the transit card (good, ordinary or weak place), 120 births
  2  A dosha that is cancelled asks for no remedy: simple card, full view and Word report
  3  The gem beside a lucky number carries the verdict of the remedies page; with another date of birth typed in there is no such line
  4  The words about the average of 28 and the colours of the bars: 30 or more green, 25 to 29 amber, below 25 red
  5  Matching: a Manglik dosha seen from Venus alone is called mild, never cancelled, in nine languages
  6  Degrees: the minutes of the chart are the minutes of the table, in 20,000 places; nothing reads 30 degrees
  7  Why this time is good or hard: a reason that holds only for a part of the running phase carries its dates, and one without dates holds for the whole of it
  8  The transit wheel of today stands at this minute and agrees with the table of the sky now; another day stands at noon
  9  The head of every column of numbers stands over its numbers; no text touches the box below it
 10  Retrograde has one mark in the charts, the wheel and the ephemeris, and the note under the ephemeris explains that mark, in nine languages
 11  The better times of a subject are the same on its card, in the answer, on its own page and in the full view, lie wholly in good time,
     and nobody is told of a time outside the ages the subject is about
 12  The lucky number of the answer is the one of the numerology page
 13  The sky page calls a planet combust only within its limit, and gives the degree and minute of the table
 14  An exchange of signs has the same name on the cards and in the engine: that of the two houses whose signs are swapped, all 66 pairs of houses
 15  A planet has one word: on the page of a subject, on the remedies page, in the report's lists, in nine languages
 16  The king of the year in the answer about a year is the one of the year chart, with the dates of that year of life
 17  One sidereal time in the sheet and on the sky page
 18  The month's panchang names the running dasha of its first day and the dates on which the small period changes
 19  Until when the running part of Sade Sati lasts, and the whole of it, is what the table of Sade Sati says
 20  The line that counts the doshas counts them as their cards word them (there, light or cancelled, not there); the stronger ones come first
 21  An age is the same on every page: completed years, in the table of dashas, the page of life and past, present and future
 22  In an ordinary time the period of a planet whose card calls it a helper is never a time for care in its own subject, unless the year asks for it
 23  How strong a planet is: its own or exaltation sign makes good one weakness, not two; the remedies, the cancelled debility and the sentence
     about its sign say the same; a stretch named as the easier time is never the whole of the years looked at
 24  A year chart given as a reason of a time has the same word on the page of that year, and carries its dates when it is not the whole
     stretch; opposite reasons in one phase (two places of Saturn, two Yogini periods) carry their dates; the list of better times names
     every stretch that holds a most useful time
Run:  python tests/views_311_browser_test.py        (PARTS=1,7 for a part; BROWSER=firefox)"""
import asyncio, datetime, os, re, sys, tempfile
from playwright.async_api import async_playwright

ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = (os.environ.get('PARTS') or '1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24').split(',')
ALL = ['en', 'hn', 'hi', 'sa', 'ta', 'te', 'kn', 'ml', 'ur']
fails, passes = [], []
def check(ok, msg):
    (passes if ok else fails).append(msg); print(('ok   ' if ok else 'FAIL ') + msg, flush=True)

def test_page():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}'); js = js[:-1] + '\nwindow.__t = s => eval(s);\n}'
    f = os.path.join(tempfile.mkdtemp(prefix='kundli-views-'), 'index.html'); open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):]); return 'file://' + f

ASHA = dict(id='pA', name='Asha Sample', gender='female', date='1988-08-08', time='08:08', place='New Delhi, Delhi', lat=28.6358, lon=77.2245, tz=5.5, zone='Asia/Kolkata', node='mean', ayan='lahiri', rise='visible')
RAVI = {**ASHA, 'id': 'pB', 'name': 'Ravi Namoona', 'gender': 'male', 'date': '1985-02-11', 'time': '17:40', 'place': 'Jaipur, Rajasthan', 'lat': 26.9124, 'lon': 75.7873}
# n births between 1935 and 2024, each made the open kundli in turn
BIRTHS = """const E = __t, A = E('A'); let sd = 3119; const rn = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  const birth = () => ({ id: 'pR', name: 'Namoona', gender: rn() < .5 ? 'male' : 'female', date: `${1935 + Math.floor(rn() * 90)}-${String(1 + Math.floor(rn() * 12)).padStart(2, '0')}-${String(1 + Math.floor(rn() * 28)).padStart(2, '0')}`, time: `${String(Math.floor(rn() * 24)).padStart(2, '0')}:${String(Math.floor(rn() * 60)).padStart(2, '0')}`, place: 'Namoona', lat: 8 + rn() * 26, lon: 70 + rn() * 24, tz: 5.5, zone: 'Asia/Kolkata', node: 'mean', ayan: 'lahiri', rise: 'visible' });
  const open = p => { window.__p = p; E('compute(window.__p)'); return E('chart'); }, born = c => E('xBirthISO')(c.input);"""

async def main():
    page = test_page(); errs = []
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get('BROWSER', 'chromium')).launch()
        async def opened(lang='hn', w=1280, h=900, view='expert', people=(ASHA, RAVI), day=None):
            c = await b.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Kolkata'); await c.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', body='{"results":[]}'))
            g = await c.new_page(); g.set_default_timeout(120000); g.on('pageerror', lambda e: errs.append(f'{lang}: {str(e)[:200]}'))
            if day: await g.clock.install(time=datetime.datetime(*day, tzinfo=datetime.timezone.utc))
            await g.goto(page); await g.evaluate("([p, l, v]) => localStorage.setItem('kundli-maker-v1', JSON.stringify({ profiles: p, curId: p[0].id, ui: l, viewMode: v }))", [list(people), lang, view]); await g.reload(); await g.wait_for_timeout(600); return c, g

        if '1' in PARTS or '2' in PARTS or '3' in PARTS or '6' in PARTS or '7' in PARTS:
            c, g = await opened()
            if '1' in PARTS:
                r = await g.evaluate("() => {" + BIRTHS + """ const bad = [], seen = new Set(); for (let i = 0; i < 120; i++) { const c = open(birth()), X = E('ctx23()'), t = E("ruleReport('hn')").replace(/\\*\\*/g, '');
                  for (const k of E('transit23')(X)) { if (k.p === 'Rahu') continue; seen.add(k.p + k.k); const q = [].concat(k.q2)[0]; if (!t.includes(q)) bad.push([born(c), k.k, q]); } if (/kam madadgar/.test(t)) bad.push([born(c), 'old words']); } return [seen.size, bad.slice(0, 4), bad.length]; }""")
                check(r[0] >= 9 and not r[2], f'1 the place of Jupiter and of Saturn is told with the same words in both views, 120 births, {r[0]} kinds of place {r[1]}')
            if '2' in PARTS:
                r = await g.evaluate("() => {" + BIRTHS + """ const bad = [], no = E("s23('hn')").D.noD[0], R = E("UI.hn.doshRem"), N = E("UI.hn.doshN"); let n = 0; for (let i = 0; i < 200; i++) { const c = open(birth()), d = E('dosh23')(c), box = document.querySelector('#doshOut').innerText, rows = [];
                  E('advDocx')({ h() { }, p() { }, table(a, b) { rows.push(...b); } }, k => E('UI.hn')[k] ?? E('UI.en')[k], E("NAMES_OF('hn')"), 'hn');
                  for (const z of d) { const card = [].concat(E('doshCard23')(E('ctx23()'), z).q4).join(' '), w = rows.find(x => x[0] === N[z.k]); if (!w) { bad.push(['no row', z.k]); continue; } const inBox = box.includes(R[z.k]), inDoc = w[2].includes(R[z.k]), asks = !card.startsWith(no);
                    if (z.st === 'bhang') { n++; if (asks || inBox || inDoc || !w[2].includes(no)) bad.push([born(c), z.k, asks, inBox, inDoc]); } else if ((z.st === 'no') === asks || (z.st === 'no') === inDoc) bad.push([born(c), z.k, z.st, asks, inBox, inDoc]); } } return [n, bad.slice(0, 4), bad.length]; }""")
                check(r[0] > 30 and not r[2], f'2 200 births, {r[0]} cancelled doshas: no remedy is asked for in the simple view, the full view or the Word report; one that holds has its remedy in all three {r[1]}')
            if '3' in PARTS:
                r = await g.evaluate("() => {" + BIRTHS + """ const bad = [], V = { consider: 'gemW', no: 'gemX' }, kinds = new Set(); let n = 0; for (let i = 0; i < 80; i++) { const c = open(birth()); E("go('s-num')"); const X = E('ctx23()'), D = E('dobNums')(born(c)), t = [...document.querySelectorAll('#numOut table')].find(z => /Ratna/.test(z.textContent));
                  for (const k of [D.mool, D.bhag]) { const pl = E('NUM_PL')[k], tr = [...t.querySelectorAll('tbody tr')].find(z => z.querySelector('b').textContent === String(k)), note = tr.querySelector('small'); if (!A.PLANETS.includes(pl)) { if (note) bad.push([k, 'a note for a node']); continue; } n++; const v = E('upGem')(c, pl), w = X.b('UY', V[v] || 'gemE'); kinds.add(v); if (!note || !note.textContent.endsWith(w)) bad.push([born(c), k, v, note && note.textContent]); } }
                  const d = document.querySelector('#nmDob'); d.value = '1970-01-01'; d.dataset.auto = '0'; E("xRender('s-num')"); const other = document.querySelectorAll('#numOut table small').length; d.dataset.auto = '1'; return [n, kinds.size, bad.slice(0, 4), bad.length, other]; }""")
                check(r[0] > 100 and r[1] >= 3 and not r[3] and r[4] == 0, f'3 {r[0]} gems beside lucky numbers carry the verdict of the remedies page ({r[1]} kinds), none for another date of birth {r[2]}')
            if '6' in PARTS:
                r = await g.evaluate("() => {" + BIRTHS + """ const bad = [], dm = E('dm'), ds = E('dmsStr'), dg = E('degI'); let n = 0, k = 0; for (let i = 0; i < 2000; i++) { const p = birth(), [y, m, d] = p.date.split('-').map(Number), [hh, mm] = p.time.split(':').map(Number), c = A.makeChart({ y, m, d, hh, mm, ss: 0, tz: 5.5, lat: p.lat, lon: p.lon, ayan: 'lahiri', nodeMode: 'mean' });
                  for (const x of [c.lagnaDeg, ...A.ALL.map(q => c.planets[q].deg)]) { n++; const a = ds(x), b = dm(x); if (a.slice(0, b.length) !== b || a.startsWith('30°') || String(dg(x)) !== a.split('°')[0]) bad.push([x, a, b]); if (Math.floor(x * 60) !== Math.floor(Math.round(x * 3600) / 60)) k++; } } return [n, k, bad.slice(0, 3), bad.length, ds(29.99999), ds(12 + 59 / 60 + 59.8 / 3600)]; }""")
                check(r[0] == 20000 and r[1] > 50 and not r[3] and r[4] == '29°59\'59"' and r[5] == '13°00\'00"', f'6 {r[0]} places: the minutes of the chart are those of the table ({r[1]} stood on the edge) {r[2]}')
            if '7' in PARTS:
                r = await g.evaluate("() => {" + BIRTHS + """ const bad = [], now = A.dateToJd(new Date()), T = E('G31').hn; let n = 0, dated = 0, das = 0; const own = (c, body, tag, a, b) => { let t = 0; const st = (b - a) / 400; for (let j = a + st / 2; j < b; j += st) { const s = Math.floor(A.bodySid(body, j, 'mean') / 30), h = (s - c.moonSign + 12) % 12 + 1;
                    if (tag === 'jgood' ? [2, 5, 7, 9, 11].includes(h) : tag === 'jbad' ? [8, 12].includes(h) : tag === 'sgood' ? [3, 6, 11].includes(h) : tag === 'ss' ? [12, 1, 2].includes(h) : tag === 'ash' ? h === 8 : h === 4) t++; } return t / 400; };
                  for (let i = 0; i < 150; i++) { const c = open(birth()), ph = E('phPhases')(c, Math.max(now, c.jd + .01), now + 1, true)[0]; if (!ph) continue; const R = E('phReasons')(c, ph);
                    if (ph.full[0] < ph.start - .5) for (const q of R.filter(q => q.k === 'ad')) { const md = c.vimshottari.periods.find(m => m.lord === q.md && m.start < ph.end && m.end > ph.start), ad = md.ads.find(a => a.lord === q.ad), x = Math.max(ad.start, ph.start), z = Math.min(ad.end, ph.end); das++; if ((z - x < .97 * (ph.end - ph.start)) !== !!q.at || (q.at && (Math.abs(q.at[0][0] - x) > .02 || Math.abs(q.at[0][1] - z) > .02))) bad.push([born(c), 'antardasha', q.md, q.ad, q.at]); }
                    for (const q of R) { const body = q.k[0] === 'j' ? 'Jupiter' : ['ss', 'ash', 'kan', 'sgood'].includes(q.k) ? 'Saturn' : ''; if (!body) continue; n++; const f = own(c, body, q.k, ph.start, ph.end);
                      if (q.at) { dated++; for (const [a, b] of q.at) if (own(c, body, q.k, a + .2, b - .2) < .99) bad.push([born(c), q.k, 'dates do not hold']); if (f > .985) bad.push([born(c), q.k, 'dates without need', f]); } else if (ph.full[0] < ph.start - .5 && f < .955) bad.push([born(c), q.k, 'no dates', f]); }
                    const t = E('phReasonText')(c, ph, E("NAMES_OF('hn')"), 'hn'); if (/undefined|NaN|\\{\\w\\}/.test(t)) bad.push(t.slice(0, 120)); } return [n, dated, bad.slice(0, 4), bad.length, das]; }""")
                check(r[0] > 80 and r[1] > 15 and r[4] > 100 and not r[3], f'7 {r[0]} reasons from Jupiter and Saturn for the running time: the {r[1]} that hold for a part of it carry the right dates, and so do {r[4]} periods of the dasha {r[2]}')
            await c.close()

        if '4' in PARTS:
            c, g = await opened(); bad = []
            for l in ALL:
                t = await g.evaluate(f"() => __t(\"(UI['{l}'].savNote || UI.en.savNote)\")")
                if not ('28' in t and '30' in t and '25' in t): bad.append((l, t))
            r = await g.evaluate("""() => { __t("go('s-av')"); const c = __t('chart'); return [...document.querySelectorAll('#s-av .bars > *')].map(e => { const m = e.lastElementChild && e.lastElementChild.textContent.match(/^\\s*(\\d+)\\s*$/), f = [...e.querySelectorAll('*')].map(x => getComputedStyle(x).backgroundColor).find(x => x && !/rgba\\(0, 0, 0, 0\\)|transparent/.test(x)); return m && f ? [+m[1], f] : null; }).filter(Boolean); }""")
            col = {}
            for v, f in r: col.setdefault('g' if v >= 30 else 'a' if v >= 25 else 'r', set()).add(f)
            check(not bad and len(r) == 12 and len(col) == 3 and all(len(x) == 1 for x in col.values()) and len(set.union(*col.values())) == 3, f'4 the words about the average of 28 agree with the colours, in nine languages {bad} {[(k, sorted(v)) for k, v in col.items()]}'); await c.close()

        if '5' in PARTS:
            bad = []; seen = set()
            for l in ALL:
                c, g = await opened(l, 390, 860, 'saral'); await g.evaluate("__t(\"go('s-milan')\")"); await g.select_option('#pSaved', value='pB'); await g.locator('#fm button[type=submit], #fm .btn').first.click(); await g.wait_for_timeout(500)
                r = await g.evaluate("""l => { const X = __t('ctx23()'), all = [...document.querySelectorAll('#s-milan .s3c p')].map(p => p.textContent), cut = X.b('M', 'mg2', 0, { x: 'Ravi Namoona', y: '§' }).split('§')[0]; return [all.filter(t => t.startsWith('Ravi Namoona: ') && t.includes(X.b('CT', 'venO')))[0] || '', all.some(t => t.startsWith(cut)), all.some(t => t.startsWith(X.b('M', 'mg2', 0, { x: 'Asha Sample', y: '§' }).split('§')[0]))]; }""", l)
                seen.add(r[0])
                if not r[0] or r[1] or not r[2]: bad.append((l, r))
                await c.close()
            check(not bad and len(seen) == 9, f'5 a Manglik dosha seen from Venus alone is mild, a cancelled one is cancelled, in nine languages {bad[:2]}')

        if '8' in PARTS:
            c, g = await opened(day=(2026, 12, 25, 9, 20))
            r = await g.evaluate("""() => { __t("go('s-gochar')"); const mid = document.querySelector('#gwBox .gw-c').textContent, cell = s => [...document.querySelectorAll(s)].map(tr => tr.children[1].textContent.replace(/\\s+/g, ' ').trim()), a = cell('#gwT tbody tr'); __t("go('s-planets')"); const b = cell('#gatiBox table tbody tr'); __t("go('s-gochar')"); document.querySelector('#gwD2').click(); const next = document.querySelector('#gwBox .gw-c').textContent; document.querySelector('#gwToday').click(); return [mid, a, b, next, document.querySelector('#gwBox .gw-c').textContent]; }""")
            check('14:50' in r[0] and r[1] == r[2] and len(r[1]) == 9 and '26' in r[3] and '12:00' in r[3] and r[4] == r[0], f'8 the wheel stands at this minute ({r[0]}) and agrees with the table of the sky; the next day stands at noon ({r[3]}) {[(x, y) for x, y in zip(r[1], r[2]) if x != y]}'); await c.close()

        if '9' in PARTS:
            bad = {}; gap = {}; n = 0
            for view, lang in (('expert', 'hn'), ('expert', 'ur'), ('saral', 'ta')):
                c, g = await opened(lang, 1280, 900, view)
                for s in await g.evaluate("() => [...document.querySelectorAll('section.screen')].map(s => s.id)"):
                    await g.evaluate(f"() => {{ __t(\"go('{s}')\"); for (const d of document.querySelectorAll('#{s} details')) d.open = true; }}"); await g.wait_for_timeout(160)
                    r = await g.evaluate("""s => { const o = [], q = []; let n = 0; const side = e => { const a = getComputedStyle(e).textAlign, rtl = getComputedStyle(e).direction === 'rtl'; return a === 'start' || a === '-webkit-auto' ? rtl ? 'right' : 'left' : a === 'end' ? rtl ? 'left' : 'right' : a; };
                      for (const t of document.querySelectorAll(`#${s} table`)) { if (!t.getClientRects().length) continue; const hr = t.querySelector('thead tr:last-child'), hs = hr ? [...hr.children] : []; if (!hs.length || hs.some(h => h.colSpan > 1)) continue; const row = [...t.querySelectorAll('tbody tr')].find(r => r.children.length === hs.length); if (!row) continue;
                        hs.forEach((h, i) => { if (!h.textContent.trim() || !h.getClientRects().length) return; n++; if (side(h) !== side(row.children[i])) o.push([t.id || t.className, h.textContent.trim().slice(0, 20)]); }); }
                      for (const h of document.querySelectorAll(`#${s} .hint`)) { if (!h.getClientRects().length || !h.textContent.trim() || /flex|grid/.test(getComputedStyle(h.parentElement).display)) continue; let k = h.nextElementSibling; while (k && (!k.getClientRects().length || !k.getBoundingClientRect().height)) k = k.nextElementSibling; if (k && k.matches('div,table,svg')) { const d = k.getBoundingClientRect().top - h.getBoundingClientRect().bottom; if (d < 5) q.push([h.textContent.trim().slice(0, 24), Math.round(d)]); } }
                      return [n, o, q]; }""", s)
                    n += r[0]
                    if r[1]: bad[f'{view} {lang} {s}'] = r[1][:3]
                    if r[2]: gap[f'{view} {lang} {s}'] = r[2][:2]
                await c.close()
            check(n > 700 and not bad, f'9 {n} heads of columns stand over their cells on every page {dict(list(bad.items())[:4])}')
            check(not gap, f'9 no explanation touches the box below it {dict(list(gap.items())[:4])}')

        if '10' in PARTS:
            bad = []
            for l in ALL:
                c, g = await opened(l, day=(2026, 12, 25, 9, 20))
                r = await g.evaluate("""() => { const f = __t("t('flagR')"); __t("go('s-gochar')"); const w = [...new Set([...document.querySelectorAll('#gwBox .gw-r')].map(e => e.textContent))]; __t("go('s-eph')"); const e = [...new Set([...document.querySelectorAll('#ephT .rt')].map(x => x.textContent))], note = __t("t('ephNote')"); __t("go('s-charts')"); const ch = document.querySelector('#s-charts svg').textContent; return [f, w, e, note.includes(f + ' = '), ch.includes(f)]; }""")
                if r[1] != [r[0]] or r[2] != [r[0]] or not r[3] or not r[4]: bad.append((l, r))
                await c.close()
            check(not bad, f'10 one mark for retrograde in the charts, the wheel and the ephemeris, explained in the note, in nine languages {bad[:3]}')

        if any(str(k) in PARTS for k in range(11, 25)):
            c, g = await opened()
            if '11' in PARTS:
                r = await g.evaluate("() => {" + BIRTHS + """ const bad = [], G31 = E('good31'), win = E('winTxt23'), AGE = E('AGE23'), LV = E('LV23'), LIST = E('AREA23'), QA = { career: 'career', wealth: 'money', marriage: 'marriage', property: 'property', children: 'children', foreign: 'foreign', edu: 'study' }; let n = 0, w = 0, none = 0; const fd = j => E('fmtDate')(j, E('N')());
                  for (let i = 0; i < 45; i++) { const c = open(birth()), X = E('ctx23()'), now = Math.max(E('now23')(), c.jd); for (const k of LIST) { const W = G31(c, k), l = W.slice(0, 3).map(x => win(X, x)); n++; w += W.length; if (!l.length) none++;
                    const card = JSON.stringify(E('areaCard23')(X, k)), own = JSON.stringify(E('topicCards31')(X, k)), full = E('pxAreaMd')(c, k, 'hn', E('N')(), fd, E("hmFor('hn')"), true).join(' '), ans = QA[k] ? JSON.stringify(E('ans23')(X, QA[k])) : null;
                    for (const t of l) { if (!card.includes(t)) bad.push([born(c), k, 'card', t]); if (!own.includes(t)) bad.push([born(c), k, 'own page', t]); if (ans && !ans.includes(t)) bad.push([born(c), k, 'answer', t]); }
                    for (const x of W.slice(0, 8)) if (!full.includes(`${fd(x.start)} – ${fd(x.end)}`)) bad.push([born(c), k, 'full view', fd(x.start)]);
                    for (const x of W) { const ages = AGE[k] || [0, 118], a = (x.start - c.jd) / A.YR, b = (x.end - c.jd) / A.YR; if (x.start < now - 1 || a < ages[0] - .01 || b > ages[1] + .01) bad.push([born(c), k, 'outside its ages or in the past', a, b]); for (let q = 0; q < 4; q++) { const j = x.start + (x.end - x.start) * (q + .5) / 4, z = E('topAt')(c, k, j); if (!z || z.lv !== 'g') bad.push([born(c), k, 'not a good time', z && z.lv]); } } } } return [n, w, none, bad.slice(0, 4), bad.length]; }""")
                check(r[0] > 400 and r[1] > 500 and not r[4], f'11 {r[1]} better times of {r[0]} subjects are told alike on the card, in the answer, on the own page and in the full view, inside the ages of the subject {r[3]}')
            if '12' in PARTS:
                r = await g.evaluate("() => {" + BIRTHS + """ const bad = []; let n = 0; for (let i = 0; i < 40; i++) { const c = open(birth()), X = E('ctx23()'), D = E('dobNums')(born(c)), L = E('lucky31')(X, D); E("go('s-num')"); const page = [document.querySelector('#s-num'), ...document.querySelectorAll('#s-num .s3c')].map(e => e.textContent).join(' ').replace(/\\s+/g, ' '), q = [].concat(E('ans23')(X, 'lucky').q1)[0].replace(/\\*\\*/g, ''); n++; if (q !== L.luck.replace(/\\*\\*/g, '')) bad.push([born(c), q, L.luck]); const num = String(D.mool); if (!page.includes(num)) bad.push([born(c), 'number', num]); } return [n, bad.slice(0, 3), bad.length]; }""")
                check(r[0] == 40 and not r[2], f'12 the lucky number of the answer is that of the numerology page, {r[0]} births {r[1]}')
            if '13' in PARTS:
                r = await g.evaluate("""() => { const E = __t, A = E('A'), O = E('KH_ORB'), no = E("t('khSeeNo')"), br = (no.match(/\\([^)]*\\)/) || [''])[0], bad = []; let n = 0, m = 0, near = 0; const pl = { lat: 28.6139, lon: 77.209, h: 0, tz: 5.5, zone: 'Asia/Kolkata', name: 'New Delhi' }, nm = E('N')();
                  for (let i = 0; i < 260; i++) { const j = 2461000.5 + i * 7.3; E(`khWhen = () => { const l = A.jdToLocal(${j}, 5.5); return { y: l.y, m: l.m, d: l.d, tz: 5.5, jd: ${j} }; }`); const h = E('khRenderSky')(pl, nm), box = document.createElement('div'); box.innerHTML = h; for (const p of ['Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn']) { const c = [...box.querySelectorAll('.chip')].find(z => z.querySelector('b').textContent.startsWith(nm.planets[p])); if (!c) { bad.push(['no card', p]); continue; } n++; const L = E('khSid')(p, j), back = ((E('khSid')(p, j + .5) - E('khSid')(p, j - .5) + 540) % 360) - 180 < 0, el = A.planetInfo(p, j).elong, ast = br && c.textContent.includes(br); if (ast) m++; if (el < O[p][back ? 1 : 0] + 3 && !ast) near++; if (ast && el >= O[p][back ? 1 : 0]) bad.push([j, p, el]); if (!c.textContent.includes(E('dm')(L % 30))) bad.push([j, p, 'degree']); } } return [n, m, near, br, bad.slice(0, 3), bad.length]; }""")
                check(r[0] == 1300 and r[1] > 60 and r[2] > 5 and r[3] and not r[5], f'13 the sky page, 260 evenings: a planet is called combust {r[1]} times, always within its limit; {r[2]} times it is only too near the Sun to be seen {r[4]}')
            if '14' in PARTS:
                r = await g.evaluate("""() => { const E = __t, A = E('A'), yog = E('yogEv31'), bad = [], seen = new Set(); let sd = 4177, n = 0; const rn = () => (sd = (sd * 16807) % 2147483647) / 2147483647, N = { mp: 'Maha Parivartana', kp: 'Khala Parivartana', dp: 'Dainya Parivartana' };
                  for (let i = 0; i < 3000; i++) { const c = A.makeChart({ y: 1930 + Math.floor(rn() * 110), m: 1 + Math.floor(rn() * 12), d: 1 + Math.floor(rn() * 28), hh: Math.floor(rn() * 24), mm: Math.floor(rn() * 60), ss: 0, tz: 5.5, lat: 8 + rn() * 28, lon: 70 + rn() * 25, ayan: 'lahiri', nodeMode: 'mean' }), H = p => c.planets[p].house, S = p => c.planets[p].sign, Y = yog(c), want = [];
                    for (let a = 0; a < 7; a++) for (let b = a + 1; b < 7; b++) { const p = A.PLANETS[a], q = A.PLANETS[b]; if (A.SIGN_LORD[S(p)] === q && A.SIGN_LORD[S(q)] === p) { const hs = [H(p), H(q)].sort((x, y) => x - y); n++; seen.add(hs.join()); want.push([hs.some(h => h === 6 || h === 8 || h === 12) ? 'dp' : hs.includes(3) ? 'kp' : 'mp', p, q].join()); } }
                    const cards = ['mp', 'kp', 'dp'].flatMap(k => Y[k].on ? Y[k].f.map(z => [k, z[2].p, z[2].q].join()) : []), eng = c.yogas.filter(z => z.t === 'pv').map(z => [Object.keys(N).find(k => N[k] === z.key), z.a[0], z.a[1]].join()), s = l => l.slice().sort().join(' ');
                    if (s(cards) !== s(want) || s(eng) !== s(want)) bad.push([s(want), s(cards), s(eng)]); } return [n, seen.size, bad.slice(0, 2), bad.length]; }""")
                check(r[0] > 800 and r[1] == 66 and not r[3], f'14 {r[0]} exchanges of signs, all {r[1]} pairs of houses: one name on the cards and in the engine {r[2]}')
            if '15' in PARTS:
                r = await g.evaluate("(LANGS) => {" + BIRTHS + """ const bad = []; let k1 = 0, k3 = 0, k4 = 0; for (let i = 0; i < 135; i++) { const l = LANGS[i % 9]; E(`ui = '${l}'`); const c = open(birth()), X = E('ctx23')(l), nm = E('N')(), W = E('phW')(l), word = p => E('lvWord23')(X, E('role31')(c, p), 'h');
                    for (const k of ['career', 'wealth', 'marriage', 'property', 'children', 'health', 'foreign', 'spirit', 'edu']) { const md = E('pxAreaMd')(c, k, l, nm, j => E('fmtDate')(j, nm), E('hmFor')(l), true).join(' '); for (const p of E('area23')(c, k).kar) { k1++; if (!md.includes(word(p).toLowerCase())) bad.push([l, k, p, word(p)]); } }
                    const up = E('upayPlan')(c, { focus: 'general' }); for (const h of up.houses) { k3++; if (['weak', 'mid', 'strong'][h.st] !== E('phSt')(c, h.lord)) bad.push([l, 'remedies page', h.lord]); }
                    const R = E('ruleReport')(l).split('\\n'), ln = f => R.find(z => z.startsWith('- ' + f('§').split('§')[0])), help = ln(W.help), care = ln(W.care); for (const p of A.ALL) { k4++; const role = E('role31')(c, p); if (help && help.includes(nm.planets[p]) && role !== 'g') bad.push([l, 'report, helper', p]); if (care && care.includes(nm.planets[p]) && role !== 'r') bad.push([l, 'report, care', p]); if ((role === 'g' && !help) || (role === 'r' && !care)) bad.push([l, 'report, line missing', p]); } }
                  E("ui = 'hn'"); return [k1, k3, k4, bad.slice(0, 4), bad.length]; }""", ALL)
                check(r[0] > 1500 and r[1] > 100 and not r[4], f'15 {r[0]} words on the planets of a subject, {r[1]} lords on the remedies page and {r[2]} planets in reports carry the word of the planet\'s own card, in nine languages {r[3]}')
            if '16' in PARTS:
                r = await g.evaluate("() => {" + BIRTHS + """ const bad = []; let n = 0; for (let i = 0; i < 40; i++) { const c = open(birth()), X = E('ctx23()'), y = 2027 + i % 9, a = JSON.stringify(E('ans23')(X, 'year', { year: y })), yr = A.localToJd(y, 1, 1, 0, 0, 0, 5.5), end = A.localToJd(y, 12, 31, 23, 0, 0, 5.5), from = Math.max(yr, c.jd); if (y < 2027 || end < c.jd) continue;
                    for (let k = Math.max(0, Math.floor((from - c.jd) / A.YR) - 1); k <= Math.floor((end - c.jd) / A.YR); k++) { const v = A.varshphal(c, k), e = E('yrEnd31')(c, v), P = E('varsheshwar')(v); if (Math.min(e, end) - Math.max(v.jd, from) <= 25) continue; n++; if (!a.includes(X.b('VS', 'raD', 0, { a: X.f(v.jd), b: X.f(e), P: X.P(P), K: X.pw(P, 0) }))) bad.push([born(c), y, P]);
                      E(`varshaAge = ${k}`); E("go('s-varsha')"); const page = document.querySelector('#s-varsha').textContent; if (!page.includes(X.P(P))) bad.push([born(c), y, P, 'year page']); } } return [n, bad.slice(0, 3), bad.length]; }""")
                check(r[0] > 60 and not r[2], f'16 {r[0]} kings of the year in answers are those of the year chart, with their dates {r[1]}')
            if '17' in PARTS:
                r = await g.evaluate("""() => { const E = __t, A = E('A'), bad = []; let sd = 881, n = 0; const rn = () => (sd = (sd * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 1500; i++) { const lon = 70 + rn() * 25, c = A.makeChart({ y: 1930 + Math.floor(rn() * 100), m: 1 + Math.floor(rn() * 12), d: 1 + Math.floor(rn() * 28), hh: Math.floor(rn() * 24), mm: Math.floor(rn() * 60), ss: 0, tz: 5.5, lat: 8 + rn() * 28, lon, ayan: 'lahiri', nodeMode: 'mean' }); n++; const a = E('hms')(A.proDetails(c).lst), b = E('hms')((((A.gast(c.jd) + lon) % 360 + 360) % 360) / 15); if (a !== b) bad.push([a, b]); } return [n, bad.slice(0, 2), bad.length]; }""")
                check(r[0] == 1500 and not r[2], f'17 one sidereal time in the sheet and on the sky page, {r[0]} births {r[1]}')
            if '18' in PARTS:
                r = await g.evaluate("() => {" + BIRTHS + """ const bad = []; let n = 0, ch = 0; for (let i = 0; i < 30; i++) { const c = open(birth()); E("go('s-cal')"); const t = document.querySelector('#calPlace').textContent.replace(/\\s+/g, ' '), nm = E('N')(), l = A.jdToLocal(E('now23')(), 5.5), a = A.localToJd(l.y, l.m, 1, 0, 0, 0, 5.5), b = A.localToJd(l.m === 12 ? l.y + 1 : l.y, l.m === 12 ? 1 : l.m + 1, 1, 0, 0, 0, 5.5), cd = A.currentDasha(c, a + .02); if (!cd || c.jd > a) continue; n++; const names = [cd.md, cd.ad, cd.pd].filter(Boolean).map(z => nm.planets[z.lord]); for (const x of names) if (!t.includes(x)) bad.push([born(c), 'name', x, t.slice(0, 160)]); const pd = cd.pd; if (pd && pd.end < b) { ch++; if (!t.includes(E('fmtDate')(pd.end, nm))) bad.push([born(c), 'date', E('fmtDate')(pd.end, nm), t.slice(0, 200)]); } } return [n, ch, bad.slice(0, 3), bad.length]; }""")
                check(r[0] > 25 and r[1] > 3 and not r[3], f'18 the panchang of a month names the running dasha, {r[0]} births, {r[1]} with a change inside the month {r[2]}')
            if '19' in PARTS:
                r = await g.evaluate("() => {" + BIRTHS + """ const bad = []; let n = 0; for (let i = 0; i < 260 && n < 40; i++) { const c = open(birth()), X = E('ctx23()'), now = E('now23')(), z = E('transit23')(X).find(q => q.p === 'Saturn'); if (!z || !/^ss|^s?12$|^1$|^2$/.test(String(z.k)) && !JSON.stringify(z.q2).includes('Sade')) continue; const h = (Math.floor(A.bodySid('Saturn', now, 'mean') / 30) - c.moonSign + 12) % 12 + 1; if (![12, 1, 2].includes(h)) continue; n++; const seg = A.signSegments('Saturn', now - 4200, now + 4200, 6, 'mean'), in3 = q => [12, 1, 2].includes((q.sign - c.moonSign + 12) % 12 + 1), k = seg.findIndex(q => q.start <= now && now < q.end); let e = k; for (let q = k; q < seg.length && seg[q].start - seg[e].end < 400; q++) if (in3(seg[q])) e = q; const txt = JSON.stringify(z.q2), last = X.f(seg[e].end); if (!txt.includes(last)) bad.push([born(c), h, last, txt.slice(0, 260)]); } return [n, bad.slice(0, 2), bad.length]; }""")
                check(r[0] > 15 and not r[2], f'19 the end of Sade Sati is told as the sky gives it, {r[0]} births now in it {r[1]}')
            if '20' in PARTS:
                r = await g.evaluate("() => {" + BIRTHS + """ const bad = [], D = E("s23('hn')").D; let n = 0, light = 0; E("viewMode = 'saral'"); for (let i = 0; i < 120; i++) { const c = open(birth()); E("go('s-dosh')"); const X = E('ctx23()'), page = document.querySelector('#s-dosh'), m = page.textContent.match(/Hai: (\\d+)\\. Kat gaya ya halka: (\\d+)\\. Nahi hai: (\\d+)/), k = { y: 0, l: 0, n: 0 }, order = []; if (!m) { bad.push([born(c), 'no line']); continue; }
                    for (const e of page.querySelectorAll('.s3c')) { const h = e.querySelector('h4'), t = [...e.querySelectorAll('.s3q p')].map(p => p.textContent); if (!h) continue; const nm = h.textContent, is = s => t.includes(X.b('D', s, 0, { D: nm })); if (is('yes')) { k.y++; order.push(0); } else if (is('part') || is('bhang')) { k.l++; order.push(1); if (is('part')) light++; } else if (is('no')) { k.n++; order.push(2); } }
                    n++; if (k.y !== +m[1] || k.l !== +m[2] || k.n !== +m[3] || k.y + k.l + k.n !== 11) bad.push([born(c), m[0], k]); if (order.some((x, i) => i && x < order[i - 1])) bad.push([born(c), 'order', order.join('')]);
                    const care = [].concat(E('summary23')(X).find(z => z.id === 'su-care').q2).join(' '), by = E('doshBy31')(c, 'yl').filter(d => d.k !== 'sadesati').map(d => E('DNAME23')('hn', d.k) + ': '); by.slice(0, 3).forEach(t => { if (!care.includes(t)) bad.push([born(c), 'summary lacks', t]); }); } E("viewMode = 'expert'"); return [n, light, bad.slice(0, 3), bad.length]; }""")
                check(r[0] == 120 and r[1] > 10 and not r[3], f'20 the count of doshas is that of the cards, 120 births, {r[1]} of them light, the stronger ones first and on the Summary {r[2]}')
            if '21' in PARTS:
                r = await g.evaluate("() => {" + BIRTHS + """ const bad = []; let n = 0; for (let i = 0; i < 60; i++) { const c = open(birth()), want = c.vimshottari.periods.filter(m => m.end > c.jd && (m.start - c.jd) / A.YR < 85).map(m => [m.start, m.end].map(j => Math.max(0, Math.floor((j - c.jd) / A.YR + .003))).join('–')); E("go('s-dasha')"); const a = [...document.querySelectorAll('#tMD tbody tr')].map(r => r.children[3].textContent.trim()); E("go('s-phala')"); const b = (document.querySelector('#s-phala').textContent.match(/umar \\d+–\\d+/g) || []).map(x => x.slice(5)), md = E('ruleReport')('hn'); const q = (md.match(/umar \\d+–\\d+/g) || []).map(x => x.slice(5)); n += want.length;
                    want.forEach((w, k) => { if (a[k] !== w) bad.push([born(c), 'dasha table', w, a[k]]); if (b[k] !== w) bad.push([born(c), 'life page', w, b[k]]); }); for (const x of q) if (!want.includes(x) && !a.includes(x)) bad.push([born(c), 'past, present, future', x]); } return [n, bad.slice(0, 3), bad.length]; }""")
                check(r[0] > 400 and not r[2], f'21 {r[0]} ages of dashas are the same completed years on every page {r[1]}')
            if '22' in PARTS:
                r = await g.evaluate("() => {" + BIRTHS + """ const bad = []; let n = 0, m = 0; for (let i = 0; i < 150; i++) { const c = open(birth()); for (const k of E('AREA23')) { const w = E('tie31')(c, k).w, yk = E('VT23')[k]; for (const x of E('topLife')(c, k)) { for (const q of x.parts) { if (!q.L || q.end - q.start < 60) continue; const ph = E('phAt')(c, (q.start + q.end) / 2); if (!ph || E('LV23')[ph.cls] !== 'a') continue; const ro = [...new Set([q.md, q.ad])].filter(p => w[p]).map(p => E('role31')(c, p)); if (!ro.every(z => z === 'g')) continue; n++; if (x.lv !== 'r') continue; m++; const y = yk ? E('phYearAt')(c, (q.start + q.end) / 2) : null; if (!y || y.top[k] !== 'r') bad.push([born(c), k, q.md, q.ad, q.s]); } } } } return [n, m, bad.slice(0, 3), bad.length]; }""")
                check(r[0] > 1500 and not r[3], f'22 {r[0]} periods of helpers in an ordinary time: {r[1]} ask for care in their own subject, each in a year whose own chart asks for it {r[2]}')
            if '23' in PARTS:
                r = await g.evaluate("(LANGS) => {" + BIRTHS + """ const bad = []; let k1 = 0, k2 = 0, k3 = 0, k4 = 0, k5 = 0; for (let i = 0; i < 216; i++) { const l = LANGS[i % 9]; E(`ui = '${l}'`); const c = open(birth()), X = E('ctx23')(l), st = p => E('phSt')(c, p), but = X.b('YW', 'but');
                    for (const p of A.PLANETS) { const q = c.planets[p], d = E('bvDig')(p, q.sign, q.deg, c), s = E('bvData')(c).sb.planets[p].ratio, high = ['exalted', 'own', 'mt'].includes(d), burnt = q.combust && p !== 'Mercury', low = s < 0.9, m = (low ? 1 : 0) + (burnt ? 1 : 0), w = st(p); k1++;
                      if (high && (w === 'weak') !== (m === 2)) bad.push([born(c), p, d, s, q.combust, w]); if (!high && m && s < 1.25 && w !== 'weak') bad.push([born(c), p, 'should be weak', d, s, w]); if (w === 'weak' && !m && d !== 'debilitated') bad.push([born(c), p, 'weak without a reason', d, s]); if (w === 'strong' && (burnt || d === 'debilitated')) bad.push([born(c), p, 'should not be strong']);
                      const t = E('state31')(X, p), link = t.some(z => z.includes(but)), sign = high || (q.dignity === 'debilitated' && E('phNB')(c, p)), flaw = low || q.combust; if (sign && flaw) k4++; if (link !== !!(sign && flaw && w !== 'strong')) bad.push([born(c), l, p, 'linking sentence', link, w]); }
                    for (const q of E('upCards23')(X, 'general')) if (q.role === 'strengthen') { k2++; const says = q.why1 === X.b('UY', 'yG', 0, { P: X.P(q.p) }); if (st(q.p) === 'strong' || says !== (st(q.p) === 'weak')) bad.push([born(c), l, q.p, 'remedy', st(q.p), q.why1]); }
                    const y = E('yogas31')(X).find(z => z.k === 'nb'); if (y.on) { k3++; const wk = y.ps.some(p => st(p) === 'weak'); if ((y.st === 'S' && wk) || (y.st === 'W' && !wk && !y.ps.some(p => c.planets[p].combust))) bad.push([born(c), 'cancelled debility', y.st, y.ps.map(st)]); }
                    for (const k of E('AREA23')) { const z = E('span31')(c, k); if (z) for (const e of E('easier31')(c, k)) { k5++; if (e.end - e.start >= 0.8 * (z[1] - z[0])) bad.push([born(c), k, 'easier time is the whole span']); } } }
                  // the text of a planet in a house names its strength of direction; "strongest" would clash with a planet that is debilitated there
                  const G = E('GIH'); for (const l of LANGS) for (const p of A.ALL) { if (!G[l] || G[l][p].length !== 12) bad.push([l, p, 'texts of the houses']); else for (const t of G[l][p]) if (/strongest|sabse balwaan|सबसे बली|سب سے مضبوط|बलिष्ठ|மிக வலிமை|అత్యంత బలం|ಅತ್ಯಂತ ಬಲಶಾಲಿ|ഏറ്റവും ശക്ത/.test(t)) bad.push([l, p, t]); }
                  E("ui = 'hn'"); return [k1, k2, k3, k4, k5, bad.slice(0, 4), bad.length]; }""", ALL)
                check(r[0] == 1512 and r[1] > 40 and r[2] > 50 and r[3] > 60 and r[4] > 100 and not r[6], f'23 the strength of {r[0]} planets, {r[1]} remedies, {r[2]} cancelled debilities, {r[3]} signs told with a weakness and {r[4]} easier times agree {r[5]}')
            if '24' in PARTS:
                r = await g.evaluate("() => {" + BIRTHS + """ const bad = []; let n = 0, d = 0, m = 0, two = 0; for (let i = 0; i < 90; i++) { const c = open(birth()), X = E('ctx23()'), yrs = E('phYears')(c), word = y => (y.w1 = y.w1 || E('varshaJudge23')(c, A.varshphal(c, y.age)).lv);
                    for (const ph of E('phPhases')(c, c.jd + .01, c.jd + 85 * A.YR)) { const R = E('phReasons')(c, ph), sat = R.filter(q => ['ss', 'ash', 'kan', 'sgood'].includes(q.k)), yg = R.filter(q => q.k === 'yg'), full = q => q.at ? q.at.reduce((a, [x, z]) => a + z - x, 0) : ph.end - ph.start; if (sat.length > 1) { two++; if (sat.some(q => !q.at) || sat.reduce((a, q) => a + full(q), 0) > ph.end - ph.start + 1) bad.push([born(c), 'two places of Saturn without dates', X.f(ph.start)]); } if (yg.some(q => q.s > 0) && yg.some(q => q.s < 0)) { two++; if (yg.some(q => !q.at)) bad.push([born(c), 'two Yogini periods without dates', X.f(ph.start)]); }
                      for (const q of R) { if (q.k !== 'vyG' && q.k !== 'vyR') continue; n++; const want = q.k === 'vyG' ? 'g' : 'r'; if (q.at) d++; for (const [x, z] of q.at || [[ph.start, ph.end]]) { const slack = q.at ? 10 : Math.max(10, .03 * (z - x)); let off = 0; for (const y of yrs) { const o = Math.min(z, y.end) - Math.max(x, y.start); if (o > 0 && word(y) !== want) off += o; } if (off > slack) bad.push([born(c), q.k, X.f(x), X.f(z), Math.round(off)]); } } }
                    for (const k of E('AREA23')) { const t = E('goodTxt31')(X, k), G = E('good31')(c, k); for (const w of E('windows23')(c, k).filter(z => z.act)) { m++; const h = G.find(z => w.start < z.end && w.end > z.start); if (!h || !t.includes(E('winTxt23')(X, h))) bad.push([born(c), k, 'useful time not in the list', E('winTxt23')(X, w), t]); } } }
                  return [n, d, m, two, bad.slice(0, 3), bad.length]; }""")
                check(r[0] > 300 and r[1] > 100 and r[2] > 1000 and r[3] > 50 and not r[5], f'24 {r[0]} year charts given as a reason ({r[1]} with dates) have the word of their own page; {r[3]} pairs of opposite reasons carry their dates; {r[2]} most useful times lie in a stretch that is named {r[4]}')
            await c.close()
        await b.close()
    check(not errs, f'no error on the page {errs[:3]}')
    print(f'{len(passes)} ok, {len(fails)} failed'); sys.exit(1 if fails else 0)
asyncio.run(main())
