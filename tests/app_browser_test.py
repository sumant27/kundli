"""Touch and data checks in a real browser (Chromium through Playwright), on a phone screen and a desktop screen:
a tap on a planet or a house shows its box and the red drishti arrows (and keeps them), the chart style buttons work,
the Khagol-Bhugol screen fills all four tabs (with the city table of an eclipse), and a backup file of saved kundlis
comes back complete in a fresh browser.
Run:  pip install playwright && python -m playwright install chromium && python tests/app_browser_test.py
"""
import asyncio, json, os, re, sys, tempfile
from playwright.async_api import async_playwright

ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []
def check(ok, msg):
    if not ok: fails.append(msg); print('FAIL', msg)

def test_page():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}'), 'app block end not found'
    js = js.replace("s.viewMode === 'expert' || (!s.viewMode && s.homeMode === 'pro')", "s.viewMode !== 'saral'")   # this file reads the full technical screens (Expert view)
    js = js[:-1] + '\nwindow.__t = { get profiles() { return profiles; }, go, t };\n}'
    d = tempfile.mkdtemp(prefix='kundli-test-'); f = os.path.join(d, 'index.html')
    open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):])
    return 'file://' + f

async def new_ctx(b, **kw):
    ctx = await b.new_context(**kw)
    await ctx.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body='{"results":[]}'))
    return ctx

async def make_chart(pg, name, date, time, touch):
    tap = pg.tap if touch else pg.click
    await tap('#bNewTop'); await pg.wait_for_timeout(80)
    await pg.fill('#iName', name); await pg.fill('#iDate', date); await pg.fill('#iTime', time)
    await pg.type('#iPlace', 'Delhi', delay=5); await pg.wait_for_timeout(150); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(100)
    await tap('#f button[type=submit]'); await pg.wait_for_timeout(400)

