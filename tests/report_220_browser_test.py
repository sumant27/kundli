"""2.2.0 parts in the reports, checked in a real browser (Chromium through Playwright). Profiles are made-up people.

  1  Word report: Kalachakra dasha (rows match the engine), Bhrigu Bindu, the Bhrigu Chakra year, the sixteen Tajik yogas,
     and the saved hast rekha reading; Uranus, Neptune and Pluto only when they are turned on
  2  HTML report: the same parts
  3  Birth time not known: the reports say so at the top, and the AI is told not to read the real Lagna
  4  What the AI is told: Kalachakra now, Bhrigu Bindu, the Bhrigu Chakra year, and the palm reading
  5  Hindi report: the new parts carry Hindi headings
Run:  python tests/report_220_browser_test.py
"""
import asyncio, io, os, re, sys, tempfile, zipfile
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
    hook = "\nwindow.__t = { get chart() { return chart; }, fn(n) { try { return eval(n); } catch (e) { return undefined; } } };\n"
    js = js[:-1] + hook + '}'
    d = tempfile.mkdtemp(prefix='kundli-220rep-'); f = os.path.join(d, 'index.html')
    open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):])
    return 'file://' + f

def person(pid, name, date, time, place, lat, lon, **kw):
    p = dict(place=place, lat=lat, lon=lon, tz=5.5, zone='Asia/Kolkata', node='mean', ayan='lahiri', rise='visible', gender='male')
    p.update(kw); p.update(id=pid, name=name, date=date, time=time); return p
PALM = {'v': 1, 'd': '2026-12-20', 'hand': 'right', 'dom': 'right', 'age': 41, 'side': 'right', 'm': {'life': 'L', 'arc': 'W', 'head': 'L', 'slope': 'D', 'start': 'J', 'heart': 'L', 'curve': 'U', 'fate': 1, 'tl': 'fate', 'th': [2, 2, 1]}, 'lines': {'life': {'lv': 2}, 'head': {'lv': 2}, 'heart': {'lv': 2}, 'fate': {'lv': 1}, 'sun': {'lv': 0}}}
PEOPLE = [person('p1', 'Report Testperson', '1985-07-14', '06:15', 'Bhopal', 23.26, 77.41, palm23=PALM),
          person('p2', 'Timeless Example', '1992-02-02', '12:00', 'Surat', 21.17, 72.83, tu=1)]

def docx_text(b):
    z = zipfile.ZipFile(io.BytesIO(b)); x = z.read('word/document.xml').decode('utf-8')
    return re.sub(r'<[^>]+>', '', re.sub(r'</w:p>', '\n', x))

async def main():
    PAGE = test_page()
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1280, 'height': 900}, timezone_id='Asia/Kolkata', accept_downloads=True)
        await ctx.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', body='{"results":[]}'))
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(PAGE); await pg.wait_for_timeout(400)
        await pg.evaluate("pp => localStorage.setItem('kundli-maker-v1', JSON.stringify({ profiles: pp, curId: 'p1', ui: 'en', showOuter: false }))", PEOPLE)
        await pg.reload(); await pg.wait_for_timeout(800)
        await pg.evaluate("() => __t.fn('go')('s-varsha')"); await pg.wait_for_timeout(400)
        # the reports in English (the report language is chosen apart from the screen's)
        await pg.evaluate("() => { const s = document.querySelector('#iLang'); s.value = 'en'; s.dispatchEvent(new Event('change', { bubbles: true })); }")

        async def get(kind):
            async with pg.expect_download() as dl:
                await pg.evaluate("k => __t.fn('save')(k)", kind)
            return open(str(await (await dl.value).path()), 'rb').read()

        d = docx_text(await get('docx'))
        kc = await pg.evaluate("""() => { const c = __t.chart, A = __t.fn('A'), nm = __t.fn('N')(), kc = A.kalachakra(c.sid.Moon, c.jd, 100); return kc.md.slice(0, 4).map(m => nm.signs[m.sign]); }""")
        i = d.find('Kalachakra dasha')
        check(i > 0 and all(s in d[i:i + 3000] for s in kc), f'1 Word: Kalachakra dasha with the engine\'s first dashas ({kc})')
        check('{md}' not in d and '{ad}' not in d, '1 Word: the Kalachakra now-line is filled in')
        check('Bhrigu Bindu' in d and 'Bhrigu Chakra Paddhati' in d, '1 Word: Bhrigu Bindu and the Bhrigu Chakra year')
        check('All sixteen Tajik yogas of the year' in d, '1 Word: the sixteen Tajik yogas in the year section')
        check('Hast rekha' in d and 'Life line' in d and 'From the' in d, '1 Word: the saved hast rekha reading')
        check('Uranus' not in d and 'Neptune' not in d, '1 Word: no outer planets while they are off')
        # turned on the way the Planets screen does it
        await pg.evaluate("() => __t.fn('go')('s-planets')"); await pg.wait_for_timeout(300)
        tog = await pg.evaluate("() => { const b = document.querySelector('[data-outert]'); if (!b) return null; b.click(); return true; }"); await pg.wait_for_timeout(300)
        check(tog and await pg.evaluate("() => __t.fn('showOuter')") is True, '1 the outer planets switch turns on')
        d2 = docx_text(await get('docx'))
        check('Uranus' in d2 and 'Neptune' in d2 and 'Pluto' in d2, '1 Word: Uranus, Neptune and Pluto once turned on')

        h = (await get('html')).decode('utf-8')
        check('Kalachakra dasha' in h and 'Bhrigu Bindu' in h and 'Hast rekha' in h and 'Uranus' in h, '2 HTML: Kalachakra, Bhrigu Bindu, hast rekha and the outer planets')

        br = await pg.evaluate("() => __t.fn('brief')()")
        check('Kalachakra dasha' in br and 'Bhrigu Bindu' in br and 'Bhrigu Chakra Paddhati' in br and 'Hast rekha' in br, '4 the AI is told Kalachakra now, Bhrigu Bindu and year, and the palm reading')
        check('BIRTH TIME NOT KNOWN' not in br, '4 no unknown-time warning for a kundli with a time')

        await pg.evaluate("id => __t.fn('openProfile')(id)", 'p2'); await pg.wait_for_timeout(400)
        d3 = docx_text(await get('docx')); h3 = (await get('html')).decode('utf-8'); br3 = await pg.evaluate("() => __t.fn('brief')()")
        check('Birth time not known' in d3[:3000], '3 Word: the unknown birth time is said at the top')
        check('Birth time not known' in h3, '3 HTML: the unknown birth time is said')
        check('BIRTH TIME NOT KNOWN' in br3 and 'Hast rekha' not in br3, '3 the AI is told the time is not known (and no palm reading for this one)')

        await pg.evaluate("id => __t.fn('openProfile')(id)", 'p1'); await pg.wait_for_timeout(300)
        await pg.select_option('#uiSel', 'hi'); await pg.wait_for_timeout(300)
        await pg.evaluate("() => { const s = document.querySelector('#iLang'); if (s) { s.value = 'hi'; s.dispatchEvent(new Event('change')); } }")
        d4 = docx_text(await get('docx'))
        check('कालचक्र' in d4 and 'भृगु' in d4 and 'हस्त' in d4 and 'सोलह ताजिक' in d4, '5 Hindi Word report: the new parts in Hindi')
        check(not errs, f'no page errors ({errs[:2]})')
        await b.close()
    print(f'\n{len(passes)} passed, {len(fails)} failed')
    sys.exit(1 if fails else 0)

asyncio.run(main())
