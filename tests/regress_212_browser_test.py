"""Checks for the faults found in 2.1.1 (by an outside audit and by our own), in a real browser (Chromium through Playwright).
Each check is written so that it fails on 2.1.1 and passes on 2.1.2: run it with KUNDLI_ROOT pointing at an older copy of the
app to see the old faults. Profiles are made-up people.

  1  Milan: the saved-list score and the full milan use the same roles (one person 'other', the other male)
  2  Milan: opening the partner as the main kundli clears the old milan; a kundli is never matched with itself
  3  Milan: Manglik shows its cancellation, as on the Dosh page; the partner's chart uses this kundli's ayanamsa
  4  AI report and question: opening another kundli drops a late reply of the previous one
  5  Panchang, month calendar and ephemeris use the offset of the chosen day (New York, winter birth, July day)
  6  Saved kundlis: a restore reports what was really kept; a full browser storage changes nothing and says so
  7  Remedy choices no longer reset the language
  8  A birth-time trial (rectification) stays with its own kundli
  9  True Rahu-Ketu show their real motion; degrees round with the carry (12°59'59.8" -> 13°00'00")
 10  Muhurta windows keep one set of factors and end inside the search
 11  A place name typed over a picked place does not keep the old place's coordinates
 12  KP prashna 'now' is the clock time of the chosen place
 13  The HTML download is in one language (the report language)
 14  Milan download (HTML) has both births, the koots, Manglik with reasons and the ten poruthams
Run:  python tests/regress_212_browser_test.py
"""
import asyncio, json, os, re, sys, tempfile
from playwright.async_api import async_playwright

ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails, passes = [], []
def check(ok, msg):
    (passes if ok else fails).append(msg); print(('ok   ' if ok else 'FAIL ') + msg)

def test_page():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}'), 'app block end not found'
    js = js.replace("s.viewMode === 'expert' || (!s.viewMode && s.homeMode === 'pro')", "s.viewMode !== 'saral'")   # this file reads the full technical screens (Expert view)
    hook = """
window.__t = { get profiles() { return profiles; }, get curId() { return curId; }, get chart() { return chart; }, get lastMilan() { return lastMilan; },
  get report() { return report; }, go, t, A, compute, openProfile, setProvider(f) { sampleFn = f; }, fn(n) { try { return eval(n); } catch (e) { return undefined; } } };
"""
    js = js[:-1] + hook + '}'
    d = tempfile.mkdtemp(prefix='kundli-212-'); f = os.path.join(d, 'index.html')
    open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):])
    return 'file://' + f

DELHI = dict(place='Delhi', lat=28.61, lon=77.21, tz=5.5, zone='Asia/Kolkata', node='mean', ayan='lahiri', rise='visible')
NY = dict(place='New York', lat=40.71, lon=-74.0, tz=-5, zone='America/New_York', node='mean', ayan='lahiri', rise='visible')
def person(pid, name, gender, date, time='12:00', **kw):
    p = dict(DELHI); p.update(kw); p.update(id=pid, name=name, gender=gender, date=date, time=time); return p
A = person('A', 'Asha', 'other', '1990-01-01')
B = person('B', 'Bharat', 'male', '1990-01-13')
GIRL = person('G', 'Gauri', 'female', '1990-01-05')
BOY = person('K', 'Kabir', 'male', '1990-01-14')

async def new_page(b, tz='Asia/Kolkata', store=None):
    ctx = await b.new_context(viewport={'width': 1280, 'height': 900}, timezone_id=tz, accept_downloads=True)
    await ctx.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body='{"results":[]}'))
    pg = await ctx.new_page(); pg.errs = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    await pg.goto(PAGE); await pg.wait_for_timeout(500)
    if store is not None:
        await pg.evaluate("s => { localStorage.setItem('kundli-maker-v1', JSON.stringify(s)); }", store)
        await pg.reload(); await pg.wait_for_timeout(700)
    return ctx, pg

async def new_kundli(pg):
    # newKundli() puts the cursor in the name box 60 ms later; a field typed into before then can get its text
    # in the name box instead (seen once on CI), so wait that out first
    await pg.evaluate("__t.fn('newKundli')()"); await pg.wait_for_timeout(150)

