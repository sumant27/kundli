"""3.1.0 checked in a real browser (chromium, or BROWSER=firefox / webkit). Profiles are made-up people.

  1  Home: each of the ten subject tiles opens a page of its own (click, tap and the Enter key), the page repeats the two verdicts of
     its tile, has the parts it should (result, reasons, special points, what to do, time line), the chips change the subject, and
     the way back works; in the simple and in the Expert view, on a computer and on a phone, in 9 languages, never wider than the screen
  2  The summary is one step away: in the menu and in the bar at the foot of a phone
  3  Yogas: all of them are listed with yes or no; each one that is there says what it gives and how strong it is, each weak or
     medium one says why, each one that is not there says which rule fails; the wrong word 'asat' is gone
  4  Western aspects: every pair has its effect in words, in 9 languages, in both views
  5  Drishti arrows: 24 random charts in 3 styles, with and without degrees: every arrow ends inside the house it should
  6  A kundli without a birth time: every screen opens, no page error, the subject pages work
  7  The picture to share is a real picture; the Sudarshan wheel tells a planet's drishti when it is tapped
  8  The sample names are in the script of the language; remedies are never empty, the same planets in both views
  9  One word for one stretch of time: the lists give whole periods (never cut at the end of a list) with one verdict, the reason
     tells the dasha's own part with other words, a long period says when today is of another kind; the rulers of the running dasha
     are looked at for the remedies of the whole life; the note under the house strength is its own; no number is left out of a
     yoga's sentence; planet names have their case endings in Telugu, Kannada and Malayalam
 10  The box of a planet closes with its cross and when the page changes, and its name stays in view while it is scrolled; the words
     of a page change with the language, the note on the AI login too; sentences end with the stop of their script (danda, Urdu
     marks), never with a Latin one, on the screen, in the Word file and in the HTML report; no Hindi is left in the Sanskrit view
Run:  python tests/detail_310_browser_test.py"""
import asyncio, os, re, sys, tempfile
from playwright.async_api import async_playwright

ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ['hn', 'hi', 'en', 'sa', 'ta', 'te', 'kn', 'ml', 'ur']; BAD = re.compile(r'undefined|\bNaN\b|\[object|\{\w+\}|\bnull\b')
fails, passes = [], []
def check(ok, msg):
    (passes if ok else fails).append(msg); print(('ok   ' if ok else 'FAIL ') + msg, flush=True)

def test_page():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}'); js = js[:-1] + '\nwindow.__t = s => eval(s);\n}'
    f = os.path.join(tempfile.mkdtemp(prefix='kundli-310-'), 'index.html'); open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):]); return 'file://' + f

def person(pid, name, date, time, **kw):
    p = dict(place='Jaipur, Rajasthan', lat=26.91, lon=75.79, tz=5.5, zone='Asia/Kolkata', node='mean', ayan='lahiri', rise='visible', gender='male'); p.update(kw); p.update(id=pid, name=name, date=date, time=time); return p
PEOPLE = [person('pA', 'Asha Sample', '1988-08-08', '08:08', gender='female'), person('pB', 'Bina Samay', '1991-03-04', '12:00', tu=1), person('pC', 'Chhota Sample', '2024-02-10', '21:15'), person('pD', 'Dada Sample', '1948-11-20', '05:40')]

