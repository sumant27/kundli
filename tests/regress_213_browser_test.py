"""Faults found in 2.1.2, checked in a real browser (Chromium through Playwright; BROWSER=firefox or webkit for the others).
Each check fails on 2.1.2 and passes on 2.1.3: run it with KUNDLI_ROOT pointing at an older copy of the app to see the old
faults. Profiles are made-up people.

  1  Birth-time trial (rectification): +5 min is +5 min (2.1.2 showed and saved +4 in most cases)
  2  Seconds of a birth time (a box of their own): entered, kept, used, shown and filled back; for the partner too; a backup
     with 85 seconds is refused; a time without seconds stays HH:MM
  3  Two tabs of the app: a kundli saved in one tab is not wiped out by a save in the other (with and without the
     browser's 'storage' event), and one deleted there is not brought back
  4  The saved-list Milan with 300 kundlis takes seconds, not half a minute
Run:  python tests/regress_213_browser_test.py
"""
import asyncio, json, os, re, sys, tempfile, time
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
  go, t, A, compute, openProfile, fn(n) { try { return eval(n); } catch (e) { return undefined; } } };
"""
    js = js[:-1] + hook + '}'
    d = tempfile.mkdtemp(prefix='kundli-213-'); f = os.path.join(d, 'index.html')
    open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):])
    return 'file://' + f

DELHI = dict(place='Delhi', lat=28.61, lon=77.21, tz=5.5, zone='Asia/Kolkata', node='mean', ayan='lahiri', rise='visible')
def person(pid, name, gender, date, time='12:00', **kw):
    p = dict(DELHI); p.update(kw); p.update(id=pid, name=name, gender=gender, date=date, time=time); return p

async def new_page(ctx, store=None):
    pg = await ctx.new_page(); pg.errs = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
    await pg.goto(PAGE); await pg.wait_for_timeout(500)
    if store is not None:
        await pg.evaluate("s => { localStorage.setItem('kundli-maker-v1', JSON.stringify(s)); }", store)
        await pg.reload(); await pg.wait_for_timeout(700)
    return pg

async def new_ctx(b):
    ctx = await b.new_context(viewport={'width': 1280, 'height': 900}, timezone_id='Asia/Kolkata', accept_downloads=True)
    await ctx.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body='{"results":[]}'))
    return ctx

async def set_time(pg, tsel, ssel, hhmm, ss=''):
    # the seconds have their own box (2.1.3); an older app has none, so its time box gets them (and refuses them)
    if await pg.evaluate("s => !!document.querySelector(s)", ssel):
        await pg.fill(tsel, hhmm); await pg.fill(ssel, ss)
    else:
        await pg.evaluate("([s, v]) => { const e = document.querySelector(s); e.value = v; e.dispatchEvent(new Event('change', { bubbles: true })); }", [tsel, hhmm + (':' + ss if ss else '')])

async def new_kundli(pg):
    # newKundli() puts the cursor in the name box 60 ms later; a field typed into before then can get its text
    # in the name box instead (seen once on CI), so wait that out first
    await pg.evaluate("__t.fn('newKundli')()"); await pg.wait_for_timeout(150)

async def text(pg, sel):
    return await pg.evaluate("s => { const e = document.querySelector(s); return e ? e.textContent : ''; }", sel)

async def main():
    global PAGE
    PAGE = test_page()
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get('BROWSER', 'chromium')).launch()
        errs = []

        # 1: birth-time trial, born at midnight
        ctx = await new_ctx(b); pg = await new_page(ctx, store={'profiles': [person('R', 'Rita', 'female', '1990-03-03', '00:00')], 'curId': 'R'})
        await pg.evaluate("__t.go('s-events')"); await pg.click('[data-rc="5"]'); await pg.wait_for_timeout(300)
        t5 = await text(pg, '#rcTime')
        await pg.click('#rcApply'); await pg.wait_for_timeout(500)
        saved = await pg.evaluate("() => __t.profiles.find(p => p.id === 'R').time")
        check('00:05' in t5 and saved == '00:05', f'1 rectification: +5 min from 00:00 shows 00:05 and saves it (shown {t5.split(",")[-1].strip()!r}, saved {saved!r})')
        await pg.click('[data-rc="-10"]'); await pg.wait_for_timeout(300); tm = await text(pg, '#rcTime')
        check('23:55' in tm and ' 2 ' in tm, f'1 rectification: -10 min from 00:05 is 23:55 the day before ({tm.split(":", 1)[-1].strip()!r})')
        errs += pg.errs; await ctx.close()

        # 2: seconds
        ctx = await new_ctx(b); pg = await new_page(ctx, store={'profiles': [person('A', 'Asha', 'female', '1990-01-01')], 'curId': 'A'})
        await new_kundli(pg); await pg.fill('#iName', 'Sec'); await pg.fill('#iDate', '1991-03-04'); await set_time(pg, '#iTime', '#iSec', '10:30', '45')
        await pg.fill('#iLat', '28.61'); await pg.fill('#iLon', '77.21'); await pg.fill('#iTz', '5.5'); await pg.click('#f button[type=submit]'); await pg.wait_for_timeout(500)
        st = await pg.evaluate("() => { const p = __t.profiles.find(x => x.name === 'Sec'); return [p ? p.time : null, __t.chart && __t.chart.input.ss, __t.chart && __t.chart.input.name]; }")
        # the same kundli opened again for editing shows its seconds in the seconds box
        back = await pg.evaluate("() => { const p = __t.profiles.find(x => x.name === 'Sec'); if (!p) return null; __t.fn('fillForm')(p); const s = document.querySelector('#iSec'); return [document.querySelector('#iTime').value, s ? s.value : null]; }")
        check(back == ['10:30', '45'], f'2 seconds: opening the kundli to edit fills time and seconds ({back})')
        await pg.evaluate("__t.go('s-sheet')"); await pg.wait_for_timeout(400); sheet = await text(pg, '#s-sheet')
        check(st == ['10:30:45', 45, 'Sec'] and '10:30:45' in sheet, f'2 seconds: 10:30:45 kept ({st}) and shown on the full sheet ({"10:30:45" in sheet})')
        jd0 = await pg.evaluate("() => __t.chart.jd")
        await new_kundli(pg); await pg.fill('#iName', 'Sec0'); await pg.fill('#iDate', '1991-03-04'); await set_time(pg, '#iTime', '#iSec', '10:30', '')
        await pg.fill('#iLat', '28.61'); await pg.fill('#iLon', '77.21'); await pg.fill('#iTz', '5.5'); await pg.click('#f button[type=submit]'); await pg.wait_for_timeout(500)
        jd1, t0 = await pg.evaluate("() => { const p = __t.profiles.find(x => x.name === 'Sec0'); return [__t.chart.jd, p ? p.time : null]; }")
        check(abs((jd0 - jd1) * 86400 - 45) < 0.01 and t0 == '10:30', f'2 seconds: the chart moves by 45 s ({(jd0 - jd1) * 86400:.3f} s); a time without seconds stays {t0!r}')
        await new_kundli(pg); await pg.fill('#iName', 'BadSec'); await pg.fill('#iDate', '1991-03-04'); await set_time(pg, '#iTime', '#iSec', '10:30', '75')
        await pg.fill('#iLat', '28.61'); await pg.fill('#iLon', '77.21'); await pg.fill('#iTz', '5.5'); await pg.click('#f button[type=submit]'); await pg.wait_for_timeout(400)
        bad = await pg.evaluate("() => __t.profiles.some(x => x.name === 'BadSec')")
        check(not bad, f'2 seconds: 75 seconds are refused (saved: {bad})')
        await pg.evaluate("__t.go('s-milan')")
        for sel, v in [('#pName', 'Partner'), ('#pDate', '1992-06-07'), ('#pLat', '19.07'), ('#pLon', '72.88'), ('#pTz', '5.5')]: await pg.fill(sel, v)
        await set_time(pg, '#pTime', '#pSec', '06:15', '30')
        await pg.click('#fm button[type=submit]'); await pg.wait_for_timeout(400)
        pss = await pg.evaluate("() => { const m = __t.lastMilan; if (!m) return null; const c = m.boy.input.name === 'Partner' ? m.boy : m.girl; return c.input.ss; }")
        check(pss == 30, f'2 seconds: the partner\'s 06:15:30 reaches the milan chart (seconds {pss})')
        bk = {'app': 'kundli-report-maker-backup', 'v': 1, 'profiles': [person('BAD', 'Bad', 'male', '1980-01-01', '12:34:85'), person('OK2', 'Ok', 'male', '1980-01-02', '12:34:56')]}
        f = os.path.join(tempfile.mkdtemp(), 'b.json'); open(f, 'w').write(json.dumps(bk))
        await pg.set_input_files('#bkFile', f); await pg.wait_for_timeout(700)
        ids = await pg.evaluate("() => __t.profiles.map(p => p.id)")
        check('BAD' not in ids and 'OK2' in ids, f'2 seconds: a backup with 12:34:85 is refused, 12:34:56 restored (BAD: {"BAD" in ids}, OK2: {"OK2" in ids})')
        errs += pg.errs; await ctx.close()

        # 3: two tabs
        ctx = await new_ctx(b)
        X = person('X', 'Xena', 'female', '1985-05-05')
        a = await new_page(ctx, store={'profiles': [X], 'curId': 'X'}); bb = await new_page(ctx)
        await new_kundli(bb); await bb.fill('#iName', 'Yash'); await bb.fill('#iDate', '1987-07-07'); await bb.fill('#iTime', '07:07')
        await bb.fill('#iLat', '28.61'); await bb.fill('#iLon', '77.21'); await bb.fill('#iTz', '5.5'); await bb.click('#f button[type=submit]'); await bb.wait_for_timeout(500)
        await a.wait_for_timeout(300)
        await new_kundli(a); await a.fill('#iName', 'Zoya'); await a.fill('#iDate', '1989-09-09'); await a.fill('#iTime', '09:09')
        await a.fill('#iLat', '28.61'); await a.fill('#iLon', '77.21'); await a.fill('#iTz', '5.5'); await a.click('#f button[type=submit]'); await a.wait_for_timeout(500)
        names = await a.evaluate("() => (JSON.parse(localStorage.getItem('kundli-maker-v1')).profiles || []).map(p => p.name).sort()")
        check(names == ['Xena', 'Yash', 'Zoya'], f'3 two tabs: a kundli saved in one tab survives a save in the other (stored: {names})')
        listed = await a.evaluate("() => [...document.querySelectorAll('#profList b')].map(x => x.textContent).sort()")
        check(listed == ['Xena', 'Yash', 'Zoya'], f'3 two tabs: the other tab\'s kundli shows in this tab\'s list ({listed})')
        errs += a.errs + bb.errs; await ctx.close()
        # 3b: the same where the browser sends no 'storage' event to the other tab (WebKit was seen not to): a save still keeps
        # the other tab's new kundli, and a kundli the other tab deleted is not brought back
        ctx = await new_ctx(b)
        a = await new_page(ctx, store={'profiles': [X], 'curId': 'X'}); bb = await new_page(ctx)
        await a.evaluate("() => window.addEventListener('storage', e => e.stopImmediatePropagation(), true)")
        await new_kundli(bb); await bb.fill('#iName', 'Yash'); await bb.fill('#iDate', '1987-07-07'); await bb.fill('#iTime', '07:07')
        await bb.fill('#iLat', '28.61'); await bb.fill('#iLon', '77.21'); await bb.fill('#iTz', '5.5'); await bb.click('#f button[type=submit]'); await bb.wait_for_timeout(500)
        await new_kundli(a); await a.fill('#iName', 'Zoya'); await a.fill('#iDate', '1989-09-09'); await a.fill('#iTime', '09:09')
        await a.fill('#iLat', '28.61'); await a.fill('#iLon', '77.21'); await a.fill('#iTz', '5.5'); await a.click('#f button[type=submit]'); await a.wait_for_timeout(500)
        names = await a.evaluate("() => (JSON.parse(localStorage.getItem('kundli-maker-v1')).profiles || []).map(p => p.name).sort()")
        check(names == ['Xena', 'Yash', 'Zoya'], f'3 two tabs, no storage event: both new kundlis kept ({names})')
        await bb.reload(); await bb.wait_for_timeout(600)
        yid = await bb.evaluate("() => (__t.profiles.find(p => p.name === 'Yash') || {}).id")
        await bb.evaluate("id => { const s = JSON.parse(localStorage.getItem('kundli-maker-v1')); s.profiles = s.profiles.filter(p => p.id !== id); localStorage.setItem('kundli-maker-v1', JSON.stringify(s)); }", yid)
        await a.evaluate("() => { __t.fn('saveProfiles')(); }")
        names = await a.evaluate("() => (JSON.parse(localStorage.getItem('kundli-maker-v1')).profiles || []).map(p => p.name).sort()")
        check(names == ['Xena', 'Zoya'], f'3 two tabs, no storage event: a kundli deleted in the other tab stays deleted ({names})')
        errs += a.errs + bb.errs; await ctx.close()

        # 4: a long saved-list milan
        many = [person(f'M{i}', f'M{i}', 'male' if i % 2 else 'female', '%d-%02d-%02d' % (1960 + i % 40, 1 + i % 12, 1 + i % 28), '%02d:%02d' % (i % 24, (7 * i) % 60)) for i in range(300)]
        ctx = await new_ctx(b); pg = await new_page(ctx, store={'profiles': many, 'curId': 'M0'})
        await pg.evaluate("__t.go('s-milan')"); t0 = time.time(); await pg.click('#compGo')
        await pg.wait_for_function("() => document.querySelectorAll('#compOut tbody tr').length > 100", timeout=120000)
        dt = time.time() - t0; rows = await pg.evaluate("() => document.querySelectorAll('#compOut tbody tr').length")
        check(dt < 8 and rows == 150, f'4 milan list: 150 matches of 300 saved kundlis in {dt:.1f} s (limit 8 s)')
        errs += pg.errs; await ctx.close()

        check(not errs, f'no page errors {errs[:3]}')
        await b.close()
    print(f'{len(passes)} passed, {len(fails)} failed')
    sys.exit(1 if fails else 0)

asyncio.run(main())
