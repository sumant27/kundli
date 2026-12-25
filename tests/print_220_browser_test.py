"""2.2.0 one-page print and print design, checked in a real browser (Chromium through Playwright prints the PDFs).
Profiles are made-up people.

  1  As set at first the kundli prints on two pages: the charts and the summary in plain words, then the tables; without the summary
     it is one page (Tamil, Telugu, Kannada and Malayalam use the fonts of the machine: with the very wide ones of a bare test
     machine one more page is allowed); with every part ticked it takes as many
     pages as it needs and the text never shrinks to fit; nothing is cut off at the foot of a page; the printed pages are the
     pages shown in the preview; with and without a logo, on A4 and on Letter; nothing ticked prints nothing and says so
  2  The header shows the name, contact line and logo that were set, in the chosen colour; parts turned off are not shown
  3  With 'header on the reports' on, the Word report carries the logo and the name, and the HTML report shows them;
     with it off, neither does
Run:  python tests/print_220_browser_test.py   (needs pypdf)
"""
import asyncio, io, json, os, re, sys, tempfile, zipfile
from playwright.async_api import async_playwright
from pypdf import PdfReader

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
    d = tempfile.mkdtemp(prefix='kundli-220print-'); f = os.path.join(d, 'index.html')
    open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):])
    return 'file://' + f

def person(pid, name, date, time, place, lat, lon, **kw):
    p = dict(place=place, lat=lat, lon=lon, tz=5.5, zone='Asia/Kolkata', node='mean', ayan='lahiri', rise='visible', gender='female')
    p.update(kw); p.update(id=pid, name=name, date=date, time=time); return p
PEOPLE = [person('p1', 'Ira Testcase Longername Example', '1990-05-22', '10:30', 'New Delhi, Delhi, India', 28.61, 77.21),
          person('p2', 'Bhuvan Madeup', '1966-11-03', '23:55', 'Thiruvananthapuram, Kerala, India', 8.52, 76.94, gender='male'),
          person('p3', 'Unknown Time Sample', '1991-03-04', '12:00', 'Pune', 18.52, 73.86, tu=1)]
ALL = {k: True for k in ['sum', 'd1', 'd9', 'moon', 'planets', 'panch', 'avak', 'dasha', 'varsha', 'yoga', 'dosh', 'upay', 'kala', 'notes']}
LANGS = ['hn', 'hi', 'en', 'sa', 'ta', 'te', 'kn', 'ml', 'ur']

