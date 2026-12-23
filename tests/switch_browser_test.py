"""Switching kundlis leaves nothing of the previous one behind, on every screen (Chromium through Playwright).
For each screen: what it shows after opening kundli X and then switching to kundli Y must be exactly what it shows when Y is
opened fresh. Pass 1 without touching anything; pass 2 after the same dates, months and selects on the screen are changed
first (on X before the switch, on Y in the fresh run). The page clock is fixed, so 'now' is the same in both runs. Three screens reset a choice on purpose
when the person changes (the Varshphal year goes to the current year of the new person, the Ghati date to the new birth date, Side by side
to the new person and the first other kundli, the filters of past-present-future to all, the name and date on the numbers screen to the new person).
The two people differ in everything (place, zone, gender, ayanamsa, true/mean node, sunrise rule).
Run:  python tests/switch_browser_test.py   (VIEW=saral for the simple screens)
"""
import asyncio, difflib, os, re, sys, tempfile
from playwright.async_api import async_playwright
ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
js = m.group(1).rstrip(); js = js[:-1] + "\nwindow.__t = { go, openProfile };\n}"
if os.environ.get('VIEW') != 'saral': js = js.replace("s.viewMode === 'expert' || (!s.viewMode && s.homeMode === 'pro')", "s.viewMode !== 'saral'")   # the Expert view; VIEW=saral checks the simple screens
d = tempfile.mkdtemp(); f = os.path.join(d, 'index.html'); open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):]); PAGE = 'file://' + f
X = dict(id='X', name='Xenia', gender='female', date='1977-04-03', time='06:30', place='Chennai', lat=13.08, lon=80.27, tz=5.5, zone='Asia/Kolkata', node='mean', ayan='lahiri', rise='visible')
Y = dict(id='Y', name='Yusuf', gender='male', date='1992-10-21', time='21:10', place='New York', lat=40.71, lon=-74.0, tz=-4, zone='America/New_York', node='true', ayan='raman', rise='center')
# 2.2.0: Side by side starts again from the newly opened kundli (its two choices are kundlis, not settings)
ON_PURPOSE = {('interact', 's-varsha'), ('interact', 's-ghati'), ('interact', 's-side'), ('interact', 's-ppf'), ('interact', 's-num')}
VOL = re.compile(r'\b\d{1,2}:\d{2}(:\d{2})?\b')
INTERACT = """async (sid) => {
  const s = document.getElementById(sid); if (!s) return 0; let n = 0;
  for (const el of s.querySelectorAll('input[type=date]')) { if (el.offsetParent === null) continue; el.value = '2027-03-15'; el.dispatchEvent(new Event('input', { bubbles: true })); el.dispatchEvent(new Event('change', { bubbles: true })); n++; }
  for (const el of s.querySelectorAll('input[type=month]')) { if (el.offsetParent === null) continue; el.value = '2027-03'; el.dispatchEvent(new Event('change', { bubbles: true })); n++; }
  for (const el of s.querySelectorAll('select')) { if (el.offsetParent === null || el.id === 'pSaved' || el.options.length < 2) continue; el.selectedIndex = 1; el.dispatchEvent(new Event('change', { bubbles: true })); n++; }
  await new Promise(r => setTimeout(r, 250)); return n; }"""
async def load(pg, cur):
    await pg.evaluate("s => localStorage.setItem('kundli-maker-v1', JSON.stringify(s))", {'profiles': [X, Y], 'curId': cur})
    await pg.reload(); await pg.wait_for_timeout(500)
async def snap(pg, sid):
    await pg.evaluate("s => __t.go(s)", sid); await pg.wait_for_timeout(250)
    return VOL.sub('#', await pg.evaluate("s => { const e = document.getElementById(s); return e ? e.innerText : ''; }", sid))
async def main():
    fails, errs = [], []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1280, 'height': 900}, timezone_id='Asia/Kolkata')
        await ctx.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body='{"results":[]}'))
        pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        # one fixed 'now' for both runs: today's transits (the full sheet's transit chart) must not move between them
        await pg.clock.set_fixed_time('2026-12-19T06:00:00Z')
        await pg.goto(PAGE); await pg.wait_for_timeout(300)
        await load(pg, 'Y'); screens = [s for s in await pg.evaluate("() => [...document.querySelectorAll('section.screen')].map(s => s.id)") if s != 's-new']
        for mode in ('plain', 'interact'):
            for sid in screens:
                await load(pg, 'Y'); await pg.evaluate("s => __t.go(s)", sid); await pg.wait_for_timeout(200)
                if mode == 'interact': await pg.evaluate(INTERACT, sid)
                fresh = await snap(pg, sid)
                await load(pg, 'X'); await pg.evaluate("s => __t.go(s)", sid); await pg.wait_for_timeout(200)
                if mode == 'interact': await pg.evaluate(INTERACT, sid)
                await pg.evaluate("() => __t.openProfile('Y')"); await pg.wait_for_timeout(350)
                switched = await snap(pg, sid)
                same = fresh == switched
                if not same and (mode, sid) in ON_PURPOSE: print(f'ok   {mode} {sid}: reset on purpose'); continue
                print(('ok   ' if same else 'FAIL ') + f'{mode} {sid}')
                if not same:
                    fails.append(f'{mode} {sid}')
                    for line in list(difflib.unified_diff(fresh.splitlines(), switched.splitlines(), 'fresh', 'switched', n=0, lineterm=''))[2:10]: print('     ', line[:160])
        await b.close()
    print(f'{len(screens) * 2} screen checks, {len(fails)} failed, page errors: {errs[:3]}')
    sys.exit(1 if fails or errs else 0)
asyncio.run(main())
