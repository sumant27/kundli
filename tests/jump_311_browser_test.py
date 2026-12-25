"""3.1.1: a button that leads to a block shows that block: its heading stands below the bar at the top, its end above the bar at the bottom. People are made up.

  1  Every button, row and form that moves the page to a block, on phones, a tablet and a computer, in both views
  2  No block keeps a distance of its own any more (it would be counted twice), and the side list starts right below the bar at the top
Run:  python tests/jump_311_browser_test.py        (BROWSER=firefox | webkit)"""
import asyncio, os, re, sys, tempfile
from playwright.async_api import async_playwright

ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails, passes = [], []
def check(ok, msg):
    (passes if ok else fails).append(msg); print(('ok   ' if ok else 'FAIL ') + msg, flush=True)

def test_page():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}'); js = js[:-1] + '\nwindow.__t = s => eval(s);\n}'
    f = os.path.join(tempfile.mkdtemp(prefix='kundli-jump-'), 'index.html'); open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):]); return 'file://' + f

ASHA = dict(id='pA', name='Asha Sample', gender='female', date='1988-08-08', time='08:08', place='New Delhi, Delhi', lat=28.6358, lon=77.2245, tz=5.5, zone='Asia/Kolkata', node='mean', ayan='lahiri', rise='visible')
RAVI = {**ASHA, 'id': 'pB', 'name': 'Ravi Namoona', 'gender': 'male', 'date': '1985-02-11', 'time': '17:40', 'place': 'Jaipur, Rajasthan', 'lat': 26.9124, 'lon': 75.7873}
SPY = """() => { const o = Element.prototype.scrollIntoView; window.__j = []; Element.prototype.scrollIntoView = function (x) { window.__j.push([this, x || {}]); return o.call(this, x); }; }"""
# where the last block that was jumped to stands: [id, kind of jump, its top, its bottom, end of the upper bar, start of the lower bar, nothing left to scroll]
WHERE = """() => { if (!window.__j.length) return null; const [e, x] = window.__j[window.__j.length - 1], z = e.isConnected ? e : document.getElementById(e.id), r = z.getBoundingClientRect(), t = document.querySelector('.topbar').getBoundingClientRect(), n = document.querySelector('.bottombar'),
  nr = n && n.getClientRects().length ? n.getBoundingClientRect() : null, d = document.documentElement; return [z.id || z.className, x.block || 'start', Math.round(r.top), Math.round(r.bottom), Math.round(t.bottom), Math.round(nr ? nr.top : innerHeight), scrollY + innerHeight >= d.scrollHeight - 2 || scrollY < 2]; }"""

