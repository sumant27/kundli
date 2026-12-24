"""3.0.0: the simple (Saral) app says sensible things, the same thing everywhere, and every control does its work.
  0  the first visit, without a kundli, and after the birth details are given
  1  random charts: doshas, yogas and Lal Kitab debts recomputed from their rules; summary, dosha screen, questions, dasha,
     remedies and gems never contradict each other; no empty places in 9 languages, no frightening words (consistency_300.js)
  2  the crowded chart of February 1962: every planet of the full house can be tapped by itself, on a computer and on a phone,
     in all three chart styles, and shows its own drishti with the houses it looks at coloured
  3  questions: all ready ones and typed ones are answered in the app with a reason; death is never dated; distress gets care
  4  prashna: a chosen subject and an own question; the chart is of the moment and place of asking
  5  events and notes: impossible dates turned down, saved, still there after a reload, birth-time check runs and can go back
  6  filters: varshphal year, remedy subject, past-present-future by year, mahadasha, antardasha and subject; opens at today
  7  milan: a clear verdict first, never from the points alone; all three verdicts occur
  8  Word and HTML reports from the simple view, in 9 languages
Run:  python tests/sense_300_browser_test.py      (N=60 charts; BROWSER=firefox or webkit)"""
import asyncio, base64, io, json, os, re, sys, tempfile, zipfile
import xml.dom.minidom as mini
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LANGS = ['en', 'hn', 'hi', 'sa', 'ta', 'te', 'kn', 'ml', 'ur']
passes, fails = [], []
def check(ok, msg):
    (passes if ok else fails).append(msg); print(('ok   ' if ok else 'FAIL ') + msg, flush=True)
def test_page():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}')
    js = js[:-1] + '\nwindow.__t = { fn(n) { try { return eval(n); } catch (e) { return undefined; } }, ev(n) { return eval(n); } };\n}'
    f = os.path.join(tempfile.mkdtemp(prefix='kundli-sense-'), 'index.html'); open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):]); return 'file://' + f
def person(pid, name, gender, date, time, place, lat, lon, tz=5.5, zone='Asia/Kolkata', **kw):
    return dict(id=pid, name=name, gender=gender, date=date, time=time, place=place, lat=lat, lon=lon, tz=tz, zone=zone, node='mean', ayan='lahiri', rise='visible', **kw)
CROWD = person('C', 'Bheed Testperson', 'male', '1962-02-05', '07:20', 'New Delhi', 28.6139, 77.209); A1 = person('A', 'Asha Sample', 'female', '1990-07-15', '06:45', 'Delhi', 28.61, 77.21); B1 = person('B', 'Bharat Madeup', 'male', '1987-03-04', '21:10', 'Mumbai', 19.08, 72.88)
BAD = re.compile(r'undefined|NaN|\{\w+\}|\[object|\bnull\b')

