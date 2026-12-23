"""2.2.0 app lock and password-protected backups, checked in a real browser (Chromium through Playwright; BROWSER=firefox or
webkit for the others). Profiles are made-up people.

  1  Turning the lock on: storage keeps only the sealed box (no name, date or place in plain text), other settings stay
  2  Opening the app: the lock screen; a wrong password is refused; the right one brings back the kundlis and the open one
  3  A kundli saved while unlocked is sealed too and is there after the next unlock; a locked app never overwrites the box
  4  Two tabs: a kundli saved in one appears in the other
  5  Changing the password: the old one stops working, the new one works; turning the lock off puts the plain list back
  6  A protected backup file holds no plain text, a wrong password is refused, the right one restores every kundli
  7  Forgot the password: the locked kundlis can be removed and the app starts fresh
Run:  python tests/lock_220_browser_test.py
"""
import asyncio, json, os, re, sys, tempfile
from playwright.async_api import async_playwright

ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails, passes = [], []
def check(ok, msg):
    (passes if ok else fails).append(msg); print(('ok   ' if ok else 'FAIL ') + msg)

def test_page():
    html = open(os.path.join(ROOT, os.environ.get('APP', 'index.html')), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}'), 'app block end not found'
    js = js.replace("s.viewMode === 'expert' || (!s.viewMode && s.homeMode === 'pro')", "s.viewMode !== 'saral'")   # this file reads the full technical screens (Expert view)
    hook = "\nwindow.__t = { get profiles() { return profiles; }, get curId() { return curId; }, get chart() { return chart; }, fn(n) { try { return eval(n); } catch (e) { return undefined; } } };\n"
    js = js[:-1] + hook + '}'
    d = tempfile.mkdtemp(prefix='kundli-220lock-'); f = os.path.join(d, 'index.html')
    open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):])
    return 'file://' + f

DELHI = dict(place='Delhi', lat=28.61, lon=77.21, tz=5.5, zone='Asia/Kolkata', node='mean', ayan='lahiri', rise='visible')
def person(pid, name, gender, date, time='12:00', **kw):
    p = dict(DELHI); p.update(kw); p.update(id=pid, name=name, gender=gender, date=date, time=time); return p
PEOPLE = [person('pAa', 'Zorawar Testname', 'male', '1984-02-11', '05:40', place='Ludhiana', lat=30.9, lon=75.85),
          person('pBb', 'Quillara Fakename', 'female', '1993-09-27', '21:15', place='Indore', lat=22.72, lon=75.86)]
PW, PW2 = 'kesar-7781', 'neem-tree-42'

async def new_ctx(b):
    ctx = await b.new_context(viewport={'width': 1200, 'height': 900}, timezone_id='Asia/Kolkata', accept_downloads=True)
    await ctx.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body='{"results":[]}'))
    return ctx

async def page(ctx, dialogs='accept'):
    pg = await ctx.new_page(); pg.errs = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    pg.on('dialog', lambda d: asyncio.ensure_future(d.accept() if dialogs == 'accept' else d.dismiss()))
    await pg.goto(PAGE); await pg.wait_for_timeout(600)
    return pg

raw = lambda pg: pg.evaluate("() => localStorage.getItem('kundli-maker-v1') || ''")
names = lambda pg: pg.evaluate("() => __t.profiles.map(p => p.name)")