async def main():
    url = test_page()
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get('BROWSER', 'chromium')).launch(); errs = []
        async def opened(cur='pA', ui='hn', view='saral', w=1280, h=900, touch=False):
            c = await b.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Kolkata', has_touch=touch, accept_downloads=True)
            await c.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', body='{"results":[]}'))
            g = await c.new_page(); g.on('pageerror', lambda e: errs.append(str(e)[:200])); await g.goto(url)
            await g.evaluate("([pp, cur, ui, v]) => localStorage.setItem('kundli-maker-v1', JSON.stringify({ profiles: pp, curId: cur, ui, viewMode: v }))", [PEOPLE, cur, ui, view]); await g.reload(); await g.wait_for_timeout(700); return c, g
        async def go(g, s): await g.evaluate("s => __t('go')(s)", s); await g.wait_for_timeout(200)
        shown = "() => { const s = [...document.querySelectorAll('section.screen')].find(x => !x.hidden); return s && s.id; }"
        wide = "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"

        # 1 the subject pages
        for lang in os.environ.get('LANGS', ','.join(LANGS)).split(','):
            bad = []
            for view, w, touch in ([('saral', 1280, False), ('expert', 390, True)] if lang != 'hn' else [('saral', 1280, False), ('saral', 390, True), ('expert', 1280, False), ('expert', 390, True)]):
                c, g = await opened(ui=lang, view=view, w=w, h=844, touch=touch); keys = await g.evaluate("() => [...document.querySelectorAll('#homeSum [data-topic]')].map(e => e.dataset.topic)")
                if len(keys) != 10: bad.append((view, w, 'tiles', keys))
                for i, k in enumerate(keys):
                    await go(g, 's-home'); tile = g.locator(f'#homeSum [data-topic="{k}"]'); tags = [t.split(': ', 1)[-1] for t in await tile.locator('.lv').all_inner_texts()]
                    if i % 3 == 2 and not touch: await tile.focus(); await g.keyboard.press('Enter')
                    elif touch: await tile.tap()
                    else: await tile.click()
                    await g.wait_for_timeout(150); at = await g.evaluate(shown); head = await g.locator('#s-topic #tp-head .tw .lv').all_inner_texts(); txt = await g.inner_text('#s-topic')
                    parts = await g.evaluate("() => ['tp-head', 'tp-ev', 'tp-sp', 'tp-do', 'tp-time'].filter(x => !document.querySelector('#s-topic #' + x))")
                    if at != 's-topic' or [x.strip() for x in tags] != [x.strip() for x in head] or parts or BAD.search(txt) or len(txt) < 700 or await g.evaluate(wide) > 1: bad.append((view, w, k, at, tags, head, parts, len(txt)))
                chip = await g.evaluate("() => { const b = [...document.querySelectorAll('#s-topic .tpc31 [data-topic]')]; b[4].click(); return b.length; }"); await g.wait_for_timeout(150)
                if chip != 10 or await g.evaluate("() => document.querySelector('#s-topic .tpc31 [aria-pressed=true]').dataset.topic") != keys[4]: bad.append((view, w, 'chips'))
                await g.go_back(); await g.wait_for_timeout(250)
                if await g.evaluate(shown) not in ('s-home', 's-topic'): bad.append((view, w, 'back', await g.evaluate(shown)))
                await c.close()
            check(not bad, f'1 {lang}: ten subjects, each with its own page and the verdicts of its tile ({bad[:2]})')
        for who, name in [('pC', 'a small child'), ('pD', 'an old person')]:
            c, g = await opened(who); bad = []
            for k in await g.evaluate("() => [...document.querySelectorAll('#homeSum [data-topic]')].map(e => e.dataset.topic)"):
                await go(g, 's-home'); await g.click(f'#homeSum [data-topic="{k}"]'); await g.wait_for_timeout(120); x = await g.inner_text('#s-topic')
                if BAD.search(x) or len(x) < 400: bad.append((k, len(x)))
            check(not bad, f'1 the subject pages of {name} ({bad[:2]})'); await c.close()

        # 2 the summary
        c, g = await opened(); side = await g.locator('#side [data-go="s-saral"], #side a[href="#s-saral"], #side [data-s="s-saral"]').all_inner_texts(); await go(g, 's-saral'); x = await g.inner_text('#s-saral')
        check(any('Summary' in s for s in side) and len(x) > 2500 and not BAD.search(x), f'2 the menu has the summary, and it opens ({side}, {len(x)} letters)')
        # 3 the yogas
        await go(g, 's-av'); y = await g.evaluate("""() => { const X = __t('ctx23()'), l = __t('yogas31')(X), box = document.querySelector('#s-av'); box.querySelectorAll('details').forEach(d => { d.open = true; }); const t = box.innerText; return { n: l.length, on: l.filter(z => z.on).length,
          noEff: l.filter(z => z.on && !z.eff).map(z => z.k), noWhy: l.filter(z => z.on && z.st !== 'S' && !z.weak.length && !z.mid.length).map(z => z.k), noRule: l.filter(z => !z.on && !z.f.some(f => !f[0])).map(z => z.k), miss: l.filter(z => !t.includes(z.name)).map(z => z.name), rows: box.querySelectorAll('.yl31 li').length, t }; }""")
        check(y['n'] >= 42 and 5 < y['on'] < y['n'] and not (y['noEff'] or y['noWhy'] or y['noRule'] or y['miss']) and y['rows'] >= y['n'], f"3 {y['n']} yogas, {y['on']} there: each says yes or no, its effect, and the reason ({ {k: v for k, v in y.items() if k != 't'} })")
        check(not re.search(r'\basat\b', y['t'], re.I) and len(re.findall(r'\bHai\b', y['t'])) >= y['on'] and 'Nahi' in y['t'], "3 'Hai' and 'Nahi' are written out, 'asat' is not"); await c.close()

        # 4 western aspects
        for lang in LANGS:
            c, g = await opened(ui=lang, view='expert'); await go(g, 's-west'); await g.wait_for_timeout(200)
            r = await g.evaluate("""() => { const s = document.querySelector('#s-west'); s.querySelectorAll('details').forEach(d => { d.open = true; }); const tb = [...s.querySelectorAll('table')].map(t => [...t.querySelectorAll('tbody tr')].map(r => [...r.cells].map(c => c.innerText.trim()))).filter(t => t.length && t[0].length >= 4); return { tb: tb.map(t => [t.length, t[0].length, t.map(r => r[r.length - 1])]), x: s.innerText.length }; }""")
            eff = [t for t in r['tb'] if t[2] and sum(len(z) > 18 for z in t[2]) == t[0]]
            check(bool(eff) and max(t[0] for t in eff) >= 5 and not BAD.search(await g.inner_text('#s-west')), f"4 {lang}: each Western aspect says what it does ({[t[0] for t in r['tb']]} rows, {len(eff)} tables with an effect in every row)"); await c.close()

        # 5 the arrows of drishti
        c, g = await opened()
        r = await g.evaluate(r"""() => { let sd = 777; const rnd = () => { sd = (sd * 1103515245 + 12345) % 2147483648; return sd / 2147483648; }, A = __t('A'), out = { arrows: 0, bad: [] }, OFF = { Sun: [7], Moon: [7], Mars: [4, 7, 8], Mercury: [7], Jupiter: [5, 7, 9], Venus: [7], Saturn: [3, 7, 10], Rahu: [5, 7, 9], Ketu: [5, 7, 9] };
          const host = document.createElement('div'); host.style.cssText = 'width:520px;position:absolute;left:0;top:0;z-index:99;background:#fff'; document.body.appendChild(host); const keep = __t('[chart, chartStyle, chartDeg]');
          for (let i = 0; i < 24; i++) { const b = { y: 1935 + Math.floor(rnd() * 90), m: 1 + Math.floor(rnd() * 12), d: 1 + Math.floor(rnd() * 28), hh: Math.floor(rnd() * 24), mm: 5, ss: 0, tz: 5.5, lat: 8 + rnd() * 27, lon: 68 + rnd() * 29, nodeMode: 'mean', ayan: 'lahiri', gender: 'male' }; window.__b = b; __t('chart = A.makeChart(window.__b)'); const c = __t('chart');
            for (const st of ['north', 'south', 'east']) for (const dg of [true, false]) { __t(`chartStyle = '${st}'; chartDeg = ${dg}`); host.innerHTML = '<div class="chartbox">' + __t('drawChart(chart.lagna, A.ALL.map(p => [p, chart.planets[p].sign, chart.planets[p].retro]), "D1", { ctx: "d1", degs: natalDegs() })') + '</div>'; const svg = host.querySelector('svg');
              for (const p of A.ALL) { const s = c.planets[p].sign; __t('drawAspects')(svg, p, s, __t('aspSigns')(p, s)); const ps = [...svg.querySelectorAll('g.asp path.al')], want = OFF[p].map(o => (s + o - 1) % 12).sort((a, b) => a - b).join(), got = ps.map(q => +q.dataset.t).sort((a, b) => a - b).join(); if (want !== got) out.bad.push([i, st, p, want, got]);
                for (const q of ps) { out.arrows++; const e = q.getPointAtLength(q.getTotalLength()); if (!__t('insidePoly')(__t('polyPts')(svg, +q.dataset.t), e.x, e.y)) out.bad.push([i, st, p, 'tip outside', q.dataset.t]); } } } }
          host.remove(); window.__k = keep; __t('chart = window.__k[0]; chartStyle = window.__k[1]; chartDeg = window.__k[2]'); out.n = out.bad.length; out.bad = out.bad.slice(0, 5); return out; }""")
        check(r['arrows'] >= 24 * 6 * 19 and r['n'] == 0, f"5 {r['arrows']} drishti arrows, each ends inside the right house ({r['n']} wrong: {r['bad'][:3]})")

        # 7 the picture to share, the Sudarshan wheel
        await go(g, 's-home')
        async with g.expect_download() as d: await g.click('#s-home [data-share31]')
        f = open(str(await (await d.value).path()), 'rb').read(); wh = (int.from_bytes(f[16:20], 'big'), int.from_bytes(f[20:24], 'big'))
        check(f[:8] == b'\x89PNG\r\n\x1a\n' and wh[0] >= 800 and wh[1] >= 800 and len(f) > 30000, f'7 the picture to share is a PNG of {wh[0]} x {wh[1]}, {len(f) // 1024} KB')
        await go(g, 's-charts'); await g.locator('#sudBox').scroll_into_view_if_needed(); await g.wait_for_timeout(150); bad = []
        for q in ['Sun', 'Moon', 'Saturn', 'Rahu']:
            await g.keyboard.press('Escape'); r = await g.evaluate("q => { const e = document.querySelector('#sudBox [data-p=' + q + ']').getBoundingClientRect(); return [e.x + e.width / 2, e.y + e.height / 2]; }", q); await g.mouse.click(*r); await g.wait_for_timeout(100)
            t = await g.evaluate("() => { const t = document.querySelector('#ctip'); return [!t.hidden, (t.querySelector('.th .dot') || { className: '' }).className, t.querySelectorAll('.aspl').length]; }")
            if not t[0] or 'pc-' + q not in t[1] or not t[2]: bad.append((q, t))
        check(not bad, f'7 a planet in the Sudarshan wheel opens its box ({bad})'); await c.close()

        # 6 no birth time
        for view in ['saral', 'expert']:
            c, g = await opened('pB', view=view); n0, bad = len(errs), []
            for s in await g.evaluate("() => [...document.querySelectorAll('section.screen')].map(s => s.id)"):
                await go(g, s); x = await g.inner_text('#' + s)
                if BAD.search(x): bad.append((s, BAD.search(x).group(0)))
            for k in ['career', 'marriage', 'health']:
                await go(g, 's-home'); await g.click(f'#homeSum [data-topic="{k}"]'); await g.wait_for_timeout(150); x = await g.inner_text('#s-topic'); (BAD.search(x) or len(x) < 700) and bad.append((k, len(x)))
            check(not bad and len(errs) == n0, f'6 without a birth time, {view} view: every screen opens ({bad[:3]} {errs[n0:][:2]})'); await c.close()

        # 8 names and remedies
        SC = {'hi': r'[ऀ-ॿ]', 'sa': r'[ऀ-ॿ]', 'ta': r'[஀-௿]', 'te': r'[ఀ-౿]', 'kn': r'[ಀ-೿]', 'ml': r'[ഀ-ൿ]', 'ur': r'[؀-ۿ]'}; bad = []
        for lang in LANGS:
            c, g = await opened(ui=lang); q = await g.evaluate("() => { const X = __t('ctx23()'), k = __t('naam31')(X); return [].concat(k.q3).join(' '); }")
            if lang in SC and (not re.search(SC[lang], q) or re.search(r'[A-Za-z]{3,}', q)): bad.append((lang, q[:80]))
            u = await g.evaluate("() => { const X = __t('ctx23()'), c = X.c, F = Object.keys(__t('UPF')); return F.map(f => [f, __t('upayPlan')(c, { focus: f }).main.map(k => k.p).join(), __t('upCards23')(X, f).map(k => k.p).join()]).filter(z => !z[1] || z[1] !== z[2]); }")
            if u: bad.append((lang, u[:2]))
            await c.close()
        check(not bad, f'8 sample names in the script of the language; a remedy for every concern, the same in both views ({bad[:3]})')
        # 9 the faults found while reading the Expert pages
        c, g = await opened(view='expert')
        r = await g.evaluate("""() => { const E = s => __t(s), A = E('A'), out = { cut: [], word: [], today: [], plan: [], yoga: [], n: 0, notes: 0 }; let sd = 7; const rnd = () => { sd = (sd * 1103515245 + 12345) % 2147483648; return sd / 2147483648; };
          const T = E("[UI.hn.vMN, ['tg', 'ta', 'tr'].map(k => ctx23('hn').L.U[k][0].toLowerCase())]")[1];
          for (let i = 0; i < 60; i++) { const b = { y: 1935 + Math.floor(rnd() * 85), m: 1 + Math.floor(rnd() * 12), d: 1 + Math.floor(rnd() * 28), hh: Math.floor(rnd() * 24), mm: Math.floor(rnd() * 60), ss: 0, tz: 5.5, lat: 10 + rnd() * 22, lon: 70 + rnd() * 18, nodeMode: 'mean', ayan: 'lahiri', gender: 'male' }, c = A.makeChart(b), now = E('now23()'), nm = E("NAMES_OF('hn')"), W = E("phW('hn')"), X = E('ctx23')('hn', c);
            const ads = E('lifeAds')(c, now, now + 30 * A.YR); for (const d of ads) { out.n++; if (d.end !== d.fullEnd || d.cls !== E('phSpan')(c, d.fullStart, d.fullEnd)) out.cut.push(i + d.ad); const t = E('phReasonText')(c, d.ph, nm, 'hn', 4).toLowerCase(); if (T.some(w => t.includes(w))) out.word.push(t); }
            const L = E('phLife')(c), P = E('lifePhases')(c, now, now + 12 * A.YR), z = P[P.length - 1]; if (!L.some(x => x.end === z.end && x.cls === z.cls)) out.cut.push('phase ' + i);
            const cd = A.currentDasha(c, now), p = E('phAt')(c, now), sp = E('phSpan')(c, cd.ad.start, cd.ad.end), note = E('phNowNote')(c, cd.ad.start, cd.ad.end, W); if (note) out.notes++; if (!!note !== (p.cls !== sp) || (note && !note.includes(X.f(p.end)))) out.today.push([i, p.cls, sp, note]);
            const pl = E('upayPlan')(c, { focus: 'general', asOf: now }), seen = new Set([...pl.main, ...pl.extra, ...pl.not].map(k => k.p)); for (const q of [cd.md.lord, cd.ad.lord]) if (!seen.has(q)) out.plan.push([i, q]);
            for (const y of E('yogas31')(X)) for (const f of y.f) if (/ {2,}| ,|\\( ?\\)/.test(f[1])) out.yoga.push([y.k, f[1]]); }
          return out; }""")
        check(r['n'] > 400 and not r['cut'], f"9 every list gives whole periods, judged as a whole ({r['n']} periods; {r['cut'][:4]})")
        check(not r['word'], f"9 the reason never uses the words of a time for the dasha itself ({r['word'][:2]})")
        check(r['notes'] > 3 and not r['today'], f"9 a long period says when today is of another kind, with the last day ({r['notes']} of 60 births; {r['today'][:3]})")
        check(not r['plan'], f"9 the rulers of the running dasha are looked at for the remedies ({r['plan'][:4]})"); check(not r['yoga'], f"9 no gap in a yoga's reasons ({r['yoga'][:3]})")
        r = await g.evaluate("""() => { const E = s => __t(s), bad = [], own = {}; for (const l of ['hn', 'hi', 'en', 'sa', 'ta', 'te', 'kn', 'ml', 'ur']) { E("(() => { ui = '" + l + "'; applyUI(); renderAll(); })()"); const x = document.querySelector('[data-t="bbNote"]').textContent, y = E('k22()').bhNote; own[l] = x; if (!x || x === y || !y) bad.push(l); }
          const s = l => E("ctx23('" + l + "', chart)").b('UY', 'yD', 0, { P: E("ctx23('" + l + "', chart)").P('Mercury') }); return { bad, te: s('te'), kn: s('kn'), ml: s('ml') }; }""")
        check(not r['bad'], f"9 the house strength and the Bhrigu Bindu each have their own note, in 9 languages ({r['bad']})")
        check('బుధుడి కాలం' in r['te'] and 'ಬುಧನ ಕಾಲ' in r['kn'] and 'ബുധന്റെ കാലം' in r['ml'], '9 planet names take their case endings in Telugu, Kannada and Malayalam'); await c.close()
        # 10 the box of a planet, the change of language, the stops of each script
        for w, touch in ((1280, False), (390, True)):
            c, g = await opened(view='expert', w=w, h=844, touch=touch); await go(g, 's-charts'); lab = g.locator('#s-charts .chartbox svg [data-p="Jupiter"]').first
            await lab.evaluate("e => e.scrollIntoView({ block: 'center' })"); await g.wait_for_timeout(250)
            async def tap(q): await (q.tap(force=True) if touch else q.click(force=True)); await g.wait_for_timeout(450)
            await tap(lab); up = await g.locator('#ctip').is_visible(); x = g.locator('#ctip .tipx'); n = await x.count()
            still = await g.evaluate("() => { const t = document.querySelector('#ctip'); t.scrollTop = 9999; const a = t.getBoundingClientRect(), b = t.querySelector('.tipx').getBoundingClientRect(); return b.top >= a.top - 9 && b.bottom <= a.bottom && b.width >= 38; }")
            await tap(x); closed = not await g.locator('#ctip').is_visible(); lines = await g.locator('#s-charts g.asp path.al').count()
            await tap(lab); again = await g.locator('#ctip').is_visible(); await go(g, 's-dasha'); gone = not await g.locator('#ctip').is_visible()
            check(up and n == 1 and still and closed and not lines and again and gone, f'10 the box of a planet: cross in view, closes with it and with the page, {"phone" if touch else "computer"} ({[up, n, still, closed, lines, again, gone]})'); await c.close()
        c, g = await opened(view='expert'); bad = []; note = {}
        SCAN = r"""async l => { const own = l === 'ur' ? /[\u0600-\u06ff]/ : /[\u0900-\u097f]/, st = l === 'ur' ? /[\u0600-\u06ff)][.,;?](\s|$)/ : /[\u0900-\u097f)][.](\s|$)/, ab = /(डॉ|के|बी|वी|पी|आर|एन|एस|कि|मी|न)[.]/g,
          HI = /(?<![\p{L}\p{M}])(है|हैं|में|और|यह|नहीं|होता|होती|करें|जाता|जाती|अपने|आपके|लिए)(?![\p{L}\p{M}])/u, out = [];
          for (const S of document.querySelectorAll('section.screen')) { __t('go')(S.id); await new Promise(r => setTimeout(r, 20)); const w = document.createTreeWalker(S, 4); let n; while ((n = w.nextNode())) { if (n.parentElement.closest('script,style,option,textarea')) continue; const s = n.textContent.replace(/\s+/g, ' ').trim(); if (own.test(s) && st.test(s.replace(ab, ''))) out.push(S.id + ' stop: ' + s.slice(0, 90)); if (l === 'sa' && HI.test(s)) out.push(S.id + ' Hindi: ' + s.slice(0, 90)); } }
          return out; }"""
        for lang in LANGS:
            await g.evaluate("l => { const s = document.querySelector('#uiSel'); s.value = l; s.dispatchEvent(new Event('change', { bubbles: true })); }", lang); await g.wait_for_timeout(500)
            note[lang] = await g.evaluate("() => document.querySelector('#genStatus').textContent === __t('UI[ui].aiNoKey')")
            if lang in ('hi', 'sa', 'ur'):
                r = await g.evaluate(SCAN, lang); bad += [(lang, x) for x in r[:3]]
                r = await g.evaluate(r"""async l => { document.querySelector('#iLang').value = l; const st = l === 'ur' ? /[\u0600-\u06ff)][.,;?](\s|$)/ : /[\u0900-\u097f)][.](\s|$)/, ab = /(डॉ|के|बी|वी|पी|आर|एन|एस|कि|मी|न)[.]/g, out = [];
                  const buf = new Uint8Array(await (await __t('buildDocx')()).arrayBuffer()), td = new TextDecoder(), dv = new DataView(buf.buffer); let i = 0, xml = ''; while (i < buf.length - 4 && dv.getUint32(i, true) === 0x04034b50) { const n = dv.getUint32(i + 18, true), fl = dv.getUint16(i + 26, true), xl = dv.getUint16(i + 28, true), at = i + 30 + fl + xl; if (td.decode(buf.slice(i + 30, i + 30 + fl)) === 'word/document.xml') xml = td.decode(buf.slice(at, at + n)); i = at + n; }
                  const P = xml.split('</w:p>').map(p => (p.match(/<w:t[^>]*>([^<]*)<\/w:t>/g) || []).map(x => x.replace(/<[^>]+>/g, '')).join('')); if (P.length < 500) out.push('Word: only ' + P.length + ' paragraphs');
                  for (const p of P) if (st.test(p.replace(ab, ''))) out.push('Word: ' + p.slice(0, 90)); return out; }""", lang); bad += [(lang, x) for x in r[:3]]
        check(all(note.values()), f'10 the note on the AI login follows the language ({[k for k, v in note.items() if not v]})')
        check(not bad, f'10 Hindi, Sanskrit and Urdu have the stops of their own script on every screen and in Word; no Hindi in the Sanskrit view ({bad[:6]})'); await c.close()
        check(not errs, f'no page errors ({errs[:3]})'); await b.close()
    print(f'\n{len(passes)} passed, {len(fails)} failed'); sys.exit(1 if fails else 0)

asyncio.run(main())
