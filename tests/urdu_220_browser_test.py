"""2.2.0 Urdu, the right-to-left screen language, checked in a real browser (Chromium through Playwright;
BROWSER=firefox or webkit for the others). Profiles are made-up people.

  1  Urdu turns the page right to left (dir=rtl, lang=ur): the menu moves to the right, and no screen at phone or desktop
     width is wider than the window (an element far to the left once made the whole page 30000px wide)
  2  Measurements keep their left-to-right order: every 22°04' on a screen sits in an invisible left-to-right isolate, and a
     chart label reads right to left as one unit with its degrees left to right
  3  The tools' own tables are in Urdu (calendar, numerology, events, gochar and sahams, KP, avakhada, quick questions,
     privacy): the screens that are not long readings have almost no words in Roman letters; the long readings
     are in Urdu too (3.0.0)
  4  Leaving Urdu puts everything back: dir=ltr, and new text is no longer touched; coming back to Urdu works again
  5  Reports in Urdu: the Word file keeps each measurement in its own left-to-right run, the HTML file is right to left
     with the measurements isolated
  6  Other languages are untouched: in Hinglish nothing gets the marks or a direction
Run:  python tests/urdu_220_browser_test.py
"""
import asyncio, io, json, os, re, sys, tempfile, zipfile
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
    hook = "\nwindow.__t = { get chart() { return chart; }, get screen() { return screen; }, fn(n) { try { return eval(n); } catch (e) { return undefined; } } };\n"
    js = js[:-1] + hook + '}'
    d = tempfile.mkdtemp(prefix='kundli-220urdu-'); f = os.path.join(d, 'index.html')
    open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):])
    return 'file://' + f

def person(pid, name, gender, date, time, place, lat, lon, **kw):
    p = dict(place=place, lat=lat, lon=lon, tz=5.5, zone='Asia/Kolkata', node='mean', ayan='lahiri', rise='visible')
    p.update(kw); p.update(id=pid, name=name, gender=gender, date=date, time=time); return p
PEOPLE = [person('pA', 'Arjunraj Testperson', 'male', '1988-08-08', '08:08', 'Jaipur', 26.91, 75.79),
          person('pB', 'Bhavika Samplename', 'female', '1991-01-19', '19:45', 'Lucknow', 26.85, 80.95)]
# the long readings (in Hinglish until 2.2.0, in Urdu since 3.0.0): only the mantras' Roman spelling stays; checked on their own below
READINGS = {'s-ppf', 's-bhava', 's-phala', 's-upay', 's-saral'}   # (the remedy of the moment carries a mantra)
# names, units and abbreviations that stay in Roman letters in every language
KEEP = set('Arjunraj Testperson Bhavika Samplename Jaipur Lucknow Kundli Report Maker Word PDF HTML KP AI Lahiri Chitrapaksha GAST AmK CSL SSL '
           'JHora ChatGPT Letter min Chaldean AES GitHub Pages Fonts github com sumant kundli Issues docx Hindi Hinglish Roman English Sanskrit '
           'Punjabi Gujarati Marathi Bengali Tamil Telugu Kannada Malayalam Odia Nepali Urdu Gemini GPT Claude OpenRouter Authorize BAV SAV UTC '
           'BPHS ASC BCP NASA html AES- Open-Meteo Google Android'.split())

def docx_xml(b):
    return zipfile.ZipFile(io.BytesIO(b)).read('word/document.xml').decode('utf-8')

ISO_OK = r"""() => { const out = []; const w = document.createTreeWalker(document.getElementById('main'), NodeFilter.SHOW_TEXT);
  for (let n = w.nextNode(); n; n = w.nextNode()) { if (n.parentElement.closest('svg, [hidden]')) continue; const s = n.data;
    const re = /[+\-−]?\s?\d+(?:[.,]\d+)?°/g; let m; while ((m = re.exec(s))) { const st = []; for (const ch of s.slice(0, m.index)) { if (ch === '\u2066' || ch === '\u2067' || ch === '\u2068') st.push(ch); else if (ch === '\u2069') st.pop(); }
      if (st[st.length - 1] !== '\u2066') out.push(s.slice(Math.max(0, m.index - 12), m.index + 10)); } }
  return out; }"""