async def submit_pw(pg, pw, pw2=None, wait=2500):
    await pg.fill('.pwov #pw1', pw)
    if pw2 is not None: await pg.fill('.pwov #pw2', pw2)
    await pg.evaluate("() => document.querySelector('.pwov').dataset.old = '1'")
    await pg.click('.pwov #pwOk')
    for _ in range(wait // 100):
        await pg.wait_for_timeout(100)
        # 'closed' also when the dialog was replaced by the next one (changing the password asks twice)
        st = await pg.evaluate("() => { const o = document.querySelector('.pwov[data-old]'); return o ? (o.querySelector('#pwErr').textContent || '') : 'closed'; }")
        if st: return st
    return 'timeout'

async def privacy(pg):
    await pg.evaluate("() => __t.fn('go')('s-privacy')"); await pg.wait_for_timeout(300)

async def main():
    global PAGE
    PAGE = test_page()
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get('BROWSER', 'chromium')).launch()
        ctx = await new_ctx(b); pg = await page(ctx)
        await pg.evaluate("s => localStorage.setItem('kundli-maker-v1', JSON.stringify(s))", {'profiles': PEOPLE, 'curId': 'pBb', 'ui': 'en', 'chartStyle': 'south'})
        await pg.reload(); await pg.wait_for_timeout(700)
        check(await names(pg) == ['Zorawar Testname', 'Quillara Fakename'], 'two made-up kundlis saved in plain storage to start with')

        # 1 turning it on
        await privacy(pg)
        check(await pg.is_visible('#lockCard [data-lk=on]'), '1 the Privacy screen offers the app lock')
        await pg.click('#lockCard [data-lk=on]'); await pg.wait_for_timeout(200)
        st = await submit_pw(pg, 'abc', 'abc'); check('6' in st, f'1 a password under 6 characters is refused ({st!r})')
        st = await submit_pw(pg, PW, PW + 'x'); check('not the same' in st, f'1 two different passwords are refused ({st!r})')
        st = await submit_pw(pg, PW, PW); check(st == 'closed', f'1 the lock turns on ({st!r})')
        r = await raw(pg); s = json.loads(r)
        check('lock' in s and 'profiles' not in s, '1 storage holds the sealed box and no list')
        check(not any(w in r for w in ['Zorawar', 'Quillara', 'Ludhiana', 'Indore', '1984-02-11', '1993-09-27']), '1 no name, place or birth date is left in plain text')
        check(s.get('chartStyle') == 'south' and s.get('ui') == 'en' and s.get('curId') == 'pBb', '1 the other settings are kept as they were')
        check(s['lock'].get('alg') == 'AES-GCM' and s['lock'].get('kdf') == 'PBKDF2-SHA256' and s['lock'].get('iter', 0) >= 300000, '1 AES-GCM with a PBKDF2-SHA256 key of 300,000+ rounds')

        # 2 opening the app
        await pg.reload(); await pg.wait_for_timeout(700)
        check(await pg.is_visible('.pwov.gate'), '2 the app opens on the lock screen')
        check(await names(pg) == [], '2 no kundli is in the app before the password')
        check(await pg.evaluate("() => getComputedStyle(document.querySelector('main')).visibility") == 'hidden', '2 the app behind the lock screen is hidden')
        st = await submit_pw(pg, 'wrong-pass'); check('Wrong password' in st, f'2 a wrong password is refused ({st!r})')
        check(json.loads(await raw(pg)).get('lock', {}).get('data') == s['lock']['data'], '2 the box is untouched by a wrong password and by opening locked')
        st = await submit_pw(pg, PW); check(st == 'closed', f'2 the right password opens it ({st!r})')
        check(await names(pg) == ['Zorawar Testname', 'Quillara Fakename'], '2 both kundlis are back')
        check(await pg.evaluate("() => __t.curId") == 'pBb' and await pg.evaluate("() => __t.chart && __t.chart.input && __t.chart.input.name") == 'Quillara Fakename', '2 the kundli that was open is open again')

        # 3 a kundli saved while unlocked
        await pg.evaluate("() => __t.fn('newKundli')()"); await pg.wait_for_timeout(200)
        await pg.fill('#iName', 'Xandrik Madeup'); await pg.fill('#iDate', '2001-12-01'); await pg.fill('#iTime', '06:06')
        await pg.fill('#iLat', '19.07'); await pg.fill('#iLon', '72.88'); await pg.fill('#iTz', '5.5'); await pg.click('#f button[type=submit]'); await pg.wait_for_timeout(900)
        r = await raw(pg); check('Xandrik' not in r and 'profiles' not in json.loads(r), '3 a kundli saved while unlocked is sealed too')
        await pg.reload(); await pg.wait_for_timeout(700)
        check(await names(pg) == [], '3 locked again after reopening')
        await pg.evaluate("() => { const s = __t.fn('store').get(); __t.fn('store').set({ ...s, ui: 'en', profiles: [] }); }")
        check(json.loads(await raw(pg)).get('lock', {}).get('data') is not None and 'profiles' not in json.loads(await raw(pg)), '3 a save while locked cannot replace the sealed kundlis')
        st = await submit_pw(pg, PW); check(st == 'closed' and len(await names(pg)) == 3 and 'Xandrik Madeup' in await names(pg), f'3 all three kundlis after unlocking ({await names(pg)})')

        # 4 two tabs
        pg2 = await page(ctx); st = await submit_pw(pg2, PW)
        await pg2.evaluate("() => __t.fn('newKundli')()"); await pg2.wait_for_timeout(200)
        await pg2.fill('#iName', 'Wenlock Pretend'); await pg2.fill('#iDate', '1977-04-04'); await pg2.fill('#iTime', '04:04')
        await pg2.fill('#iLat', '13.08'); await pg2.fill('#iLon', '80.27'); await pg2.fill('#iTz', '5.5'); await pg2.click('#f button[type=submit]'); await pg2.wait_for_timeout(1200)
        # a tab in the background may get the news only when it is looked at again (WebKit holds its work until then)
        await pg.bring_to_front(); await pg.wait_for_timeout(300)
        # coming back to a tab: WebKit here sends no storage event between tabs opened from files, and a headless page never hides,
        # so the return is signalled the way a browser does when the tab is looked at again
        await pg.evaluate("() => window.dispatchEvent(new Event('focus'))"); await pg.wait_for_timeout(800)
        check('Wenlock Pretend' in await names(pg), f'4 a kundli saved in the other tab appears here ({await names(pg)})')
        await pg2.close()
        # 4b another tab's sealed list that this tab never heard about (no storage event at all) is kept by this tab's next save
        n = await pg.evaluate("""async () => { const L = __t.fn('LOCK'), raw = JSON.parse(localStorage.getItem('kundli-maker-v1'));
            const theirs = JSON.parse(await __t.fn('openWith')(L.key, raw.lock));
            theirs.push({ id: 'pSilent', name: 'Silent Tabname', gender: 'male', date: '1966-06-06', time: '06:06', place: 'Delhi', lat: 28.61, lon: 77.21, tz: 5.5, zone: 'Asia/Kolkata', node: 'mean', ayan: 'lahiri', rise: 'visible' });
            raw.lock = await __t.fn('sealWith')(L.key, JSON.stringify(theirs), L.meta);
            localStorage.setItem('kundli-maker-v1', JSON.stringify(raw)); return theirs.length; }""")
        await pg.evaluate("() => __t.fn('newKundli')()"); await pg.wait_for_timeout(200)
        await pg.fill('#iName', 'Ortho Madeup'); await pg.fill('#iDate', '1981-08-18'); await pg.fill('#iTime', '18:18')
        await pg.fill('#iLat', '19.07'); await pg.fill('#iLon', '72.88'); await pg.fill('#iTz', '5.5'); await pg.click('#f button[type=submit]'); await pg.wait_for_timeout(1500)
        boxed = await pg.evaluate("""async () => { const L = __t.fn('LOCK'), raw = JSON.parse(localStorage.getItem('kundli-maker-v1'));
            return JSON.parse(await __t.fn('openWith')(L.key, raw.lock)).map(p => p.name); }""")
        check('Silent Tabname' in boxed and 'Ortho Madeup' in boxed and 'Wenlock Pretend' in boxed and len(boxed) == n + 1, f'4b a save here keeps a list sealed by another tab that sent no event ({boxed})')
        # back to the four of the next part
        await pg.evaluate("""async () => { const del = ['Silent Tabname', 'Ortho Madeup']; for (const nm of del) { const p = __t.profiles.find(x => x.name === nm); if (p) { __t.fn('profiles').splice(__t.fn('profiles').indexOf(p), 1); } } __t.fn('saveProfiles')(); await new Promise(r => setTimeout(r, 600)); }""")

        # 5 changing the password, turning it off
        await privacy(pg)
        await pg.click('#lockCard [data-lk=change]'); await pg.wait_for_timeout(200)
        st = await submit_pw(pg, 'nope-nope'); check('Wrong password' in st, '5 changing needs the current password')
        st = await submit_pw(pg, PW); check(st == 'closed', '5 current password accepted')
        await pg.wait_for_timeout(200); st = await submit_pw(pg, PW2, PW2); check(st == 'closed', '5 new password set')
        await pg.reload(); await pg.wait_for_timeout(700)
        st = await submit_pw(pg, PW); check('Wrong password' in st, '5 the old password no longer opens it')
        st = await submit_pw(pg, PW2); check(st == 'closed' and len(await names(pg)) == 4, '5 the new password opens all four kundlis')
        await privacy(pg); await pg.click('#lockCard [data-lk=off]'); await pg.wait_for_timeout(200)
        st = await submit_pw(pg, PW2); check(st == 'closed', '5 turned off with the password')
        s = json.loads(await raw(pg)); check('lock' not in s and [x['name'] for x in s.get('profiles', [])] == await names(pg) and len(s['profiles']) == 4, '5 the plain list is back in storage, all four')
        await pg.reload(); await pg.wait_for_timeout(700)
        check(not await pg.is_visible('.pwov') and len(await names(pg)) == 4, '5 no lock screen after turning it off')

        # 6 protected backup
        await pg.evaluate("() => __t.fn('go')('s-new')"); await pg.wait_for_timeout(300)
        await pg.check('#bkPw')
        async with pg.expect_download() as dl:
            await pg.click('#bBkSave'); await pg.wait_for_timeout(300)
            st = await submit_pw(pg, PW, PW)
        path = str(await (await dl.value).path()); body = open(path, encoding='utf-8').read(); bj = json.loads(body)
        check(bj.get('app') == 'kundli-report-maker-backup' and 'enc' in bj and 'profiles' not in bj, '6 the protected file is the sealed box')
        check(not any(w in body for w in ['Zorawar', 'Quillara', 'Xandrik', 'Wenlock', '1984-02-11']), '6 no name or birth date in plain text in the file')
        check((await dl.value).suggested_filename.endswith('(protected).json'), f'6 the file name says it is protected ({(await dl.value).suggested_filename})')
        ctx2 = await new_ctx(b); pg3 = await page(ctx2)
        await pg3.evaluate("() => localStorage.setItem('kundli-maker-v1', JSON.stringify({ ui: 'en' }))"); await pg3.reload(); await pg3.wait_for_timeout(600)
        await pg3.evaluate("() => __t.fn('go')('s-new')"); await pg3.wait_for_timeout(300)
        await pg3.set_input_files('#bkFile', path); await pg3.wait_for_timeout(400)
        st = await submit_pw(pg3, 'not-it'); check('Wrong password' in st, '6 a wrong backup password is refused')
        st = await submit_pw(pg3, PW); await pg3.wait_for_timeout(300)
        check(sorted(await names(pg3)) == sorted(await names(pg)), f'6 the right password restores every kundli ({len(await names(pg3))})')
        # a tampered file is refused
        bj['enc']['data'] = bj['enc']['data'][:-8] + ('AAAAAAA=' if not bj['enc']['data'].endswith('AAAAAAA=') else 'BBBBBBB=')
        tp = path + '.bad.json'; open(tp, 'w').write(json.dumps(bj))
        await pg3.evaluate("() => localStorage.setItem('kundli-maker-v1', JSON.stringify({ ui: 'en' }))"); await pg3.reload(); await pg3.wait_for_timeout(600)
        await pg3.evaluate("() => __t.fn('go')('s-new')"); await pg3.set_input_files('#bkFile', tp); await pg3.wait_for_timeout(300)
        st = await submit_pw(pg3, PW); check('Wrong password' in st and await names(pg3) == [], '6 a changed (tampered) file is refused, nothing restored')
        await pg3.keyboard.press('Escape'); await ctx2.close()

        # 7 forgot the password
        await privacy(pg); await pg.click('#lockCard [data-lk=on]'); await pg.wait_for_timeout(200); await submit_pw(pg, PW, PW)
        await pg.reload(); await pg.wait_for_timeout(700)
        await pg.click('#lkForgot'); await pg.wait_for_timeout(900)
        s = json.loads(await raw(pg) or '{}')
        check('lock' not in s and not await pg.is_visible('.pwov') and await names(pg) == [], '7 forgot: the locked kundlis are removed and the app starts fresh')

        for x in (pg, pg3):
            check(not x.errs, f'no page errors ({x.errs[:2]})')
        await b.close()
    print(f'\n{len(passes)} passed, {len(fails)} failed')
    sys.exit(1 if fails else 0)

asyncio.run(main())