async def text(pg, sel):
    return await pg.evaluate("s => { const e = document.querySelector(s); return e ? e.textContent : ''; }", sel)

async def set_lang(pg, l):
    await pg.evaluate("l => { const s = document.querySelector('#iLang'); s.value = l; s.dispatchEvent(new Event('change')); }", l)

async def milan_with(pg, pid):
    await pg.evaluate("__t.go('s-milan')")
    await pg.select_option('#pSaved', pid); await pg.wait_for_timeout(100)
    await pg.click('#fm button[type=submit]'); await pg.wait_for_timeout(300)

async def main():
    global PAGE
    PAGE = test_page()
    async with async_playwright() as p:
        # BROWSER=firefox or webkit runs the same checks in those engines (the Tests workflow does both)
        b = await getattr(p, os.environ.get('BROWSER', 'chromium')).launch()
        errs = []

        # 1, 2: roles, list and detail, self-match
        ctx, pg = await new_page(b, store={'profiles': [A, B], 'curId': 'A'})
        await pg.evaluate("__t.go('s-milan')"); await pg.click('#compGo'); await pg.wait_for_timeout(300)
        lst = await pg.evaluate("""() => { const b = document.querySelector('#compOut [data-comp="B"]'); return b ? b.closest('tr').querySelectorAll('td')[1].textContent : ''; }""")
        await pg.click('#compOut [data-comp="B"]'); await pg.wait_for_timeout(400)
        det = await pg.evaluate("() => { const s = document.querySelector('#milanOut .chip span'); return s ? s.textContent : ''; }")
        lv = re.match(r'[\d.]+', lst.strip()); check(bool(lv) and det.strip() == lv.group(0), f'1 milan: list {lst.strip()!r} and full milan {det!r} agree')
        await pg.evaluate("__t.openProfile('B')"); await pg.wait_for_timeout(400); await pg.evaluate("__t.go('s-milan')")
        out = (await text(pg, '#milanOut')).strip(); nm = await pg.input_value('#pName')
        check(out == '' and nm == '', f'2 milan: opening the partner as the main kundli clears the old milan (shown: {out[:40]!r}, partner box: {nm!r})')
        for sel, v in [('#pName', 'Bharat'), ('#pDate', '1990-01-13'), ('#pTime', '12:00'), ('#pLat', '28.61'), ('#pLon', '77.21'), ('#pTz', '5.5')]: await pg.fill(sel, v)
        await pg.click('#fm button[type=submit]'); await pg.wait_for_timeout(300)
        check((await text(pg, '#milanOut')).strip() == '' and (await text(pg, '#milanErr')).strip() != '', '2 milan: a kundli is not matched with itself')
        errs += pg.errs; await ctx.close()

        # 3: Manglik cancellation and the same ayanamsa for both
        ctx, pg = await new_page(b, store={'profiles': [GIRL, BOY], 'curId': 'G'})
        bh = await pg.evaluate("__t.t('doshBhang')")
        await pg.evaluate("__t.go('s-dosh')"); dosh = await text(pg, '#doshOut')
        await milan_with(pg, 'K'); mil = await text(pg, '#milanOut')
        check(bh in dosh and bh in mil, f'3 milan: Manglik cancellation shown as on the Dosh page ({bh!r} in dosh: {bh in dosh}, in milan: {bh in mil})')
        errs += pg.errs; await ctx.close()
        G2 = dict(GIRL, ayan='raman')
        ctx, pg = await new_page(b, store={'profiles': [G2, BOY], 'curId': 'G'})
        await milan_with(pg, 'K')
        ay = await pg.evaluate("() => { const m = __t.lastMilan; return m ? [m.boy.input.ayan, m.girl.input.ayan] : []; }")
        check(ay == ['raman', 'raman'], f'3 milan: the partner is read with this kundli\'s ayanamsa {ay}')
        errs += pg.errs; await ctx.close()

        # 4: AI report and question bound to their chart
        ctx, pg = await new_page(b, store={'profiles': [A, B], 'curId': 'A'})
        await pg.evaluate("""() => { __t.setProvider((prompt, o) => new Promise((res, rej) => { window.__pend = { res, rej, o }; })); }""")
        await pg.evaluate("__t.go('s-report')"); await pg.click('#bGen'); await pg.wait_for_timeout(200)
        await pg.evaluate("__t.openProfile('B')"); await pg.wait_for_timeout(300)
        await pg.evaluate("() => { const x = window.__pend; if (x) { try { x.o.onText({ text: 'OLD PERSON TEXT' }); } catch (e) {} x.res({ text: 'OLD PERSON TEXT' }); } }"); await pg.wait_for_timeout(400)
        rep = await text(pg, '#reportOut'); keys = await pg.evaluate("() => Object.keys(__t.report).filter(k => k !== 'lang')")
        check('OLD PERSON' not in rep and not keys, f'4 AI: a late report reply of the previous kundli is dropped (keys saved: {keys})')
        await pg.evaluate("__t.go('s-qa')"); await pg.fill('#iAsk', 'Career?'); await pg.click('#bAsk'); await pg.wait_for_timeout(200)
        await pg.evaluate("__t.openProfile('A')"); await pg.wait_for_timeout(300)
        await pg.evaluate("() => { const x = window.__pend; if (x) { try { x.o.onText({ text: 'OLD ANSWER' }); } catch (e) {} x.res({ text: 'OLD ANSWER' }); } }"); await pg.wait_for_timeout(300)
        check('OLD ANSWER' not in await text(pg, '#askOut'), '4 AI: a late answer to the previous kundli\'s question is dropped')
        errs += pg.errs; await ctx.close()

        # 5: day offsets (New York, born in winter; a July day)
        ctx, pg = await new_page(b, store={'profiles': [person('N', 'Nora', 'female', '1990-01-15', **NY)], 'curId': 'N'})
        await pg.evaluate("__t.go('s-today')"); await pg.fill('#iDay', '2026-07-01'); await pg.dispatch_event('#iDay', 'change'); await pg.wait_for_timeout(300)
        day, place = await text(pg, '#dayOut'), await text(pg, '#dayPlace')
        # 05:28:40 and 20:31:05 (the method of the US weather service gives the same to a second); from 3.1.1 to the nearest minute, as the panchangs print it
        check('05:29 / 20:31' in day and 'UTC-4' in place, f'5 panchang: sunrise/sunset in summer time ({re.search(r"\d\d:\d\d / \d\d:\d\d", day).group(0) if re.search(r"\d\d:\d\d / \d\d:\d\d", day) else "?"}, {place.split("(")[-1]})')
        await pg.evaluate("__t.go('s-cal')"); await pg.evaluate("([q, v]) => { const e = document.querySelector(q); e.value = v; e.dispatchEvent(new Event('change', { bubbles: true })); }", ['#calMonth', '2026-07']); await pg.wait_for_timeout(400)
        cal1 = await pg.evaluate("() => { const c = [...document.querySelectorAll('#calOut .calc')].find(x => (x.querySelector('.cd') || {}).textContent === '1'); return c ? c.textContent : ''; }")
        check('05:29' in cal1, f'5 calendar: 1 July sunrise in summer time ({re.findall(r"\d\d:\d\d", cal1)})')
        await pg.evaluate("__t.go('s-eph')"); await pg.evaluate("([q, v]) => { const e = document.querySelector(q); e.value = v; e.dispatchEvent(new Event('change', { bubbles: true })); }", ['#ephMonth', '2026-03']); await pg.wait_for_timeout(400)
        cap = await pg.evaluate("() => { const c = document.querySelector('#ephT caption'); return c ? c.textContent : ''; }")
        check('UTC-5:00' in cap and 'UTC-4:00' in cap, f'5 ephemeris: a month with the clock change shows both offsets ({cap[:60]!r})')
        errs += pg.errs; await ctx.close()

        # 6: saving and restoring
        many = [person(f'P{i}', f'P{i}', 'male', '1980-05-%02d' % (1 + i % 28)) for i in range(299)]
        ctx, pg = await new_page(b, store={'profiles': many, 'curId': 'P0'})
        bk = {'app': 'kundli-report-maker-backup', 'v': 1, 'profiles': [dict(A, id='R1'), dict(B, id='R2')]}
        f = os.path.join(tempfile.mkdtemp(), 'b.json'); open(f, 'w').write(json.dumps(bk))
        await pg.set_input_files('#bkFile', f); await pg.wait_for_timeout(600)
        toast = await text(pg, '#toast'); await pg.reload(); await pg.wait_for_timeout(700)
        n = await pg.evaluate("() => __t.profiles.length")
        check(n == 301 and '2' in toast, f'6 restore: 299 + 2 restored = {n} kept after reload (message {toast!r})')
        before = await pg.evaluate("() => JSON.stringify(__t.profiles.map(p => p.id))")
        await pg.evaluate("() => { const o = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) { if (k === 'kundli-maker-v1') throw new DOMException('full', 'QuotaExceededError'); return o.call(this, k, v); }; }")
        await new_kundli(pg); await pg.fill('#iName', 'Quota'); await pg.fill('#iDate', '1991-03-04'); await pg.fill('#iTime', '10:10')
        await pg.fill('#iLat', '28.61'); await pg.fill('#iLon', '77.21'); await pg.fill('#iTz', '5.5'); await pg.click('#f button[type=submit]'); await pg.wait_for_timeout(400)
        after = await pg.evaluate("() => JSON.stringify(__t.profiles.map(p => p.id))"); err = await text(pg, '#formErr')
        check(after == before and err.strip() != '', f'6 save: a full browser storage leaves the list as it was and says so ({err[:50]!r})')
        errs += pg.errs; await ctx.close()

        # 7: remedy choices and the language
        ctx, pg = await new_page(b, store={'profiles': [A], 'curId': 'A'})
        await pg.select_option('#uiSel', 'hi'); await pg.wait_for_timeout(300)
        await pg.evaluate("__t.go('s-upay')"); await pg.wait_for_timeout(300)
        await pg.select_option('#upayBox select.upfocus', 'career'); await pg.wait_for_timeout(300)
        await pg.reload(); await pg.wait_for_timeout(700)
        check(await pg.input_value('#uiSel') == 'hi', f'7 remedies: the language stays Hindi after choosing a focus ({await pg.input_value("#uiSel")})')
        errs += pg.errs; await ctx.close()

        # 8: birth-time trial
        ctx, pg = await new_page(b, store={'profiles': [A, B], 'curId': 'A'})
        await pg.evaluate("__t.go('s-events')"); await pg.click('[data-rc="5"]'); await pg.wait_for_timeout(300)
        t1 = await text(pg, '#rcTime')
        await pg.evaluate("__t.openProfile('B')"); await pg.wait_for_timeout(300); await pg.evaluate("__t.go('s-events')"); await pg.wait_for_timeout(300)
        t2 = await text(pg, '#rcTime'); hidden = await pg.evaluate("() => document.querySelector('#rcApply').hidden")
        check('+5' in t1 and '+5' not in t2 and hidden, f'8 rectification: the +5 min trial of one kundli is not carried to the next ({t2[-30:]!r})')
        errs += pg.errs; await ctx.close()

        # 9: true nodes and rounding
        ctx, pg = await new_page(b, store={'profiles': [dict(A, node='true')], 'curId': 'A'})
        r = await pg.evaluate("() => [__t.chart.planets.Rahu.retro, __t.chart.planets.Ketu.retro]")
        row = await pg.evaluate("() => { const r = [...document.querySelectorAll('#homeGrah tr')].find(x => x.querySelector('.pc-Rahu')); return r ? r.querySelectorAll('td')[4].textContent : ''; }")
        always = await pg.evaluate("__t.t('nodeVk')")
        check(r == [False, False] and row != always, f'9 true node: moving forwards on 1 Jan 1990 is shown as such (retro {r}, table {row!r})')
        dms = await pg.evaluate("() => __t.fn('dmsStr')(12 + 59 / 60 + 59.8 / 3600)")
        check(dms == "13°00'00\"", f'9 degrees: 12°59\'59.8" is shown as {dms}')
        errs += pg.errs; await ctx.close()

        # 10: muhurta windows
        ctx, pg = await new_page(b, store={'profiles': [A], 'curId': 'A'})
        mh = await pg.evaluate("""() => { const A = __t.A, s = A.localToJd(2026, 7, 1, 0, 0, 0, 5.5), e = s + 2 - 1 / 1440, r = A.muhurtaScan({ startJd: s, endJd: e, lat: 28.61, lon: 77.21, tz: 5.5, stepMin: 10 });
          return { n: r.length, past: r.filter(w => w.end > e + 1e-9).length, lag: r.filter(w => A.sgn(A.ascSidAt(w.end - 1 / 1440, 28.61, 77.21)) !== w.lag).length }; }""")
        check(mh['n'] > 20 and mh['past'] == 0 and mh['lag'] == 0, f'10 muhurta: {mh["n"]} windows, {mh["past"]} past the end, {mh["lag"]} change lagna inside')
        errs += pg.errs; await ctx.close()

        # 11: place typed over a picked place
        ctx, pg = await new_page(b, store={'profiles': [A], 'curId': 'A'})
        n0 = await pg.evaluate("() => __t.profiles.length")
        await new_kundli(pg); await pg.fill('#iName', 'Place'); await pg.fill('#iDate', '1992-02-02'); await pg.fill('#iTime', '08:00')
        await pg.type('#iPlace', 'Delhi', delay=5); await pg.wait_for_timeout(200); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(100)
        await pg.fill('#iPlace', 'Zqxwv'); await pg.click('#f button[type=submit]'); await pg.wait_for_timeout(300)
        n1 = await pg.evaluate("() => __t.profiles.length"); err = await text(pg, '#formErr')
        check(n1 == n0 and err.strip() != '', f'11 place: a new name typed over a picked place is not saved with the old coordinates ({err[:50]!r})')
        errs += pg.errs; await ctx.close()

        # 12: KP prashna now
        ctx, pg = await new_page(b, store={'profiles': [A], 'curId': 'A'})
        await pg.evaluate("__t.go('s-prashna')"); await pg.fill('#kpqPlace', ''); await pg.type('#kpqPlace', 'New York', delay=5); await pg.wait_for_timeout(200); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(100)
        await pg.click('#kpqNowBtn'); v = await pg.input_value('#kpqWhen')
        ny = await pg.evaluate("() => { const p = {}; for (const x of new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hourCycle: 'h23', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' }).formatToParts(new Date())) p[x.type] = x.value; return `${p.year}-${p.month}-${p.day}T${p.hour}:${p.minute}`; }")
        check(v[:13] == ny[:13], f'12 KP prashna: now = New York clock time ({v} vs {ny})')
        errs += pg.errs; await ctx.close()

        # 13: one language in the HTML download
        ctx, pg = await new_page(b, store={'profiles': [GIRL], 'curId': 'G'})
        await pg.select_option('#uiSel', 'hi'); await pg.wait_for_timeout(300); await set_lang(pg, 'en')
        res = await pg.evaluate("""() => { const h = __t.fn('buildHtml')(), en = __t.fn('UI').en, hi = __t.fn('UI').hi; const tb = h.slice(h.indexOf('<table'), h.indexOf('</table>', h.indexOf('<table') + 10) + 2000);
          return { lang: /<html[^>]*lang="en"/.test(h), enLord: h.includes('>' + en.lord + '<'), hiLord: h.includes('>' + hi.lord + '<'), hiDisc: h.includes(hi.disclaimer) }; }""")
        check(res['lang'] and res['enLord'] and not res['hiLord'] and not res['hiDisc'], f'13 HTML download: report language only {res}')
        errs += pg.errs; await ctx.close()

        # 14: milan download
        ctx, pg = await new_page(b, store={'profiles': [GIRL, BOY], 'curId': 'G'})
        await set_lang(pg, 'en'); await milan_with(pg, 'K')
        try:
            async with pg.expect_download(timeout=5000) as d:
                await pg.click('#milanOut [data-mexp="html"]')
            dl = await d.value; html = open(await dl.path(), encoding='utf-8').read()
            ok = all(x in html for x in ['5 Jan 1990', '14 Jan 1990', 'Rajju', 'Vedha', 'Nadi']) and html.count('<li>') >= 2
        except Exception as e:
            ok, html = False, str(e)[:80]
        check(ok, '14 milan download: both births, koots, Manglik and the ten poruthams in the HTML')
        errs += pg.errs; await ctx.close()

        check(not errs, f'no page errors {errs[:3]}')
        await b.close()
    print(f'\n{len(passes)} passed, {len(fails)} failed')
    sys.exit(1 if fails else 0)

asyncio.run(main())
