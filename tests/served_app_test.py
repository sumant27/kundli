"""Opens the app as a desktop app serves it (APP_URL, e.g. http://127.0.0.1:47811/) in a real browser and uses it: the right
version, every screen and text present, a kundli made from the form, a dozen screens filled from it, the kundli still saved
after the page is opened again, and no script errors. Used by the Windows and Mac workflows on the released app files.
Run: APP_URL=http://127.0.0.1:47811/ APP_VERSION=2.1.1 python tests/served_app_test.py"""
import asyncio, os, sys
from playwright.async_api import async_playwright

URL = os.environ['APP_URL']; WANT = os.environ.get('APP_VERSION', '')
SCREENS = ['s-charts', 's-planets', 's-vargas', 's-dasha', 's-av', 's-kp', 's-jaimini', 's-dosh', 's-varsha', 's-bala', 's-ppf', 's-upay', 's-phala', 's-khagol']
fails = []
def check(ok, msg):
    print(('ok   ' if ok else 'FAIL ') + msg)
    if not ok: fails.append(msg)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1366, 'height': 900})
        # no outside sites in a test: answer place searches and fonts with nothing
        await ctx.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body='{"results":[]}'))
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(1500)
        ver = (await pg.evaluate("(document.querySelector('footer.foot .muted') || {}).textContent || ''")).strip().lstrip('v')
        check(not WANT or ver == WANT, f'version {ver} (wanted {WANT or "any"})')
        n = await pg.evaluate("document.querySelectorAll('section.screen').length")
        filled = await pg.evaluate("[...document.querySelectorAll('[data-t]')].filter(e => e.textContent.trim()).length")
        check(n >= 30 and filled >= 150, f'{n} screens, {filled} texts filled in')
        await pg.click('#bNewTop'); await pg.wait_for_timeout(100)
        await pg.fill('#iName', 'Desktop test'); await pg.fill('#iDate', '1990-05-10'); await pg.fill('#iTime', '10:30')
        await pg.type('#iPlace', 'Delhi', delay=5); await pg.wait_for_timeout(200); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(150)
        await pg.click('#f button[type=submit]'); await pg.wait_for_timeout(800)
        check(await pg.locator('.screen:not([hidden]) .chartbox svg').count() > 0, 'kundli made from the form, chart drawn')
        for s in SCREENS:
            if not await pg.evaluate(f"!!document.querySelector('[data-go=\"{s}\"]')"): continue
            await pg.evaluate(f"document.querySelector('[data-go=\"{s}\"]').click()"); await pg.wait_for_timeout(450)
            txt = await pg.evaluate("(document.querySelector('.screen:not([hidden])') || {}).innerText || ''")
            check(len(txt) > 200 and 'undefined' not in txt and 'NaN' not in txt, f'screen {s}: {len(txt)} characters')
        await pg.reload(); await pg.wait_for_timeout(1500)
        saved = await pg.evaluate("JSON.stringify(Object.keys(localStorage).map(k => localStorage.getItem(k))).includes('Desktop test')")
        check(saved, 'the kundli is still saved after the app is opened again')
        check(not errs, f'no script errors {errs[:2]}')
        await b.close()
    print('served app test ' + ('passed' if not fails else f'FAILED ({len(fails)})'))
    sys.exit(1 if fails else 0)

asyncio.run(main())
