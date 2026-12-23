"""Privacy controls and births beyond the polar circles, checked in a real browser (Chromium through Playwright).

  - the Privacy screen fills in every language, and the footer link opens it
  - an AI key saved "only for this session" sits in sessionStorage, never in localStorage; switching the option back
    moves it to localStorage
  - "Delete all data on this device" asks first, and then removes every saved kundli, setting and key
  - births in polar day or night (Tromso, Svalbard, Alert, McMurdo, latitude 89.9) make a chart, show the polar note,
    and every screen opens with no page error and no NaN / undefined in its text
Run:  pip install playwright && python -m playwright install chromium && python tests/privacy_polar_browser_test.py
"""
import asyncio, os, re, sys, tempfile
from playwright.async_api import async_playwright

ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []
def check(ok, msg):
    if not ok: fails.append(msg); print('FAIL', msg)
    else: print('ok  ', msg)

def test_page():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}'), 'app block end not found'
    js = js.replace("s.viewMode === 'expert' || (!s.viewMode && s.homeMode === 'pro')", "s.viewMode !== 'saral'")   # this file reads the full technical screens (Expert view)
    js = js[:-1] + '\nwindow.__t = { go, get chart() { return chart; }, get profiles() { return profiles; }, aiSet, aiGet, aiSetSession, AI_STORE };\n}'
    d = tempfile.mkdtemp(prefix='kundli-test-'); f = os.path.join(d, 'index.html')
    open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):])
    return 'file://' + f

POLAR = [('Tromso day', '1990-06-21', '12:00', 69.6496, 18.9560, 2, 'day'), ('Tromso night', '1990-12-21', '12:00', 69.6496, 18.9560, 1, 'night'),
         ('Svalbard', '2001-05-10', '03:30', 78.2232, 15.6267, 2, 'day'), ('Alert', '1985-01-05', '22:10', 82.5018, -62.3481, -5, 'night'),
         ('McMurdo', '1999-12-25', '09:00', -77.8460, 166.6760, 13, 'day'), ('Near the pole', '2005-03-01', '06:00', 89.9, 0, 0, 'night'),
         ('Delhi', '1985-03-14', '06:20', 28.6139, 77.209, 5.5, None)]
BAD = re.compile(r'\bNaN\b|undefined|Infinity|\[object')

async def make_chart(pg, name, date, time, lat, lon, tz):
    await pg.click('#bNewTop'); await pg.wait_for_timeout(80)
    await pg.fill('#iName', name); await pg.fill('#iDate', date); await pg.fill('#iTime', time)
    await pg.evaluate("document.querySelectorAll('#f details').forEach(d => d.open = true)")
    await pg.fill('#iPlace', name); await pg.fill('#iLat', str(lat)); await pg.fill('#iLon', str(lon)); await pg.fill('#iTz', str(tz))
    await pg.click('#f button[type=submit]'); await pg.wait_for_timeout(600)

async def main():
    page = test_page()
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 412, 'height': 900})
        await ctx.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body='{"results":[]}'))
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(page); await pg.wait_for_timeout(800)

        # privacy screen in every language, opened from the footer
        await pg.click('#lPrivacy'); await pg.wait_for_timeout(200)
        check(await pg.is_visible('#s-privacy'), 'the footer link opens the Privacy screen')
        for lang in ['hn', 'hi', 'en', 'sa', 'ta', 'te', 'kn', 'ml', 'ur']:
            await pg.select_option('#uiSel', lang); await pg.wait_for_timeout(200)
            txt = await pg.inner_text('#pvOut')
            check(len(txt) > 900 and not BAD.search(txt) and await pg.locator('#pvOut h3').count() == 10, f'Privacy screen in {lang}')
        await pg.select_option('#uiSel', 'hn'); await pg.wait_for_timeout(150)

        # AI key kept only for the session
        r = await pg.evaluate("""(() => { const T = __t, k = { p: 'openrouter', key: 'sk-test-only', model: 'x' };
          T.aiSetSession(true); T.aiSet(k);
          const a = [sessionStorage.getItem(T.AI_STORE) !== null, localStorage.getItem(T.AI_STORE) === null, !!T.aiGet()];
          T.aiSetSession(false);
          const b = [sessionStorage.getItem(T.AI_STORE) === null, localStorage.getItem(T.AI_STORE) !== null, !!T.aiGet()];
          T.aiSet(null); return [...a, ...b, T.aiGet() === null]; })()""")
        check(all(r), f'session-only key stays out of localStorage and moves back when switched off {r}')

        # polar births
        screens = await pg.eval_on_selector_all('section.screen', 'els => els.map(e => e.id)')
        for name, date, time, lat, lon, tz, want in POLAR:
            await make_chart(pg, name, date, time, lat, lon, tz)
            polar = await pg.evaluate('__t.chart && __t.chart.polar')
            check(await pg.evaluate('!!__t.chart && __t.chart.input.lat') == lat and polar == want, f'{name} ({lat}): chart made, polar = {polar}')
            if want: check(len(await pg.evaluate("(document.querySelector('#panchang .polar') || {}).textContent || ''")) > 60, f'{name}: polar note shown')
            bad = []
            for sid in screens:
                if sid == 's-new': continue
                await pg.evaluate(f"__t.go('{sid}')"); await pg.wait_for_timeout(60)
                m = BAD.search(await pg.inner_text(f'#{sid}'))
                if m: bad.append(sid)
            check(not bad, f'{name}: all {len(screens) - 1} screens open clean ' + ', '.join(bad))

        # delete everything: dismissing the question keeps the data, accepting removes it
        n0 = await pg.evaluate('__t.profiles.length')
        await pg.evaluate("__t.go('s-new')"); await pg.wait_for_timeout(150)
        pg.once('dialog', lambda d: asyncio.ensure_future(d.dismiss()))
        await pg.click('#bDelAll'); await pg.wait_for_timeout(300)
        check(await pg.evaluate('__t.profiles.length') == n0 and n0 >= 7, f'nothing deleted when the question is dismissed ({n0} kundlis)')
        pg.once('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await pg.click('#bDelAll'); await pg.wait_for_timeout(1800)
        left = await pg.evaluate("Object.keys(localStorage).filter(k => /^kundli/i.test(k))")
        check(not left and await pg.evaluate('__t.profiles.length') == 0, f'all data deleted after yes (left: {left})')
        check(not errs, 'no page errors: ' + '; '.join(errs[:3]))
        await b.close()
    print(f"\n{len(fails)} failed" if fails else '\nall passed')
    sys.exit(1 if fails else 0)

asyncio.run(main())