async def main():
    PAGE = test_page()
    bname = os.environ.get('BROWSER', 'chromium')
    async with async_playwright() as p:
        b = await getattr(p, bname).launch()
        ctx = await b.new_context(viewport={'width': 1280, 'height': 900}, timezone_id='Asia/Kolkata', accept_downloads=True)
        await ctx.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', body='{"results":[]}'))
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(PAGE); await pg.wait_for_timeout(400)
        await pg.evaluate("pp => localStorage.setItem('kundli-maker-v1', JSON.stringify({ profiles: pp, curId: 'pA', ui: 'ur' }))", PEOPLE)
        await pg.reload(); await pg.wait_for_timeout(900)

        # 1 direction, menu side, no page wider than the window
        d = await pg.evaluate("() => ({ dir: document.documentElement.dir, lang: document.documentElement.lang, side: document.getElementById('side').getBoundingClientRect().left, main: document.getElementById('main').getBoundingClientRect().left, title: document.getElementById('tbTitle').getAttribute('dir') })")
        check(d['dir'] == 'rtl' and d['lang'] == 'ur', f"1 Urdu sets dir=rtl and lang=ur ({d['dir']}, {d['lang']})")
        check(d['side'] > d['main'], f"1 the menu is on the right at desktop width (menu {d['side']:.0f} > main {d['main']:.0f})")
        check(d['title'] == 'auto', '1 the header title takes its own direction (a Roman app name is not cut at its start)')
        screens = await pg.evaluate("() => [...document.querySelectorAll('section.screen')].map(s => s.id)")
        wide, latin = [], {}
        for w, h in [(1280, 900), (390, 844)]:
            await pg.set_viewport_size({'width': w, 'height': h})
            for sc in screens:
                await pg.evaluate("s => __t.fn('go')(s)", sc); await pg.wait_for_timeout(250)
                sw = await pg.evaluate("() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]")
                if sw[0] > sw[1] + 1: wide.append(f'{sc}@{w}: {sw[0]} > {sw[1]}')
                if w == 1280 and sc not in READINGS:
                    # the words on the screen, the drawings left out (a chart's ASC and MC run together in Firefox's innerText)
                    txt = await pg.evaluate("""s => { const out = [], w = document.createTreeWalker(document.getElementById(s), NodeFilter.SHOW_TEXT);
                      for (let n = w.nextNode(); n; n = w.nextNode()) { const e = n.parentElement; if (!e || e.closest('svg')) continue; if (e.checkVisibility ? !e.checkVisibility() : e.closest('[hidden]')) continue; out.push(n.data); }
                      return out.join(' '); }""", sc)
                    txt = re.sub(r"[\u0900-\u097F\s\u2066-\u2069]+\([A-Za-z \u2066-\u2069]+\)", ' ', txt)   # a mantra stands in Devanagari with its sound in Roman letters beside it
                    bad = [x for x in re.findall(r"[A-Za-z][A-Za-z'’-]{2,}", txt) if x not in KEEP and not re.match(r'^Arj|^Arr', x)]
                    if bad: latin[sc] = bad
        check(not wide, f'1 no screen is wider than the window at 390 or 1280 px ({len(screens)} screens; {wide[:3]})')
        await pg.set_viewport_size({'width': 1280, 'height': 900})

        # 2 measurements and chart labels
        for sc in ['s-planets', 's-sheet', 's-home', 's-work', 's-west']:
            await pg.evaluate("s => __t.fn('go')(s)", sc); await pg.wait_for_timeout(350)
            bad = await pg.evaluate(ISO_OK)
            check(not bad, f'2 {sc}: every degree value is in a left-to-right isolate ({bad[:3]})')
        await pg.evaluate("() => __t.fn('go')('s-home')"); await pg.wait_for_timeout(300)
        lab = await pg.evaluate("""() => { const t = document.querySelector('#s-home svg tspan.pc'); const dg = t && t.querySelector('tspan.dg');
            return t ? { first: t.textContent.charCodeAt(0), last: t.textContent.charCodeAt(t.textContent.length - 1), dg: dg ? dg.textContent : '' } : null; }""")
        # a date with an Urdu month reads from right to left: the day stands to the right of the month, the month to the right of the year
        dates = await pg.evaluate("""() => { const out = { n: 0, bad: [] }; __t.fn('go')('s-dasha');
          for (const e of document.querySelectorAll('#s-dasha td.n')) { const t = e.firstChild; if (!t || t.nodeType !== 3 || !e.getClientRects().length) continue; const m = t.data.match(/(\\d{1,2})( )([\\u0600-\\u06ff]+) (\\d{4})/); if (!m) continue; const at = (i, l) => { const r = document.createRange(); r.setStart(t, i); r.setEnd(t, i + l); return r.getBoundingClientRect(); }, i = m.index, d = at(i, m[1].length), mo = at(i + m[1].length + 1, m[3].length), y = at(i + m[0].length - 4, 4); out.n++; if (!(d.left >= mo.right - 1 && mo.left >= y.right - 1)) out.bad.push(t.data); }
          return out; }""")
        check(dates['n'] > 20 and not dates['bad'], f"2 dates in the tables read right to left ({dates['n']} dates; {dates['bad'][:3]})")
        check(lab and lab['first'] == 0x2067 and lab['last'] == 0x2069 and '\u2066' in lab['dg'], f'2 a chart label is one right-to-left unit with its degrees left to right ({lab})')
        txt = await pg.evaluate("() => { const e = document.createElement('div'); e.id = 'isoProbe'; e.textContent = 'کرک 22°04\\' · UTC+5:30'; document.getElementById('main').appendChild(e); return new Promise(r => setTimeout(() => r(e.textContent), 50)); }")
        check(txt == "\u2068کرک \u206622°04'\u2069\u2069 · \u2068\u2066UTC+5:30\u2069\u2069", f'2 new text is marked as it appears ({txt!r})')

        # 3 the tools' tables in Urdu; the long readings too
        check(not latin, '3 no Roman-letter words outside names and units on the non-reading screens' + (f': {json.dumps({k: v[:6] for k, v in latin.items()}, ensure_ascii=False)}' if latin else ''))
        await pg.evaluate("() => __t.fn('go')('s-cal')"); await pg.wait_for_timeout(400)
        cal = await pg.evaluate("() => document.getElementById('s-cal').innerText")
        check('ایکادشی' in cal and 'موافق' in cal, '3 month calendar: Urdu day words and Ekadashi names')
        await pg.evaluate("() => __t.fn('go')('s-privacy')"); await pg.wait_for_timeout(300)
        pv = await pg.evaluate("() => (document.querySelector('#pvOut h3') || {}).textContent || ''")
        check(bool(re.search('[\u0600-\u06ff]', pv)), f'3 the privacy page is in Urdu right after loading ({pv[:30]})')
        left = {}
        for sc in sorted(READINGS):
            await pg.evaluate("s => __t.fn('go')(s)", sc); await pg.wait_for_timeout(500)
            tx = await pg.evaluate("s => document.getElementById(s).innerText", sc); w = [x for x in re.findall(r'[A-Za-z]{3,}', tx) if x not in KEEP]; left[sc] = (len(w), len(tx))
        check(all(a <= 30 and b > 2000 for a, b in left.values()), f'3 the long readings are in Urdu, not in Hinglish (Roman words, characters: {left})')

        # 5 reports in Urdu (before leaving Urdu, with the report language set to Urdu)
        await pg.evaluate("() => { const s = document.querySelector('#iLang'); s.value = 'ur'; s.dispatchEvent(new Event('change', { bubbles: true })); }")
        async def get(kind):
            async with pg.expect_download() as dl:
                await pg.evaluate("k => __t.fn('save')(k)", kind)
            return open(str(await (await dl.value).path()), 'rb').read()
        x = docx_xml(await get('docx'))
        runs = re.findall(r'<w:r>(.*?)</w:r>', x, re.S)
        meas = [r for r in runs if '\u202a' in r]
        mixed = [r for r in runs if re.search(r'<w:t[^>]*>[^<]*\d+°', r) and '\u202a' not in r]
        check(len(meas) > 20 and all('<w:rtl/>' not in r for r in meas), f'5 Word: measurements in their own left-to-right runs ({len(meas)} runs)')
        check(not mixed, f'5 Word: no degree value left inside a right-to-left run ({len(mixed)}; {[re.sub("<[^>]+>", "", r)[:30] for r in mixed[:2]]})')
        check(x.count('<w:rtl/>') > 50 and '<w:bidi/>' in x, '5 Word: the Urdu paragraphs are right to left')
        hdoc = (await get('html')).decode('utf-8')
        check(' dir="rtl"' in hdoc[:600] and hdoc.count('\u2066') > 20, '5 HTML: right to left, with the measurements isolated')
        check(not re.search(r'<style>[^<]*[\u2066\u2068]', hdoc), '5 HTML: no marks inside the page style')

        # 4 leaving Urdu, and back
        await pg.select_option('#uiSel', 'en'); await pg.wait_for_timeout(500)
        await pg.evaluate("() => __t.fn('go')('s-planets')"); await pg.wait_for_timeout(300)
        r = await pg.evaluate("() => ({ dir: document.documentElement.dir, marks: /[\\u2066-\\u2069]/.test(document.getElementById('s-planets').innerText) })")
        check(r['dir'] == 'ltr' and not r['marks'], f'4 back in English: dir=ltr and no marks in the new screens ({r})')
        txt = await pg.evaluate("() => { const e = document.createElement('div'); e.textContent = '22°04\\''; document.getElementById('main').appendChild(e); return new Promise(r => setTimeout(() => { r(e.textContent); e.remove(); }, 50)); }")
        check(txt == "22°04'", f'4 in English new text is left alone ({txt!r})')
        await pg.select_option('#uiSel', 'ur'); await pg.wait_for_timeout(500)
        await pg.evaluate("() => __t.fn('go')('s-planets')"); await pg.wait_for_timeout(300)
        bad = await pg.evaluate(ISO_OK)
        check(await pg.evaluate("() => document.documentElement.dir") == 'rtl' and not bad, f'4 Urdu again: right to left with the measurements marked ({bad[:2]})')

        # 6 Hinglish untouched
        await pg.select_option('#uiSel', 'hn'); await pg.wait_for_timeout(500)
        for sc in ['s-home', 's-planets', 's-ppf']:
            await pg.evaluate("s => __t.fn('go')(s)", sc); await pg.wait_for_timeout(300)
        r = await pg.evaluate("() => ({ dir: document.documentElement.dir, auto: document.querySelectorAll('#s-home [data-rtl-auto], #s-planets [data-rtl-auto], #s-ppf [data-rtl-auto]').length, marks: /[\\u2066-\\u2069]/.test(document.getElementById('s-planets').innerText + document.getElementById('s-home').innerText) })")
        check(r['dir'] == 'ltr' and r['auto'] == 0 and not r['marks'], f'6 Hinglish: no marks and no direction changes ({r})')
        check(not errs, f'no page errors ({errs[:2]})')
        await b.close()
    print(f'\n{len(passes)} passed, {len(fails)} failed')
    sys.exit(1 if fails else 0)

asyncio.run(main())