async def main():
    PAGE = test_page()
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1280, 'height': 900}, timezone_id='Asia/Kolkata', accept_downloads=True)
        await ctx.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', body='{"results":[]}'))
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(PAGE); await pg.wait_for_timeout(500)
        logo = await pg.evaluate("""() => { const c = document.createElement('canvas'); c.width = 300; c.height = 120; const g = c.getContext('2d'); g.fillStyle = '#3a6'; g.fillRect(0, 0, 300, 120); g.fillStyle = '#fff'; g.font = 'bold 40px sans-serif'; g.fillText('LOGO', 80, 75); return c.toDataURL('image/png'); }""")
        cfg = {'name': 'Shri Test Jyotish Kendra', 'contact': '+91 00000 00000 · test@example.com · Sector 1, Sample Nagar', 'logo': logo, 'color': '#1f5fa8', 'size': 125, 'page': 'A4', 'inRep': True, 's': ALL}
        await pg.evaluate("([pp, c]) => localStorage.setItem('kundli-maker-v1', JSON.stringify({ profiles: pp, curId: 'p1', ui: 'en', printCfg: c }))", [PEOPLE, cfg])
        await pg.reload(); await pg.wait_for_timeout(800)

        async def pages(fmt='A4'):
            await pg.evaluate("() => __t.fn('go')('s-print')"); await pg.wait_for_timeout(250)
            ok = await pg.evaluate("() => __t.fn('prPrintMode')(true)")
            pdf = await pg.pdf(prefer_css_page_size=True, print_background=True)
            await pg.evaluate("() => __t.fn('prPrintMode')(false)")
            r = PdfReader(io.BytesIO(pdf)); box = r.pages[0].mediabox
            return ok, len(r.pages), (round(float(box.width)), round(float(box.height))), r.pages[0].extract_text() or ''

        # 1 the pages
        LOOK = "() => ({ n: document.querySelectorAll('#prOut .op-page').length, over: [...document.querySelectorAll('#prOut .op-page')].map(e => e.scrollHeight - e.clientHeight), fs: [...document.querySelectorAll('#prOut .op-page .op-in')].map(e => parseFloat(getComputedStyle(e).fontSize)) })"
        bad, n, most, small = [], 0, 0, 99
        ONE = {'v31': 1, 's': {k: k in ('d1', 'd9', 'planets', 'panch', 'avak', 'dasha') for k in ALL}}
        for what, c in [('default', None), ('tables', ONE), ('all', cfg)]:
            await pg.evaluate("c => { const s = __t.fn('store').get(); if (c) s.printCfg = c; else delete s.printCfg; __t.fn('store').set(s); }", c)
            for lang in LANGS:
                await pg.select_option('#uiSel', lang); await pg.wait_for_timeout(250)
                for pid in ['p1', 'p2', 'p3']:
                    await pg.evaluate("id => __t.fn('openProfile')(id)", pid); await pg.wait_for_timeout(250)
                    ok, np_, size, _ = await pages(); v = await pg.evaluate(LOOK); n += 1; most = max(most, np_); small = min([small] + v['fs'])
                    if not ok or np_ != v['n'] or max(v['over']) > 1 or (what != 'all' and np_ > (2 if what == 'default' else 1) + (lang in ('ta', 'te', 'kn', 'ml'))) or np_ > 6 + (lang in ('ta', 'te', 'kn', 'ml')): bad.append((what, lang, pid, np_, v))   # the scripts of the South need more room
        check(not bad, f'1 two pages as set at first (summary, then tables), one page without the summary, up to {most} with every part ticked at 125%; preview and PDF agree, nothing cut off, 9 languages x 3 kundlis ({n} PDFs; off: {bad[:3]})')
        check(small >= 9.5, f'1 the text never shrinks below a readable size (smallest base size {small:.1f} px)')
        await pg.evaluate("() => __t.fn('go')('s-print')"); await pg.click('#prNone'); await pg.wait_for_timeout(200)
        check(await pg.locator('#prOut .op-page').count() == 0 and len(await pg.inner_text('#prOut')) > 10, '1 nothing ticked: no page, and the screen says what to do')
        await pg.evaluate("c => { const s = __t.fn('store').get(); s.printCfg = c; __t.fn('store').set(s); }", {**cfg, 'v31': 1, 's': {k: True for k in ['d1', 'd9', 'moon', 'planets', 'yoga', 'notes']}})
        await pg.select_option('#uiSel', 'en'); await pg.wait_for_timeout(200)
        await pg.evaluate("id => __t.fn('openProfile')(id)", 'p1'); await pg.wait_for_timeout(250)
        ok, np_, size, text = await pages()
        check(np_ <= 4 and abs(size[0] - 595) <= 2 and abs(size[1] - 842) <= 2, f'1 A4 page size ({size})')
        await pg.evaluate("() => { const s = __t.fn('store').get(); s.printCfg.page = 'Letter'; s.printCfg.logo = ''; __t.fn('store').set(s); }")
        ok, np_, size, _ = await pages()
        check(np_ <= 4 and abs(size[0] - 612) <= 2 and abs(size[1] - 792) <= 2, f'1 Letter pages, no logo ({np_}, {size})')
        await pg.evaluate("l => { const s = __t.fn('store').get(); s.printCfg.page = 'A4'; s.printCfg.logo = l; __t.fn('store').set(s); }", logo)

        # somebody who set the print up before 3.1.0 gets the summary too, and can take it out for good
        await pg.evaluate("() => { const s = __t.fn('store').get(); const { v31, ...o } = s.printCfg; s.printCfg = { ...o, s: { ...o.s, sum: false } }; __t.fn('store').set(s); __t.fn('go')('s-print'); __t.fn('renderPrint')(); }"); await pg.wait_for_timeout(200)
        a = await pg.is_checked('[data-prs=sum]'); await pg.uncheck('[data-prs=sum]'); await pg.wait_for_timeout(500); await pg.evaluate("() => __t.fn('renderPrint')()"); z = await pg.is_checked('[data-prs=sum]')
        check(a and not z, f'1 the summary is ticked for older settings too, and stays out once it is unticked ({a}, {z})')

        # 2 header and parts
        await pg.evaluate("() => __t.fn('go')('s-print')"); await pg.wait_for_timeout(300)
        h = await pg.evaluate("() => { const e = document.querySelector('#onePage .op-head'); return e ? { t: e.textContent, img: !!e.querySelector('img.op-logo'), col: getComputedStyle(e).borderBottomColor } : null; }")
        check(h and 'Shri Test Jyotish Kendra' in h['t'] and 'test@example.com' in h['t'] and h['img'], f'2 the header has the name, contact and logo ({h and h["t"][:60]})')
        check(h and h['col'].replace(' ', '') == 'rgb(31,95,168)', f'2 in the chosen colour ({h and h["col"]})')
        check('Shri Test Jyotish Kendra' in text, '2 the PDF carries the header text')
        await pg.evaluate("() => { const s = __t.fn('store').get(); s.printCfg.s = { ...s.printCfg.s, d9: false, moon: false, notes: false, yoga: false }; __t.fn('store').set(s); __t.fn('renderPrint')(); }")
        cnt = await pg.evaluate("() => ({ charts: document.querySelectorAll('#onePage .op-charts svg').length, notes: !!document.querySelector('#onePage .op-notes'), yoga: !!document.querySelector('#onePage .op-yoga') })")
        check(cnt == {'charts': 1, 'notes': False, 'yoga': False}, f'2 parts turned off are not on the page ({cnt})')
        # the form changes the stored design
        await pg.fill('#prName', 'Changed Name Kendra'); await pg.wait_for_timeout(450)
        check('Changed Name Kendra' in await pg.evaluate("() => document.querySelector('#onePage .op-head').textContent"), '2 typing a new name changes the page')

        # 3 reports
        async def docx_and_html():
            out = {}
            for kind in ['docx', 'html']:
                async with pg.expect_download() as dl:
                    await pg.evaluate("k => __t.fn('save')(k)", kind)
                out[kind] = open(str(await (await dl.value).path()), 'rb').read()
            return out
        r = await docx_and_html()
        z = zipfile.ZipFile(io.BytesIO(r['docx'])); doc = z.read('word/document.xml').decode('utf-8'); media = [n for n in z.namelist() if n.startswith('word/media/')]
        check('Changed Name Kendra' in doc and len(media) >= 1 and doc.find('Changed Name Kendra') < 4000, f'3 the Word report starts with the header name and logo ({len(media)} images)')
        hh = r['html'].decode('utf-8')
        check('Changed Name Kendra' in hh and 'class="rep-head"' in hh and 'data:image/png;base64,' in hh, '3 the HTML report shows the header and logo')
        await pg.evaluate("() => { const s = __t.fn('store').get(); s.printCfg.inRep = false; __t.fn('store').set(s); }")
        r = await docx_and_html()
        z = zipfile.ZipFile(io.BytesIO(r['docx'])); doc = z.read('word/document.xml').decode('utf-8')
        check('Changed Name Kendra' not in doc and 'Changed Name Kendra' not in r['html'].decode('utf-8'), '3 with it off, neither report has it')
        check(not errs, f'no page errors ({errs[:2]})')
        await b.close()
    print(f'\n{len(passes)} passed, {len(fails)} failed')
    sys.exit(1 if fails else 0)

asyncio.run(main())