async def main():
    page = test_page(); errs = []; n = 0; bad = []; seen = set()
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get('BROWSER', 'chromium')).launch()
        for w, h, view, lang in ((390, 844, 'saral', 'hn'), (360, 640, 'expert', 'ta'), (820, 1100, 'saral', 'ur'), (820, 1100, 'expert', 'hi'), (1280, 800, 'expert', 'hn')):
            c = await b.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Kolkata'); await c.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', body='{"results":[]}'))
            g = await c.new_page(); g.on('pageerror', lambda e: errs.append(f'{lang}: {str(e)[:200]}'))
            await g.goto(page); await g.evaluate("([p, l, v]) => localStorage.setItem('kundli-maker-v1', JSON.stringify({ profiles: p, curId: 'pA', ui: l, viewMode: v }))", [[ASHA, RAVI], lang, view]); await g.reload(); await g.wait_for_timeout(500); await g.evaluate(SPY)
            async def jump(what, go, act):
                nonlocal n
                await g.evaluate(f"() => {{ __t(\"go('{go}')\"); window.scrollTo(0, 0); window.__j.length = 0; }}"); await g.wait_for_timeout(250)
                try: await act()
                except Exception as e: bad.append((w, view, what, 'could not be pressed', str(e)[:160])); return
                last = None
                for k in range(140):   # a smooth jump takes a moment (a hand picture is read first); wait until the block stands still
                    await g.wait_for_timeout(120); z = await g.evaluate(WHERE)
                    if z and z == last or (not z and k > (120 if go == 's-palm' else 24)): break
                    last = z
                if not z: bad.append((w, view, what, 'no jump')); return
                n += 1; seen.add(what); i, kind, top, bot, bar, low, end = z
                fits = bot - top <= low - bar
                good = top >= bar - 1 and (top <= bar + 40 or end) if kind == 'start' else (top >= bar - 1 and bot <= low + 1) if fits else (abs(top - bar) <= 40 or abs(low - bot) <= 40 or (top < bar and bot > low))
                if not good: bad.append((w, view, what, z))
            await jump('planets: from when to when', 's-home', lambda: g.locator('#bGati').click())
            async def ask(q):
                await g.fill('#iAsk', q); await g.locator('#bQa23').click()
            await jump('typed question', 's-qa', lambda: ask('meri shaadi kab hogi'))
            await jump('typed question about a planet', 's-qa', lambda: ask('kaun sa grah vakri hai aur kab tak'))
            await jump('question about somebody else', 's-qa', lambda: ask('mere bhai ki naukri kab lagegi'))
            await jump('from there to the saved charts', 's-qa', lambda: _oth(g, ask))
            async def row(t, k): await g.locator(f'{t} tbody tr').nth(k).click()
            if view == 'expert' and w < 1100:   # side by side on a wide screen: nothing to jump to
                for t, k, what in (('#tMD', 4, 'first'), ('#tAD', 3, 'second'), ('#tPD', 2, 'third'), ('#tSD', 1, 'fourth')): await jump(f'dasha, {what} level', 's-dasha', lambda: row(t, k))
            async def num(): await g.fill('#nmName', 'Asha Sample'); await g.locator('#numForm button[type=submit], #numForm .btn').first.click()
            await jump('numbers', 's-num', num)
            async def pras(): await g.locator('#prGo23').click()
            if view == 'saral': await jump('question by the moment', 's-prashna', pras)
            if w in (390, 1280): await jump('hand picture', 's-palm', lambda: g.set_input_files('#plFile', os.path.join(ROOT, 'tests', 'fixtures', 'palm-drawn.jpg')))
            await c.close()
        check(n >= 40 and len(seen) >= 12 and not bad, f'1 {n} jumps of {len(seen)} kinds on five screens: the block stands below the upper bar and above the lower bar {bad[:6]}')
        # 2
        c = await b.new_context(viewport={'width': 1280, 'height': 700}, timezone_id='Asia/Kolkata'); g = await c.new_page(); await g.goto(page); await g.evaluate("([p]) => localStorage.setItem('kundli-maker-v1', JSON.stringify({ profiles: p, curId: 'pA', ui: 'hn', viewMode: 'expert' }))", [[ASHA]]); await g.reload(); await g.wait_for_timeout(500)
        r = await g.evaluate("""async () => { const own = [...document.querySelectorAll('main *')].filter(e => parseFloat(getComputedStyle(e).scrollMarginTop) > 0).length; __t("go('s-planets')"); window.scrollTo(0, 900); await new Promise(r => setTimeout(r, 200));
          const s = document.querySelector('.side').getBoundingClientRect(), t = document.querySelector('.topbar').getBoundingClientRect(); return [own, Math.round(s.top - t.bottom), Math.round(innerHeight - s.bottom), parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop)]; }""")
        check(r[0] == 0 and r[1] == 0 and r[2] == 0 and r[3] == 76, f'2 one distance for the whole page, and the side list fills the space below the bar {r}'); await c.close(); await b.close()
    check(not errs, f'3 no error on the page {errs[:3]}')
    print(f'{len(passes)} passed, {len(fails)} failed'); sys.exit(1 if fails else 0)

async def _oth(g, ask):
    await ask('mere bhai ki naukri kab lagegi'); await g.wait_for_timeout(900); await g.locator('#qAns [data-to=profList]').click()

asyncio.run(main())