async def main():
    page = test_page()
    async with async_playwright() as p:
        # BROWSER=firefox or webkit runs the same checks in those engines (the Tests workflow does both)
        kind = os.environ.get('BROWSER', 'chromium'); b = await getattr(p, kind).launch()
        phone = dict(p.devices['iPhone 13' if kind == 'webkit' else 'Pixel 7'])
        if kind == 'firefox': phone.pop('is_mobile', None)
        for label, kw, touch in [('phone', phone, True), ('desktop', {'viewport': {'width': 1366, 'height': 900}}, False)]:
            ctx = await new_ctx(b, **kw); errs = []
            pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(page); await pg.wait_for_timeout(800)
            await make_chart(pg, 'Touch', '1990-05-10', '10:30', touch)
            svg = pg.locator('.screen:not([hidden]) .chartbox svg').first
            lab = svg.locator('[data-p="Saturn"]').first; await lab.evaluate("e => e.scrollIntoView({ block: 'center' })"); await pg.wait_for_timeout(200)
            # force: WebKit reports the house shape under a label as the hit element; the app then picks the planet within
            # 9 px (nearPlanet), which is what this checks. A tap without force would be refused by the test tool itself.
            await (lab.tap(force=True) if touch else lab.click(force=True)); await pg.wait_for_timeout(700)
            if not touch: await pg.mouse.move(3, 3); await pg.wait_for_timeout(400)
            check(await svg.locator('g.asp path.al').count() >= 3 and await pg.locator('#ctip').is_visible(), f'{label}: planet box and drishti arrows stay after a {"tap" if touch else "click"}')
            # the pointer left a label twice just before the tap (seen once in 40 runs of WebKit): no forgotten timer may close the new box
            await lab.evaluate("""async e => { document.querySelector('#s-home h2').click(); const out = () => e.dispatchEvent(new PointerEvent('pointerout', { bubbles: true, pointerType: 'mouse' }));
              out(); await new Promise(r => setTimeout(r, 30)); out(); await new Promise(r => setTimeout(r, 30)); e.dispatchEvent(new MouseEvent('click', { bubbles: true })); }"""); await pg.wait_for_timeout(350)
            check(await svg.locator('g.asp path.al').count() >= 3 and await pg.locator('#ctip').is_visible(), f'{label}: no forgotten timer closes the planet box')
            hz = svg.locator('.hz').nth(3); await (hz.tap(force=True) if touch else hz.click(force=True)); await pg.wait_for_timeout(500)
            check(await pg.locator('#ctip').is_visible(), f'{label}: house box after a tap')
            await pg.evaluate("__t.go('s-charts')"); await pg.wait_for_timeout(300)
            for st in ['south', 'east', 'north']:
                btn = pg.locator(f'button[data-style="{st}"]:visible').first
                await (btn.tap() if touch else btn.click()); await pg.wait_for_timeout(250)
                check(await pg.locator('.screen:not([hidden]) .chartbox svg').first.get_attribute('data-style') == st, f'{label}: chart style {st}')
            await pg.evaluate("__t.go('s-khagol')"); await pg.wait_for_timeout(300)
            for tab in 'gsdb':
                btn = pg.locator(f'#khTabs button[data-kh="{tab}"]'); await (btn.tap() if touch else btn.click()); await pg.wait_for_timeout(300)
                check(len(await pg.inner_text('#khOut')) > 400, f'{label}: khagol tab {tab} is filled')
            await pg.locator('#khTabs button[data-kh="g"]').click(); await pg.wait_for_timeout(300)
            await pg.locator('details.khe').nth(1).locator('summary').first.click(); await pg.wait_for_timeout(200)
            await pg.locator('details.khe').nth(1).locator('details.khcity summary').click(); await pg.wait_for_timeout(800)
            check(await pg.locator('details.khe').nth(1).locator('details.khcity tbody tr').count() >= 15, f'{label}: eclipse city table')
            # the page's own width (a phone browser reports a larger innerWidth when something is wider than the screen)
            check(await pg.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"), f'{label}: khagol fits the screen')
            check(not errs, f'{label}: page errors {errs[:2]}')
            await ctx.close()
        # Varga and Lal Kitab: the heading, introduction, picker and panels follow the chosen chart, in every language
        ctx = await new_ctx(b, viewport={'width': 1280, 'height': 900}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(page); await pg.wait_for_timeout(700); await make_chart(pg, 'Varga', '1988-08-08', '08:08', False)
        for lang in await pg.evaluate("[...document.querySelectorAll('#uiSel option')].map(o => o.value)"):
            await pg.select_option('#uiSel', lang); await pg.wait_for_timeout(150)
            want = await pg.evaluate("({ lk: __t.t('lalkitabName'), v: __t.t('vargaTitle'), lkN: __t.t('lkScreenNote'), vN: __t.t('vargaNote') })")
            for sel, isLk in [('lk', True), ('9', False), ('chalit', False), ('lk', True), ('1', False)]:
                await pg.evaluate("__t.go('s-vargas')"); await pg.select_option('#iVarga', sel); await pg.wait_for_timeout(120)
                st = await pg.evaluate("({ h: document.querySelector('#vargaH2').textContent, i: document.querySelector('#vargaIntro').textContent, all: document.querySelector('#vargaAll').hidden, lkd: document.querySelector('#lkdBox').hidden, v: document.querySelector('#iVarga').value })")
                ok = st['h'] == (want['lk'] if isLk else want['v']) and st['i'] == (want['lkN'] if isLk else want['vN']) and st['all'] == isLk and st['lkd'] == (not isLk) and st['v'] == sel
                if not ok: check(False, f'varga view {lang} {sel}: {st}')
            await pg.evaluate("__t.go('lk')"); await pg.wait_for_timeout(120)
            check(await pg.evaluate("document.querySelector('#iVarga').value === 'lk' && !document.querySelector('#s-vargas').hidden"), f'{lang}: the Lal Kitab menu opens the Lal Kitab view')
            await pg.evaluate("__t.go('s-vargas')"); await pg.wait_for_timeout(120)
            check(await pg.evaluate("document.querySelector('#iVarga').value === '9'"), f'{lang}: the Varga menu after Lal Kitab shows D9 again')
        print('varga and Lal Kitab views checked in', len(await pg.evaluate("[...document.querySelectorAll('#uiSel option')]")), 'languages')
        check(not errs, f'varga views: page errors {errs[:2]}')
        await ctx.close()
        # backup: two kundlis with an event go into a file and come back in a new browser
        ctx = await new_ctx(b, accept_downloads=True); pg = await ctx.new_page()
        await pg.goto(page); await pg.wait_for_timeout(700)
        await make_chart(pg, 'Alpha', '1980-01-02', '05:06', False); await make_chart(pg, 'Beta', '1999-09-09', '21:15', False)
        await pg.evaluate("__t.go('s-events')"); await pg.fill('#evDate', '2010-06-01'); await pg.click('#evForm button[type=submit]'); await pg.wait_for_timeout(150)
        await pg.evaluate("__t.go('s-home')")
        async with pg.expect_download() as dl:
            await pg.evaluate("document.querySelector('#bBkSave').click()")
        path = os.path.join(tempfile.mkdtemp(), 'backup.json'); await (await dl.value).save_as(path)
        data = json.load(open(path))
        check(data.get('app') == 'kundli-report-maker-backup' and len(data['profiles']) == 2, 'backup file holds both kundlis')
        ctx2 = await new_ctx(b); pg2 = await ctx2.new_page()
        await pg2.goto(page); await pg2.wait_for_timeout(700)
        await pg2.set_input_files('#bkFile', path); await pg2.wait_for_timeout(400)
        got = await pg2.evaluate("__t.profiles.map(p => p.name + ':' + (p.events || []).length).sort()")
        check(got == ['Alpha:0', 'Beta:1'], f'restore brings back kundlis and events: {got}')
        await pg2.set_input_files('#bkFile', path); await pg2.wait_for_timeout(300)
        check(await pg2.evaluate("__t.profiles.length") == 2, 'restoring twice adds nothing twice')
        await b.close()
    print('App browser checks:', 'FAILED ' + str(len(fails)) if fails else 'all passed')
    sys.exit(1 if fails else 0)

asyncio.run(main())