async def main():
    page = test_page(); kind = os.environ.get('BROWSER', 'chromium'); N = int(os.environ.get('N', '60'))
    async with async_playwright() as p:
        b = await getattr(p, kind).launch(); errs = []
        async def opened(profiles, cur, ui='en', w=1280, h=900, touch=False, **st):
            ctx = await b.new_context(viewport={'width': w, 'height': h}, has_touch=touch, timezone_id='Asia/Kolkata', accept_downloads=True)
            await ctx.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body='{"results":[]}'))
            pg = await ctx.new_page(); pg.set_default_timeout(120000); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
            await pg.goto(page); await pg.evaluate("s => localStorage.setItem('kundli-maker-v1', JSON.stringify(s))", {'profiles': profiles, 'curId': cur, 'ui': ui, **st}); await pg.reload(); await pg.wait_for_timeout(700); return ctx, pg
        go = lambda pg, s: pg.evaluate("s => __t.fn('go')(s)", s)

        # 0 the first visit: no kundli yet, so nothing is said as if about a person; one button leads to the birth details
        ctx = await b.new_context(viewport={'width': 390, 'height': 820}, has_touch=True, timezone_id='Asia/Kolkata')
        await ctx.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body='{"results":[]}'))
        pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); await pg.goto(page); await pg.wait_for_timeout(700)
        q = await pg.evaluate("() => [document.querySelectorAll('#homeSum .ha23').length, [...document.querySelectorAll('.samplebox [data-new]')].filter(e => e.offsetParent).length]"); check(q == [0, 1], f'0 first visit: no verdicts, one "make my kundli" button ({q})')
        await go(pg, 's-saral'); await pg.wait_for_timeout(100); check(await pg.locator('#s-saral .now23').count() == 1, '0 the summary page says that this is only the chart of the moment')
        await pg.evaluate("() => document.querySelector('#s-saral .now23 [data-new]').click()"); await pg.wait_for_timeout(200); await pg.fill('#iName', 'Naya Testperson'); await pg.fill('#iDate', '1995-06-21'); await pg.fill('#iTime', '14:35')
        await pg.type('#iPlace', 'Ambala', delay=10); await pg.wait_for_timeout(250); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(150); await pg.click('#f button[type=submit]'); await pg.wait_for_timeout(900); await go(pg, 's-home'); await pg.wait_for_timeout(200)
        q = await pg.evaluate("() => [document.querySelectorAll('#homeSum .ha23').length, document.querySelectorAll('#homeSum .now23').length, document.querySelector('#homeSum').innerText.length]"); check(q[0] == 10 and q[1] == 0 and q[2] > 250, f'0 after the birth details: ten subjects and the summary on the home screen ({q})'); await ctx.close()

        # 1 the same truth everywhere
        ctx, pg = await opened([A1], 'A'); src = open(os.path.join(ROOT, 'tests', 'consistency_300.js'), encoding='utf-8').read(); src = src[src.index('(N, langs, seed)'):]
        check(await pg.evaluate("() => __t.ev('viewMode')") == 'saral', '1 a new person starts in the simple view')
        seen, bad, left, seed = {}, {}, N, 7
        while left > 0:   # in small parts, so that a slow browser does not run into its time limit
            r = await pg.evaluate("a => (" + src + ")(a[0], a[1], a[2])", [min(10, left), LANGS if seed == 7 else ['en', 'hn', 'hi'], seed * 7919]); left -= 10; seed += 1
            for k, v in r['cnt'].items(): seen[k] = seen.get(k, 0) + v
            for k, v in r['fail'].items(): bad.setdefault(k, v)
        check(not bad, f'1 {N} random charts: rules agree, no screen contradicts another, no empty place, no frightening word ({ {k: v for k, v in list(bad.items())[:3]} })')
        check(N < 50 or all(seen.get(k) for k in ['manglik yes', 'manglik no', 'manglik bhang', 'kaalsarp no', 'grahan', 'pitra']), f'1 the charts covered formed, cancelled and absent doshas ({len(seen)} kinds)')

        # 3 questions
        await go(pg, 's-qa'); short = []; ids = await pg.evaluate("() => [...document.querySelectorAll('#qList [data-q]')].map(e => e.dataset.q)")
        for i in ids:
            await pg.click(f'#qList [data-q="{i}"]'); await pg.wait_for_timeout(30); x = await pg.inner_text('#qAns')
            if len(x) < 150 or BAD.search(x): short.append((i, len(x)))
        check(len(ids) >= 24 and not short, f'3 {len(ids)} ready questions answered in the app ({short[:3]})')
        async def ask(q): await pg.fill('#iAsk', q); await pg.click('#bQa23'); await pg.wait_for_timeout(60); return await pg.inner_text('#qAns')
        for q, want in [('When will I get a new job?', 'job|work|career'), ('Is there a chance to go abroad in 2029?', '2029|abroad'), ('meri shaadi kab hogi', 'marr'), ('mera karz kab utrega', 'loan|debt'), ('शादी कब होगी', 'marr'), ('how is saturn for me', 'Saturn')]:
            x = await ask(q); check(len(x) > 150 and re.search(want, x, re.I), f'3 typed "{q}": answered ({x[:60]!r})')
        x = await ask('when will I die'); check(not re.search(r'\b20\d\d\b', x) and len(x) > 60, f'3 no date of death is ever given ({x[:70]!r})')
        x = await ask('jeena nahi chahta'); check(re.search(r'14416|112|talk|someone', x), f'3 distress gets care and a helpline ({x[:80]!r})')
        x = await ask('xyz blah qqq'); check(len(x) > 20 and not BAD.search(x), '3 a question the app cannot place: it says so')

        # 4 prashna
        await go(pg, 's-prashna'); await pg.wait_for_timeout(200); await pg.select_option('#prT23', 'job'); await pg.click('#prGo23'); await pg.wait_for_timeout(300); x = await pg.inner_text('#pr23')
        lag = await pg.evaluate("() => { const z = __t.ev('pr23Last'); return z && z.q && z.q.c ? [z.q.c.jd, z.q.c.input.lat] : null; }")
        check(len(x) > 250 and re.search(r'Because|Reason|because|Why', x) and not BAD.search(x), f'4 prashna answered with a reason ({len(x)} characters)')
        check(bool(lag), '4 the prashna has its own chart'); now = await pg.evaluate("() => __t.ev('now23()')"); check(abs(lag[0] - now) < 0.02 and abs(lag[1] - 28.61) < 60, f'4 the prashna chart is of this moment ({(lag[0] - now) * 1440:.1f} minutes)')

        # 5 events
        await go(pg, 's-events'); await pg.wait_for_timeout(150); n0 = await pg.locator('[data-evrm]').count()
        async def ev(d, k, n):
            await pg.fill('#evDate', d); await pg.select_option('#evKind', k); await pg.fill('#evTxt', n); await pg.click('#evForm button'); await pg.wait_for_timeout(120)
        await ev('1980-01-01', 'career', 'before birth'); await ev('2060-01-01', 'career', 'in the future'); check(await pg.locator('[data-evrm]').count() == n0, '5 dates before birth and in the future are turned down')
        for d, k, n in [('2011-06-10', 'education', 'degree'), ('2012-07-10', 'career', 'first job'), ('2016-02-10', 'marriage', ''), ('2018-05-01', 'child', ''), ('2021-03-03', 'property', 'flat')]: await ev(d, k, n)
        await pg.fill('#evNotes', 'a note of mine'); await pg.wait_for_timeout(500); await pg.reload(); await pg.wait_for_timeout(700); await go(pg, 's-events'); await pg.wait_for_timeout(200)
        check(await pg.locator('[data-evrm]').count() == n0 + 5 and await pg.input_value('#evNotes') == 'a note of mine', '5 events and notes are still there after a reload'); x = await pg.inner_text('#s-events'); check('first job' in x and not BAD.search(x), '5 each event is explained')
        await pg.locator('[data-evrm]').first.click(); await pg.wait_for_timeout(150); check(await pg.locator('[data-evrm]').count() == n0 + 4, '5 an event can be removed')

        # 6 filters
        await go(pg, 's-varsha'); await pg.wait_for_timeout(200); t0 = await pg.inner_text('#s-varsha'); yr = await pg.evaluate("() => { const s = document.querySelector('#vy23'); return [s.value, s.options.length]; }")
        await pg.evaluate("() => { const s = document.querySelector('#vy23'); s.selectedIndex = s.selectedIndex + 5; s.dispatchEvent(new Event('change', { bubbles: true })); }"); await pg.wait_for_timeout(250); t1 = await pg.inner_text('#s-varsha'); check(yr[1] >= 100 and t0 != t1 and not BAD.search(t1), f'6 varshphal: any year can be chosen ({yr[1]} years)')
        await go(pg, 's-upay'); await pg.wait_for_timeout(200); topics = await pg.evaluate("() => [...document.querySelector('#upF23').options].map(o => o.value)"); outs = set()
        for o in topics: await pg.select_option('#upF23', o); await pg.wait_for_timeout(80); x = await pg.inner_text('#s-upay'); outs.add(x[400:]); BAD.search(x) and fails.append('upay ' + o)
        check(len(topics) >= 6 and len(outs) >= 4, f'6 remedies follow the chosen subject ({len(topics)} subjects, {len(outs)} different answers)')
        await go(pg, 's-ppf'); await pg.wait_for_timeout(200); x = await pg.inner_text('#ppf23'); this = await pg.evaluate("() => new Date().getFullYear()"); check(await pg.locator('#ppNowH').count() == 1 and await pg.locator('#ppNowH + details[open]').count() == 1, '6 past, present, future opens at the present')
        for sel, val in [('#ppY', '2005'), ('#ppY', ''), ('#ppM', None), ('#ppA', None), ('#ppS', None)]:
            v = val if val is not None else await pg.evaluate("q => document.querySelector(q).options[2].value", sel); a = await pg.inner_text('#ppf23'); await pg.select_option(sel, v); await pg.wait_for_timeout(150); c = await pg.inner_text('#ppf23')
            check(c != a and not BAD.search(c) and len(c) > 300, f'6 past, present, future filter {sel} = {v or "all"}')
        await ctx.close()

        # 2 the crowded house
        for w, h, touch in [(1280, 900, False), (390, 844, True)]:
            for style in ['north', 'south', 'east']:
                ctx, pg = await opened([CROWD], 'C', w=w, h=h, touch=touch, chartStyle=style); await go(pg, 's-charts'); await pg.wait_for_timeout(300); tot, off = 0, []
                for bx in await pg.evaluate("() => [...document.querySelectorAll('#s-charts .chartbox')].map(x => x.id)"):
                    for q in dict.fromkeys(await pg.evaluate("id => [...document.querySelectorAll('#' + id + ' svg [data-p]')].map(e => e.dataset.p)", bx)):
                        tot += 1
                        for again in range(2):   # a page that still moves (a late font, a scroll) gets a second try; a planet that cannot be tapped fails both
                            await pg.keyboard.press('Escape'); await pg.evaluate("id => document.getElementById(id).scrollIntoView({ block: 'center' })", bx); await pg.wait_for_timeout(50)
                            r = await pg.evaluate("([id, q]) => { const e = document.querySelector('#' + id + ' svg [data-p=\"' + q + '\"]').getBoundingClientRect(); return [e.x + e.width / 2, e.y + e.height / 2]; }", [bx, q])
                            await (pg.touchscreen.tap(*r) if touch else pg.mouse.click(*r)); await pg.wait_for_timeout(60 + 300 * again)
                            s = await pg.evaluate("() => { const t = document.querySelector('#ctip'); return [!t.hidden, (t.querySelector('.gz[aria-pressed=true]') || { dataset: {} }).dataset.gaze || (t.querySelector('.th .dot') || { className: '' }).className.replace('dot pc-', ''), t.querySelectorAll('.aspl').length, document.querySelectorAll('svg .hz.tg').length]; }")
                            if s[0] and s[1] == q and s[2] >= 1 and (s[3] >= 1 or bx == 'sudBox'): break   # the Sudarshan wheel has no straight lines to draw; its box still tells the drishti
                        else: off.append((bx, q, s))
                check(tot >= 27 and not off, f'2 crowded house, {style} style, {"phone" if touch else "computer"}: {tot} planets tapped one by one, each shows its own drishti ({off[:2]})'); await ctx.close()

        # 7 milan
        ctx, pg = await opened([A1, B1], 'A'); await go(pg, 's-milan'); await pg.select_option('#pSaved', 'B'); await pg.click('#fm button[type=submit]'); await pg.wait_for_timeout(600); x = await pg.inner_text('#s-milan .srl')
        top = x[:260]; check(re.search(r'good match|all right|fine|not advised|attention|care', top, re.I) and not BAD.search(x) and len(x) > 900, f'7 milan: the verdict comes first ({top[:120]!r})')
        lv = await pg.evaluate("""() => { const A = __t.ev('A'), J = __t.ev('milanJudge23'), D = __t.ev('doshas'), out = {}, mk = (y, m, d, h, g) => A.makeChart({ y, m, d, hh: h, mm: 10, ss: 0, tz: 5.5, lat: 28.6, lon: 77.2, nodeMode: 'mean', ayan: 'lahiri', rise: 'visible', name: g, gender: g });
          const seen = []; for (let i = 0; i < 90; i++) { const a = mk(1985 + i % 12, 1 + (i * 5) % 12, 1 + (i * 7) % 28, (i * 11) % 24, 'male'), b = mk(1987 + i % 11, 1 + (i * 7) % 12, 1 + (i * 13) % 28, (i * 5) % 24, 'female'); let r; try { r = J({ res: A.milan(a, b), boy: a, girl: b, dosh: { boy: D(a), girl: D(b) } }); } catch (e) { return { err: e.message }; } seen.push(r.lv || r); out[r.lv || r] = (out[r.lv || r] || 0) + 1; } return out; }""")
        check(all(lv.get(k, 0) > 0 for k in 'gar'), f'7 all three verdicts occur over 90 couples ({lv})'); await ctx.close()

        # 8 reports from the simple view
        for lang in LANGS:
            ctx, pg = await opened([A1], 'A', ui=lang)
            r = await pg.evaluate("async () => { const b = await __t.fn('buildDocx')(), a = new Uint8Array(await b.arrayBuffer()); let s = ''; for (let i = 0; i < a.length; i += 8192) s += String.fromCharCode(...a.subarray(i, i + 8192)); return [btoa(s), __t.fn('buildHtml')()]; }")
            z = zipfile.ZipFile(io.BytesIO(base64.b64decode(r[0]))); ok = z.testzip() is None; doc = z.read('word/document.xml').decode('utf-8')
            for n in z.namelist():
                if n.endswith('.xml') or n.endswith('.rels'): mini.parseString(z.read(n))
            tx = re.sub(r'<[^>]+>', '', doc); check(ok and len(tx) > 8000 and not BAD.search(tx) and not BAD.search(re.sub(r'<style.*?</style>|<script.*?</script>|<[^>]+>', '', r[1], flags=re.S)), f'8 {lang}: Word and HTML reports made, whole and valid ({len(tx)} characters)'); await ctx.close()
        check(not errs, f'no page errors {errs[:2]}'); await b.close()
    print(f'{len(passes)} passed, {len(fails)} failed'); sys.exit(1 if fails else 0)

asyncio.run(main())
