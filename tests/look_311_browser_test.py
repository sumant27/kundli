"""3.1.1: what the eye finds at once, on a phone and on a laptop, in every language. People are made up.

  1  Nothing is cut off without a word: a table (or picture) wider than its place has a line above it that says so, and in the simple
     view on a phone only a few pages may need that at all. No column has a heading and nothing under it, no coloured label is broken
     over two lines, no link has the blue of an unstyled page, no dot floats away from the name it belongs to. Every screen, both
     views, with the answers brought out, in 9 languages
  2  The menu of a phone: its button opens the list of all pages; every page of the app is in it; a search narrows it, in the chosen
     language and with everyday words; the ten subjects of life are found by name; a page opens from it, and "back" leads to the page
     before the menu; the cross, a tap beside it, Escape and the back button close it; nothing behind it can be reached meanwhile.
     On a wide screen the same list stands beside the page, with the same search
  3  The short print keeps its word: with the parts chosen at the start it fills two pages at the most, in every language, A4 and
     Letter, for random births; the state of every planet is written in its table
  4  The list of planets on a phone takes two or three short lines for each planet
  5  Muhurta begins with an everyday purpose; its long lists are open only for those who choose themselves or in the Expert view
  6  The life reading page has the lagna, its lord, the rashi and the nakshatra that its name promises
  7  The saved web report fits a phone (no table wider than the screen, every fact on lines of its own); in the Word report no column
     has a heading and nothing under it, no line begins with two marks, no row and no chart is cut by the end of a page, a heading is
     a name and not a sentence, and the yogas stand there once: with yes or no and the reason
  8  What a page says and what it does: a tap on a day of the month opens that day, with the same word for it on both pages; the card
     above a date field speaks of the chosen date; the muhurta search leaves Kharmas, Chaturmas, the adhik month and the days of a
     hidden Jupiter or Venus out and says so, and its days for a wedding and for a new house, of 2026 and of 2027, are among the days
     published for New Delhi; the ghaat chakra of the twelve signs is the published one; for random
     births the page of planet strength and the page of positions name the same strong and weak planets, the list of the houses and
     the subjects of life say the same about a ruling planet, and no planet that is called a helper has its gem refused
  9  Every text of every page stands out from its ground, in the light look and in the dark look of the phone
Run:  python tests/look_311_browser_test.py        (LANGS=hn,hi  WIDTHS=360,1280  VIEWS=saral  PARTS=1,2  to look at a part)"""
import asyncio, os, random, re, sys, tempfile, zipfile
from xml.etree import ElementTree
from playwright.async_api import async_playwright

ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = (os.environ.get('LANGS') or 'hn,hi,en,sa,ta,te,kn,ml,ur').split(',')
WIDTHS = [int(x) for x in (os.environ.get('WIDTHS') or '360,820,1280').split(',')]
VIEWS = (os.environ.get('VIEWS') or 'saral,expert').split(',')
PARTS = (os.environ.get('PARTS') or '1,2,3,4,5,6,7,8,9').split(',')
fails, passes = [], []
def check(ok, msg):
    (passes if ok else fails).append(msg); print(('ok   ' if ok else 'FAIL ') + msg, flush=True)

def test_page():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}'); js = js[:-1] + '\nwindow.__t = s => eval(s);\n}'
    f = os.path.join(tempfile.mkdtemp(prefix='kundli-311-'), 'index.html'); open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):]); return 'file://' + f

def person(pid, name, date, time, **kw):
    p = dict(place='Jaipur, Rajasthan', lat=26.91, lon=75.79, tz=5.5, zone='Asia/Kolkata', node='mean', ayan='lahiri', rise='visible', gender='male'); p.update(kw); p.update(id=pid, name=name, date=date, time=time); return p
PEOPLE = [person('pA', 'Asha Sample', '1988-08-08', '08:08', gender='female'), person('pB', 'Bina Samay', '1991-03-04', '12:00')]

# the answers that are brought out before a page is looked at
PRESS = {'s-prashna': "document.querySelector('#bKpq').click()", 's-work': "document.querySelector('#wkGo')?.click()", 's-dasha': "document.querySelector('#dAtGo')?.click()", 's-bhrigu': "document.querySelector('#bcpMore')?.click()",
         's-milan': "(() => { const s = document.querySelector('#pSaved'); s.value = 'pB'; s.dispatchEvent(new Event('change', { bubbles: true })); document.querySelector('#fm').requestSubmit(); })()",
         's-qa': "document.querySelector('#s-qa [data-q]')?.click()", 's-muhurta': "document.querySelector('#bMh').click()", 's-num': "document.querySelector('#nmGo')?.click()", 's-events': "document.querySelector('#s-events [data-rc]')?.click()"}
WAIT = {'s-muhurta': 2500, 's-milan': 700, 's-prashna': 500}
LOOK = r"""() => { const out = [], scr = document.querySelector('section.screen:not([hidden])'); if (!scr) return out;
  scr.querySelectorAll('details').forEach(d => { d.open = true; }); __t('wideAll')();
  const vis = e => e.getClientRects().length > 0, short = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : ''), path = e => { const a = []; for (let x = e; x && x !== scr && a.length < 3; x = x.parentElement) a.push(short(x)); return a.join('<'); };
  for (const e of scr.querySelectorAll('*')) {
    if (!vis(e) || e.closest('svg,.op-page')) { if (!(e.tagName === 'TABLE' && vis(e))) continue; }
    const cs = getComputedStyle(e);
    if (/auto|scroll|hidden|clip/.test(cs.overflowX) && e.scrollWidth > e.clientWidth + 3 && e.clientWidth > 30 && !e.classList.contains('sr') && !e.classList.contains('tpc31') && !/^(SELECT|INPUT|TEXTAREA)$/.test(e.tagName) && !e.closest('.op-page')) {
      const h = e.firstElementChild, ok = h && h.classList.contains('swipe31') && vis(h) && h.textContent.trim().length > 4 && h.getBoundingClientRect().height < 60;
      out.push([ok ? 'slides' : 'cut', path(e), `${e.scrollWidth} in ${e.clientWidth}`]);
    }
    if (e.tagName === 'TABLE') { const rows = [...e.rows].filter(vis), hd = rows.find(r => r.querySelector('th')); if (hd && rows.length > 2) for (let i = 0; i < hd.cells.length; i++) { if (!vis(hd.cells[i]) || !hd.cells[i].textContent.trim()) continue; const b = rows.filter(r => r !== hd && r.cells.length === hd.cells.length); if (b.length > 1 && b.every(r => !r.cells[i].textContent.trim() && !r.cells[i].querySelector('svg,img,i,span'))) out.push(['empty column', path(e), hd.cells[i].textContent.trim()]); } }
    if (cs.display === 'inline' && e.getClientRects().length > 1 && parseFloat(cs.borderTopLeftRadius) > 3 && (cs.backgroundColor !== 'rgba(0, 0, 0, 0)' || parseFloat(cs.borderTopWidth) > 0) && e.textContent.trim()) out.push(['broken label', path(e), e.textContent.trim().slice(0, 40)]);
    if (e.classList.contains('lv') && !e.textContent.trim()) out.push(['label without a word', path(e), '']);
    if (e.tagName === 'INPUT' && /checkbox|radio/.test(e.type) && e.getBoundingClientRect().width < 17) out.push(['squeezed box', path(e), String(Math.round(e.getBoundingClientRect().width))]);
    if (e.tagName === 'A' && cs.color === 'rgb(0, 0, 238)' && e.textContent.trim()) out.push(['blue link', path(e), e.textContent.trim().slice(0, 40)]);
    if (e.tagName === 'TD' && cs.display === 'flex' && cs.justifyContent === 'space-between' && [...e.childNodes].filter(x => x.nodeType === 1 ? vis(x) : x.textContent.trim()).length > 1) out.push(['floating parts', path(e), e.textContent.trim().slice(0, 30)]);
  }
  return out; }"""
# every text against what lies behind it, in the light and in the dark look (WCAG contrast; the short print is always white paper)
SEEN = r"""() => { const out = [], cv = document.createElement('canvas').getContext('2d', { willReadFrequently: true }); cv.canvas.width = cv.canvas.height = 1;
  const px = (c, u) => { cv.clearRect(0, 0, 1, 1); if (u) { cv.fillStyle = u; cv.fillRect(0, 0, 1, 1); } cv.fillStyle = c; cv.fillRect(0, 0, 1, 1); return [...cv.getImageData(0, 0, 1, 1).data]; }, css = ([r, g, b]) => `rgb(${r},${g},${b})`;
  const lum = a => { const f = x => (x /= 255) <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; return .2126 * f(a[0]) + .7152 * f(a[1]) + .0722 * f(a[2]); }, root = getComputedStyle(document.documentElement).backgroundColor, base = css(px(root === 'rgba(0, 0, 0, 0)' ? getComputedStyle(document.body).backgroundColor : root, '#fff'));
  const behind = e => { const st = []; for (let x = e; x; x = x.parentElement) { const c = getComputedStyle(x); if (c.backgroundImage !== 'none') return null; if (c.backgroundColor !== 'rgba(0, 0, 0, 0)') { st.push(c.backgroundColor); if (px(c.backgroundColor)[3] === 255) break; } } return st.reverse().reduce((u, c) => css(px(c, u)), base); };
  const scr = document.querySelector('section.screen:not([hidden])'); if (!scr) return out; scr.querySelectorAll('details').forEach(d => { d.open = true; });
  for (const e of [...document.querySelectorAll('.topbar *, .bottombar *, .side *'), ...scr.querySelectorAll('*')]) { if (e.closest('.op-page,svg,.sr,.bbar') || !e.getClientRects().length) continue; const own = [...e.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim()).map(n => n.textContent.trim()).join(' '); if (!own) continue; const cs = getComputedStyle(e), b = behind(e); if (!b || cs.visibility === 'hidden' || +cs.opacity < .1) continue;
    const p = lum(px(cs.color, b)), q = lum(px(b)), r = (Math.max(p, q) + .05) / (Math.min(p, q) + .05), z = parseFloat(cs.fontSize), big = z >= 22 || (z >= 17 && +cs.fontWeight >= 700); if (r < (big ? 3 : 3.9)) out.push([e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : ''), r.toFixed(1), own.slice(0, 24)]); }
  return out; }"""
SLIDES_OK = {'s-eph', 's-bio', 's-ppf', 's-khagol'}     # a month of positions, the curves, the life graph, the cities of an eclipse

async def main():
    url = test_page()
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get('BROWSER', 'chromium')).launch(); errs = []
        async def opened(ui='hn', view='saral', w=1280, h=900, people=None, extra=None, look='light'):
            c = await b.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Kolkata', has_touch=w < 700, color_scheme=look)
            await c.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', body='{"results":[]}'))
            g = await c.new_page(); g.on('pageerror', lambda e: errs.append(str(e)[:200])); await g.goto(url); pp = people or PEOPLE
            await g.evaluate("([pp, ui, v, x]) => localStorage.setItem('kundli-maker-v1', JSON.stringify({ profiles: pp, curId: pp[0].id, ui, viewMode: v, ...(x || {}) }))", [pp, ui, view, extra]); await g.reload(); await g.wait_for_timeout(700); return c, g
        async def go(g, s): await g.evaluate("s => __t('go')(s)", s); await g.wait_for_timeout(120)
        shown = "() => { const s = [...document.querySelectorAll('section.screen')].find(x => !x.hidden); return s && s.id; }"
        ids_js = "() => __t('MENU').flatMap(([, i]) => i.map(x => x[0]))"

        if '1' in PARTS:
            for lang in LANGS:
                for view in VIEWS:
                    for w in WIDTHS:
                        c, g = await opened(lang, view, w, 800); bad, slid = [], set(); ids = ['s-home'] + await g.evaluate(ids_js)
                        for s in ids:
                            await go(g, s)
                            if s in PRESS:
                                try: await g.evaluate(PRESS[s]); await g.wait_for_timeout(WAIT.get(s, 250))
                                except Exception as e: bad.append((s, 'press', str(e)[:100]))
                            for k, pt, x in await g.evaluate(LOOK):
                                if k == 'slides': slid.add(s)
                                else: bad.append((s, k, pt, x))
                        if view == 'saral' and w < 700 and slid - SLIDES_OK: bad.append(('slides on a phone in the simple view', sorted(slid - SLIDES_OK)))
                        check(not bad, f'1 {lang} {view} {w}: {len(ids)} screens, nothing cut off, empty, broken or unstyled' + (f'; tables that slide, with their hint: {len(slid)}' if not bad else f' {len(bad)}: {bad[:5]}')); await c.close()

        if '2' in PARTS:
            for lang in LANGS:
                c, g = await opened(lang, 'saral', 390, 800); bad = []; ids = await g.evaluate(ids_js)
                await go(g, 's-dasha'); bar = await g.evaluate("() => [...document.querySelectorAll('#bottom button')].map(x => [x.textContent.trim(), Math.round(x.getBoundingClientRect().width), x.scrollWidth <= x.clientWidth + 1])")
                if len(bar) != 5 or not all(t and ok for t, _, ok in bar): bad.append(('bar', bar))
                await g.click('#bMenu'); await g.wait_for_timeout(250)
                st = await g.evaluate("""() => { const s = document.querySelector('#side'), r = s.getBoundingClientRect(), a = [...s.querySelectorAll('a')].filter(x => !x.hidden); return { open: s.classList.contains('open'), w: Math.round(r.width), h: Math.round(r.height), ids: a.map(x => x.dataset.go), names: a.every(x => x.textContent.trim()), tall: a.every(x => x.getBoundingClientRect().height >= 44), wide: s.scrollWidth <= s.clientWidth + 1, main: document.querySelector('#main').inert, foc: s.contains(document.activeElement), here: a.filter(x => x.getAttribute('aria-current')).map(x => x.dataset.go), rtl: getComputedStyle(s).direction, right: Math.round(innerWidth - r.right), left: Math.round(r.left) }; }""")
                if not st['open'] or set(ids + ['s-home']) != set(st['ids']) or len(st['ids']) != len(set(st['ids'])) or not st['names'] or not st['tall'] or not st['wide'] or not st['main'] or not st['foc'] or st['here'] != ['s-dasha'] or st['h'] < 780: bad.append(('list', {k: v for k, v in st.items() if k != 'ids'}, len(st['ids'])))
                if (st['right'] if lang == 'ur' else st['left']) != 0: bad.append(('side', st['left'], st['right']))
                async def found(q):
                    await g.fill('#sideQ', q); await g.wait_for_timeout(60); return await g.evaluate("() => [...document.querySelectorAll('#side a')].filter(x => !x.hidden).map(x => x.dataset.go || x.dataset.topic)")
                name = await g.evaluate("() => __t('t')('secMilan')")
                for q, want in [('milan', 's-milan'), ('SHAADI', 'marriage'), ('naukri', 'career'), ('sade sati', 's-transit'), ('grahan', 's-khagol'), ('पैसा', 'wealth'), ('manglik', 's-dosh'), (name, 's-milan')]:
                    r = await found(q)
                    if want not in r or len(r) > 12: bad.append(('search', q, r))
                if await found('zzqq') or not await g.is_visible('#sideNone'): bad.append('nothing found is not said')
                r = await found('panchang'); await g.press('#sideQ', 'Enter'); await g.wait_for_timeout(250); sc = await g.evaluate(shown)
                if sc not in r or await g.evaluate("() => document.querySelector('#side').classList.contains('open') || document.querySelector('#main').inert"): bad.append(('Enter', r, sc))
                await g.evaluate("() => history.back()"); await g.wait_for_timeout(250)
                if await g.evaluate(shown) != 's-dasha': bad.append(('back after a page from the menu', await g.evaluate(shown)))
                # a subject of life opens its own page
                await g.click('#bMenu'); await found('career'); await g.click('#side a[data-topic=career]'); await g.wait_for_timeout(300)
                if await g.evaluate(shown) != 's-topic' or await g.evaluate("() => document.querySelector('.tpc31 [aria-pressed=true]').dataset.topic") != 'career': bad.append('subject')
                await g.evaluate("() => history.back()"); await g.wait_for_timeout(250)
                # four ways to close it; the page behind stays the same, and the next "back" still works
                for how in ('cross', 'beside', 'Escape', 'back'):
                    await g.click('#bMenu'); await g.wait_for_timeout(220)
                    if how == 'cross': await g.click('#sideX')
                    elif how == 'beside': await g.mouse.click(6 if lang == 'ur' else 384, 400)
                    elif how == 'Escape': await g.keyboard.press('Escape')
                    else: await g.evaluate("() => history.back()")
                    await g.wait_for_timeout(250); z = await g.evaluate("() => [document.querySelector('#side').classList.contains('open'), document.querySelector('#sideBack').hidden, document.querySelector('#main').inert, document.documentElement.classList.contains('menu-open')]")
                    if z != [False, True, False, False] or await g.evaluate(shown) != 's-dasha': bad.append((how, z, await g.evaluate(shown)))
                await g.evaluate("() => history.back()"); await g.wait_for_timeout(250)
                if await g.evaluate(shown) != 's-home': bad.append(('back to the home page', await g.evaluate(shown)))
                # turned to a wide window with the menu open: it closes and the list stands beside the page
                await g.click('#bMenu'); await g.set_viewport_size({'width': 1200, 'height': 800}); await g.wait_for_timeout(300)
                w = await g.evaluate("() => { const s = document.querySelector('#side'); return [s.classList.contains('open'), getComputedStyle(s).position, document.querySelector('#main').inert, document.querySelector('#sideQ').getClientRects().length > 0, document.querySelector('#sideX').getClientRects().length > 0]; }")
                if w != [False, 'sticky', False, True, False]: bad.append(('wide', w))
                await g.fill('#sideQ', 'muhurat'); await g.press('#sideQ', 'Enter'); await g.wait_for_timeout(250); z = [await g.evaluate(shown), await g.input_value('#sideQ')]
                if z != ['s-muhurta', '']: bad.append(('search beside the page', z))
                check(not bad, f'2 {lang}: the menu of a phone and the search in it {bad[:3] if bad else f"({len(ids)} pages, 10 subjects)"}'); await c.close()

        if '3' in PARTS:
            rnd = random.Random(311); out = {}
            for lang in LANGS:
                n, bad = 0, []
                for i in range(int(os.environ.get('N', '6'))):
                    la, lo = rnd.uniform(8, 34), rnd.uniform(69, 95); who = person('p1', 'Random Sample', f'{rnd.randint(1935, 2022)}-{rnd.randint(1, 12):02d}-{rnd.randint(1, 28):02d}', f'{rnd.randint(0, 23):02d}:{rnd.randint(0, 59):02d}', lat=round(la, 2), lon=round(lo, 2))
                    c, g = await opened(lang, 'saral', 1280, 900, [who]); await go(g, 's-print'); await g.wait_for_timeout(250)
                    for page in ('A4', 'Letter'):
                        await g.select_option('#prPage', page); await g.wait_for_timeout(250)
                        r = await g.evaluate("""() => { const pg = [...document.querySelectorAll('.op-page')], tb = [...document.querySelectorAll('.op-t')].find(t => t.tHead); return { n: pg.length, over: pg.some(x => x.firstChild.scrollHeight > x.clientHeight), size: parseFloat(getComputedStyle(pg[0].firstChild).fontSize), st: [...tb.tBodies[0].rows].slice(1).map(x => x.cells[6].textContent.trim()), said: document.querySelector('#prCount').textContent }; }""")
                        out[r['n']] = out.get(r['n'], 0) + 1
                        if r['n'] > 2 or r['over'] or r['size'] < 11.7 or len(r['st']) != 9 or not all(r['st']) or not any(len(x) > 1 for x in r['st']): bad.append((who['date'], who['time'], page, r))
                        n += 1
                    await c.close()
                check(not bad, f'3 {lang}: the short print of {n} random births stays within two pages, every planet has its state {bad[:2] if bad else ""}')
            print('     pages:', out)

        if '4' in PARTS:
            for lang in LANGS:
                bad = []
                for w in (360, 412):
                    c, g = await opened(lang, 'saral', w, 800)
                    r = await g.evaluate("() => ({ rows: [...document.querySelector('#homeGrah tbody').rows].map(x => Math.round(x.getBoundingClientRect().height)), dots: [...document.querySelectorAll('#homeGrah .dot')].every(d => { const a = d.getBoundingClientRect(), n = d.nextElementSibling.getBoundingClientRect(); return Math.min(Math.abs(n.left - a.right), Math.abs(a.left - n.right)) < 14; }), over: document.documentElement.scrollWidth - innerWidth })")
                    if len(r['rows']) != 9 or max(r['rows']) > 116 or not r['dots'] or r['over'] > 0: bad.append((w, 'home', r))
                    await go(g, 's-planets'); r = await g.evaluate("() => [...document.querySelector('#tPlanets tbody').rows].map(x => Math.round(x.getBoundingClientRect().height))")
                    if len(r) != 10 or max(r) > 116: bad.append((w, 'planets', r))
                    await c.close()
                check(not bad, f'4 {lang}: the planets on a phone in short lines {bad[:2] if bad else ""}')

        if '5' in PARTS:
            c, g = await opened('hn', 'saral', 390, 800); await go(g, 's-muhurta')
            see = "() => [document.querySelector('#mhWork').value, document.querySelector('#mhGroups').getClientRects().length > 0]"
            a = await g.evaluate(see); await g.click('#bMh'); await g.wait_for_timeout(2500)
            r = await g.evaluate("() => { const t = document.querySelector('.mhres'); return t ? [t.tBodies[0].rows.length, [...t.tHead.rows[0].cells].filter(x => x.getClientRects().length).length, t.scrollWidth <= t.parentNode.clientWidth + 1] : null; }")
            await g.select_option('#mhWork', 'custom'); d = await g.evaluate(see); await g.select_option('#mhWork', 'griha'); e = await g.evaluate(see)
            await g.evaluate("() => __t('setMode23')('expert')"); await g.wait_for_timeout(150); f = await g.evaluate(see)
            check(a == ['vivah', False] and r and r[0] > 5 and r[1] == 3 and r[2] and d == ['custom', True] and e == ['griha', False] and f == ['griha', True], f'5 muhurta: starts with a purpose, short list of dates, the long lists where they belong {(a, r, d, e, f)}'); await c.close()

        if '6' in PARTS:
            for lang in LANGS:
                c, g = await opened(lang, 'saral', 390, 800); await go(g, 's-phala')
                r = await g.evaluate("() => { const t = __t('t'), nm = __t('N')(), ch = __t('chart'), h = [...document.querySelectorAll('#s-phala .srl .s3c h4')].map(x => x.textContent), want = [`${t('lagna')}: ${nm.signs[ch.lagna]}`, `${t('rashi')}: ${nm.signs[ch.moonSign]}`, `${t('nakshatra')}: ${nm.naks[ch.moonNak.index]}`]; return { ok: want.every(w => h.some(x => x.includes(w))), n: h.length, h: h.slice(0, 4), want }; }")
                check(r['ok'] and r['n'] == 14, f'6 {lang}: the life reading begins with lagna, rashi and nakshatra {"" if r["ok"] and r["n"] == 14 else r}'); await c.close()
        if '7' in PARTS:
            tmp = tempfile.mkdtemp(prefix='kundli-rep-')
            for lang in LANGS:
                c, g = await opened(lang, 'saral', 1280, 900); bad = []
                async def got(kind, f):
                    async with g.expect_download(timeout=120000) as d: await g.evaluate("k => { __t('save')(k); }", kind)
                    await (await d.value).save_as(f); return f
                h = await got('html', os.path.join(tmp, f'{lang}.html')); w = await got('docx', os.path.join(tmp, f'{lang}.docx')); await c.close()
                c = await b.new_context(viewport={'width': 390, 'height': 800}, has_touch=True); g2 = await c.new_page(); await g2.goto('file://' + h); await g2.wait_for_timeout(300)
                x = await g2.evaluate("() => ({ over: document.documentElement.scrollWidth - innerWidth, facts: [...document.querySelectorAll('#facts .fact')].map(f => f.querySelector('b').getBoundingClientRect().bottom <= f.querySelector('span').getBoundingClientRect().top + 2), glued: [...document.querySelectorAll('.s3rep .tw')].filter(t => { const k = [...t.children].map(e => e.getClientRects()); for (let i = 1; i < k.length; i++) { const a = k[i - 1][k[i - 1].length - 1], b = k[i][0]; if (a && b && Math.abs(a.top - b.top) < 6 && Math.min(Math.abs(b.left - a.right), Math.abs(a.left - b.right)) < 2) return true; } return false; }).length, planets: document.querySelectorAll('table.pt tbody tr').length })")
                if x['over'] > 0 or len(x['facts']) != 8 or not all(x['facts']) or x['glued'] or x['planets'] != 10: bad.append(('web report', x))
                await c.close(); N = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'; body = ElementTree.fromstring(zipfile.ZipFile(w).read('word/document.xml'))[0]; txt = lambda e: ''.join(t.text or '' for t in e.iter(N + 't')).strip(); last, tables = '', 0
                for e in body:
                    if e.tag == N + 'p':
                        t = txt(e); st = e.find(f'{N}pPr/{N}pStyle'); last = t or last
                        if re.match(r'^•\s*[•✓✗]', t) or re.search(r'\*\*|undefined|NaN|\[object|\{\w+\}', t): bad.append(('mark', t[:60]))
                        if st is not None and st.get(N + 'val') == 'Heading1' and re.search(r'\d\s*[.।۔]\s', t): bad.append(('a sentence as a heading', t[:60]))
                    elif e.tag == N + 'tbl':
                        tables += 1; rows = e.findall(N + 'tr'); cells = [[txt(x) for x in r.findall(N + 'tc')] for r in rows]; grid = [int(x.get(N + 'w')) for x in e.find(N + 'tblGrid')]
                        if any(r.find(f'{N}trPr/{N}cantSplit') is None for r in rows): bad.append(('a row may be cut', last[:40]))
                        if not 9000 <= sum(grid) <= 9700 or min(grid) < 200: bad.append(('widths', last[:40], grid))
                        for i, hd in enumerate(cells[0]):
                            col = [r[i] for r in cells[1:] if len(r) == len(cells[0])]
                            if hd and len(col) > 1 and not any(col): bad.append(('empty column', last[:40], hd))
                            if any(re.search(r'\w \*$', x) for x in col): bad.append(('a star without a word', last[:40], hd))
                        if len(rows) == 4 and len(grid) == 4 and rows[0].find(f'{N}trPr/{N}trHeight') is not None and any(p.find(f'{N}pPr/{N}keepNext') is None for r in rows[:3] for p in r.iter(N + 'p')): bad.append(('a chart may be cut', last[:40]))
                check(not bad and tables > 40, f'7 {lang}: the saved reports: web page on a phone, {tables} tables in Word {bad[:3] if bad else ""}')
        if '8' in PARTS:
            c, g = await opened('hn', 'saral', 390, 800); await go(g, 's-cal'); await g.evaluate("() => { const e = document.querySelector('#calMonth'); e.value = '2027-01'; e.dispatchEvent(new Event('change', { bubbles: true })); }"); await g.wait_for_timeout(600)
            days = await g.evaluate("() => [...document.querySelectorAll('#calOut [data-day]')].map(e => [e.dataset.day, e.querySelector('.cdot').className.match(/d-(\\w+)/)[1], e.querySelector('.dl').textContent])"); bad = []
            for i, (d, k, w) in enumerate(days):
                if i % 2: await g.evaluate("d => { document.querySelector(`#calOut [data-day='${d}']`).click(); }", d)
                else: await g.focus(f"#calOut [data-day='{d}']"); await g.keyboard.press('Enter')
                await g.wait_for_timeout(60); r = await g.evaluate("() => [__t('screen'), document.querySelector('#iDay').value, (document.querySelector('#s-today .srl .s3c').className.match(/s3-(\\w)/) || [])[1], document.querySelector('#s-today .srl h4').textContent, document.querySelector('#s-today .srl .lv').textContent.trim().toLowerCase()]")
                if r[:3] != ['s-today', d, {'good': 'g', 'mid': 'a', 'care': 'r'}[k]] or not r[3].startswith(str(int(d[8:])) + ' ') or not r[4].startswith(w): bad.append((d, k, w, r))
                await go(g, 's-cal')
            check(len(days) == 31 and not bad and len({k for _, k, _ in days}) == 3, f'8 a tap on a day opens that day, with the same word for it {bad[:3]}')
            bad = []
            for sc, f in (('s-today', '#iDay'), ('s-bio', '#bioDate'), ('s-gochar', '#gwDate'), ('s-work', '#wkDate')):
                await go(g, sc); a0 = await g.inner_text(f'#{sc} .srl'); await g.fill(f, '2027-06-10'); await g.wait_for_timeout(600); a1 = await g.inner_text(f'#{sc} .srl')
                if '10 Jun 2027' not in a1 or a0 == a1 or re.search(r'\bAaj (ka|Chandra)|\bAaj:', a1): bad.append((sc, a1[:160]))
            check(not bad, f'8 the card above a date field speaks of the chosen date {bad[:2]}')
            # ten weeks of days in every language: a page of another day never says "today" (Bhadra, Panchak and the eighth Moon are among them), and the word of the day has its colour
            r = await g.evaluate("""() => { const W = { en: /today/i, hn: /\\baaj\\b/i, hi: /आज/, sa: /अद्य/, ta: /இன்று|இன்றைய/, te: /ఇవాళ|ఈ రోజు/, kn: /ಇಂದು|ಇಂದಿನ/, ml: /ഇന്ന്|ഇന്നത്തെ/, ur: /آج/ }, bad = [], P = {}, d = document.createElement('div'); let n = 0, bh = 0;
              for (const l of Object.keys(W)) { P[l] = {}; for (let i = 0; i < 70; i++) { const t = new Date(Date.UTC(2027, 2, 1 + i)).toISOString().slice(0, 10); document.querySelector('#iDay').value = t; d.innerHTML = __t('today23')(__t('ctx23')(l, __t('chart'))); n++; const s = d.textContent, w = d.querySelector('.lv').textContent, k = d.querySelector('.lv').className.match(/lv-(\\w)/)[1]; if (/Bhadra/.test(s)) bh++;
                if (W[l].test(s) || /undefined|\\{\\w\\}/.test(s)) bad.push([l, t, s.match(W[l]) && s.slice(Math.max(0, s.search(W[l]) - 40), s.search(W[l]) + 60)]); if ((P[l][k] = P[l][k] || w) !== w) bad.push([l, t, k, w, P[l][k]]); }
                if (Object.keys(P[l]).length !== 3 || new Set(Object.values(P[l])).size !== 3) bad.push([l, P[l]]); }
              return { n, bh, bad: bad.slice(0, 4), k: bad.length }; }""")
            check(r['n'] == 630 and r['bh'] > 20 and r['k'] == 0, f"8 {r['n']} pages of other days in nine languages never say today; one word for each colour {r['bad'] if r['k'] else ''}")
            # the page of a day: four tables, each row with a word, the time each limb ends; on paper a day takes two pages and a month one
            bad = []
            for l in 'hn,hi,en,sa,ta,te,kn,ml,ur'.split(','):
                await g.evaluate("l => { __t(`ui = '${l}'; applyUI()`); __t('openDay31')('2026-12-29'); }", l); await g.wait_for_timeout(120)
                r = await g.evaluate("() => { const T = [...document.querySelectorAll('#dayOut .pan31 section')].map(s => [...s.querySelectorAll('tr')].map(r => [r.cells[0].textContent.trim(), r.cells[1].textContent.trim()])); return { n: T.map(x => x.length), empty: T.flat().filter(([a, b]) => !a || !b || /undefined|NaN|[{}]/.test(a + b)), tithi: T[0][1][1], dur: T[3][3][1], over: document.documentElement.scrollWidth - innerWidth, head: document.querySelectorAll('#dayOut .pan31 h3').length }; }")
                if r['head'] != 4 or r['n'][0] != 5 or r['n'][1] < 6 or r['n'][2:] != [5, 8] or r['empty'] or '13:25' not in r['tithi'] or '09:20' not in r['dur'] or '23:08' not in r['dur'] or r['over'] > 0: bad.append((l, r))
            await g.evaluate("() => { __t(`ui = 'hn'; applyUI()`); }"); check(not bad, f'8 the page of a day in nine languages: limbs with their end, Moon, month, good and avoided times {bad[:2] if bad else ""}')
            if os.environ.get('BROWSER', 'chromium') == 'chromium':
                from pypdf import PdfReader
                import io
                n = {}
                for sc, btn in (('s-today', '#dayPrint'), ('s-cal', '#calPrint')):
                    await go(g, sc); await g.evaluate("b => { window.print = () => {}; document.querySelector(b).click(); }", btn); n[sc] = len(PdfReader(io.BytesIO(await g.pdf(format='A4', prefer_css_page_size=True))).pages); await g.evaluate("() => window.dispatchEvent(new Event('afterprint'))")
                check(n == {'s-today': 2, 's-cal': 1}, f'8 on paper: a day on two pages, a month on one {n}')
            # the list of a whole year says what its twelve months say, and closes with another year
            await go(g, 's-cal'); await g.click('#calYearB'); await g.wait_for_function("() => document.querySelectorAll('#calYear section').length === 12", timeout=60000)
            r = await g.evaluate("""() => { const li = q => [...document.querySelectorAll(q)].map(x => x.textContent), y = li('#calYear li'), e = document.querySelector('#calMonth'), yr = e.value.slice(0, 4), m = []; for (let k = 1; k <= 12; k++) { e.value = `${yr}-${String(k).padStart(2, '0')}`; e.dispatchEvent(new Event('change', { bubbles: true })); m.push(...[...document.querySelector('#calOut ul.festl').children].map(x => x.textContent)); }
              const open = document.querySelectorAll('#calYear section').length; e.value = `${+yr + 1}-01`; e.dispatchEvent(new Event('change', { bubbles: true })); return { n: y.length, same: JSON.stringify(y) === JSON.stringify(m), open, shut: document.querySelector('#calYear').innerHTML.length, name: document.querySelector('#calYearB').textContent, yr }; }""")
            check(r['n'] > 110 and r['same'] and r['open'] == 12 and r['shut'] == 0 and str(int(r['yr']) + 1) in r['name'], f'8 the fasts and festivals of a whole year: {r}')
            # the match by star alone gives what the full match gives, here for 60 pairs of random births, with the ten porutham
            await go(g, 's-milan'); r = await g.evaluate("""() => { const E = __t, A = E('A'); let s = 1225, bad = [], n = 0; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, mk = () => A.makeChart({ y: 1960 + Math.floor(rnd() * 50), m: 1 + Math.floor(rnd() * 12), d: 1 + Math.floor(rnd() * 28), hh: Math.floor(rnd() * 24), mm: Math.floor(rnd() * 60), ss: 0, tz: 5.5, lat: 28, lon: 77, nodeMode: 'mean', ayan: 'lahiri', rise: 'visible', name: 'x', gender: 'male' }), q = c => c.moonNak.index * 4 + c.moonNak.pada - 1, $ = x => document.querySelector(x);
              const own = [$('#nkB').value, $('#nkG').value], opt = $('#nkB').options.length;
              for (let i = 0; i < 60; i++) { const a = mk(), b = mk(), F = A.milan(a, b), P = E('porutham')(a, b, F.koots); $('#nkB').value = q(a); $('#nkG').value = q(b); $('#nkGo').click(); const o = $('#nkOut'), tot = +o.querySelector('.chip span').textContent, two = [76, 85].includes(q(a)) || [76, 85].includes(q(b)), sc = [...o.querySelectorAll('table.stack tbody tr')].map(t => parseFloat(t.cells[3].textContent)), pm = [...o.querySelectorAll('.mini .pm')].map(x => x.className.slice(-1)).join('');
                n++; if ((!two && (tot !== F.total || sc.join() !== F.koots.map(k => k.score).join())) || pm !== Object.keys(E('t')('pmN')).map(k => P[k]).join('') || /undefined|NaN/.test(o.textContent)) bad.push([q(a), q(b), tot, F.total, pm]); }
              $('#nkG').value = ''; $('#nkGo').click(); const ask = $('#nkOut').textContent; return { n, own, opt, ask, bad: bad.slice(0, 3) }; }""")
            check(r['n'] == 60 and not r['bad'] and r['opt'] == 109 and (r['own'][0] == '') != (r['own'][1] == '') and 0 < len(r['ask']) < 60, f"8 matching by star alone: {r}")
            # a browser without a month field of its own (Firefox, Safari on a computer): the month by its name and the year in two lists
            bad = []
            for sc, f in (('s-cal', '#calMonth'), ('s-eph', '#ephMonth')):
                await g.evaluate("f => { const e = document.querySelector(f); if (e.type === 'month') e.type = 'text'; }", f); await go(g, sc)
                r = await g.evaluate("f => { const e = document.querySelector(f), b = e.nextElementSibling; if (!b.classList.contains('mpick31')) return 'no lists'; const n = b.children[0].options.length; b.children[0].value = '3'; b.children[1].value = '2030'; b.children[1].dispatchEvent(new Event('change', { bubbles: true })); return [n, e.value, e.getClientRects().length, document.querySelector(f).nextElementSibling.children[0].selectedOptions[0].textContent, document.querySelectorAll('.mpick31').length, document.querySelector('#calOut [data-day]').dataset.day, document.documentElement.scrollWidth - innerWidth]; }", f)
                if r[:4] != [12, '2030-03', 0, 'Mar'] or (sc == 's-cal' and r[5] != '2030-03-01') or r[6] > 0: bad.append((sc, r))
            check(not bad, f'8 where the browser has no month field: a list of months and a list of years {bad}')
            # the ghaat chakra of the twelve Moon signs, as astrovachmi.com prints it, and its card in every language
            tb = {'Aries': 'Kartik; tithis 1, 6, 11; day Sunday; nakshatra Magha; 1; Aries; Aries', 'Taurus': 'Margashirsha; tithis 5, 10, 15; day Saturday; nakshatra Hasta; 4; Taurus; Virgo', 'Gemini': 'Ashadh; tithis 2, 7, 12; day Monday; nakshatra Swati; 3; Cancer; Aquarius', 'Cancer': 'Paush; tithis 2, 7, 12; day Wednesday; nakshatra Anuradha; 1; Libra; Leo', 'Leo': 'Jyeshtha; tithis 3, 8, 13; day Saturday; nakshatra Mula; 1; Capricorn; Capricorn', 'Virgo': 'Bhadrapad; tithis 5, 10, 15; day Saturday; nakshatra Shravana; 1; Pisces; Gemini',
                  'Libra': 'Magh; tithis 4, 9, 14; day Thursday; nakshatra Shatabhisha; 4; Virgo; Sagittarius', 'Scorpio': 'Ashwin; tithis 1, 6, 11; day Friday; nakshatra Revati; 1; Scorpio; Taurus', 'Sagittarius': 'Shravan; tithis 3, 8, 13; day Friday; nakshatra Bharani; 1; Sagittarius; Pisces', 'Capricorn': 'Vaishakh; tithis 4, 9, 14; day Tuesday; nakshatra Rohini; 4; Aquarius; Leo', 'Aquarius': 'Chaitra; tithis 3, 8, 13; day Thursday; nakshatra Ardra; 3; Gemini; Sagittarius', 'Pisces': 'Phalgun; tithis 5, 10, 15; day Friday; nakshatra Ashlesha; 4; Leo; Aquarius'}
            r = await g.evaluate("() => { const E = __t, o = {}, bad = []; for (const l of ['en', 'hn', 'hi', 'sa', 'ta', 'te', 'kn', 'ml', 'ur']) for (let s = 0; s < 12; s++) { const X = E('ctx23')(l), c = Object.create(X.c); Object.defineProperty(c, 'moonSign', { value: s }); const k = E('ghatCard31')({ ...X, c }), a = [k.h, k.q1, k.q2, ...k.q4].join(' '); if (/[{}]|undefined|NaN/.test(a) || a.length < 200) bad.push([l, s, a.slice(0, 80)]); if (l === 'en') o[X.S(s)] = k.q2.replace('Month ', '').replace('quarter of the day (prahar) ', '').replace('lagna ', '').replace('Moon in ', '').replace(/\\.$/, ''); } return [o, bad]; }")
            check(r[0] == tb and not r[1], f'8 ghaat chakra: the twelve signs as published, the card in nine languages {[(k, r[0].get(k)) for k in tb if r[0].get(k) != tb[k]][:2]} {r[1][:2]}')
            # fields that stand in one row begin and end at the same height, whatever the length of their labels; no mark is explained that no table uses; the names of the signs stay inside their ring
            bad = []
            for l in ('hn', 'ta', 'ur'):
                for w in (360, 820):
                    c2, g2 = await opened(l, 'expert', w, 800)
                    for s in ('s-new', 's-milan', 's-num', 's-palm', 's-muhurta', 's-print', 's-prashna', 's-ghati', 's-events'):
                        await go(g2, s)
                        for x in await g2.evaluate("() => { const o = []; for (const r of document.querySelector('section.screen:not([hidden])').querySelectorAll('.mhrow,.row2,.row3')) { const f = [...r.children].map(l => l.matches('label') ? l.querySelector('input:not([type=checkbox]),select') : null).filter(e => e && e.getClientRects().length).map(e => [e.id, e.getBoundingClientRect()]); for (let i = 0; i < f.length; i++) for (let j = i + 1; j < f.length; j++) { const a = f[i][1], b = f[j][1]; if (a.top < b.bottom && b.top < a.bottom && (Math.abs(a.top - b.top) > 1.5 || Math.abs(a.height - b.height) > 1.5)) o.push([f[i][0], f[j][0], Math.round(a.height), Math.round(b.height)]); } } return o; }"): bad.append((l, w, s, x))
                    await go(g2, 's-west'); r = await g2.evaluate("() => { const v = document.querySelector('.westw'), o = []; for (const t of v.querySelectorAll('.wsg')) { const b = t.getBBox(), q = v.getScreenCTM().inverse().multiply(t.getScreenCTM()); for (const [x, y] of [[b.x, b.y + b.height * .22], [b.x + b.width, b.y + b.height * .22], [b.x, b.y + b.height * .8], [b.x + b.width, b.y + b.height * .8]]) { const p = new DOMPoint(x, y).matrixTransform(q), d = Math.hypot(p.x - 230, p.y - 230); if (d > 224 || d < 188) o.push([t.textContent, Math.round(d)]); } } return o; }")
                    if r: bad.append((l, w, 's-west', r[:3]))
                    for s in ('s-charts', 's-transit'):
                        await go(g2, s); r = await g2.evaluate("() => (document.querySelector('section.screen:not([hidden])').innerText.match(/(^|[\\s(·])\\* ?(=|[^\\s\\d])[^\\n]{0,20}/g) || [])")
                        if r: bad.append((l, w, s, r[:2]))
                    await c2.close()
            check(not bad, f'8 fields of a row line up, the sign names stay in their ring, no unused mark is explained {bad[:4] if bad else ""}')
            await go(g, 's-num'); n0 = await g.locator('#s-num .srl .s3c').count()
            for f, v in (('#nmMob', '9876543211'), ('#nmHouse', '42'), ('#nmVeh', 'HR26 AB 1235'), ('#nmPName', 'Bina'), ('#nmPDob', '1992-05-05'), ('#nmCmp', '9811111111\n9822222222')): await g.fill(f, v)
            await g.click('#nmGo'); await g.wait_for_timeout(400); r = await g.evaluate("() => [...document.querySelectorAll('#s-num .srl .s3c')].slice(1, 6).map(e => [e.querySelector('h4').textContent, (e.querySelector('.lv') || { textContent: '' }).textContent, e.innerText.length])")
            check(await g.locator('#s-num .srl .s3c').count() == n0 + 5 and all(x[1] and x[2] > 60 for x in r[:4]) and 'Bina' in r[3][0] and await g.evaluate("() => document.querySelector('#s-num .srl').getBoundingClientRect().top < 200"), f'8 the numerology form is answered in the simple view: mobile, house, vehicle, partner, a list to choose from {r}')
            # the wedding days that drikpanchang.com gives for New Delhi in 2026 (20 November here is the night of Dev Uthani Ekadashi itself, a day good in itself) and the 96 of 2027
            pub = {2: [5, 6, 8, 10, 12, 14, 19, 20, 21, 24, 25, 26], 3: [2, 3, 4, 7, 8, 9, 11, 12], 4: [15, 20, 21, 25, 26, 27, 28, 29], 5: [1, 3, 5, 6, 7, 8, 13, 14], 6: [21, 22, 23, 24, 25, 26, 27, 29], 7: [1, 6, 7, 11], 11: [20, 21, 24, 25, 26], 12: [2, 3, 4, 5, 6, 11, 12]}
            pub27 = {1: [15, 18, 19, 20, 24, 26, 27, 30, 31], 2: [2, 3, 9, 10, 11, 14, 15, 21, 22, 25, 26, 27, 28], 3: [1, 2, 3, 4, 9, 10, 14], 4: [18, 19, 21, 23, 24, 25, 26, 27, 28], 5: [4, 7, 9, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 30, 31], 6: [1, 5, 9, 10, 11, 12, 13, 15, 16, 17, 19, 20, 21, 26, 27, 28], 7: [1, 7, 8, 9, 11, 12], 11: [10, 11, 15, 16, 20, 21, 23, 24, 25, 26, 29], 12: [2, 7, 8, 9, 12, 13, 14]}
            async def found(work, a, z, season=True):
                await g.evaluate("([w, a, z, s]) => { const e = document.querySelector('#mhWork'); e.value = w; e.dispatchEvent(new Event('change', { bubbles: true })); document.querySelector('#mhFrom').value = a; document.querySelector('#mhTo').value = z; document.querySelector('#mhPlace').value = 'New Delhi, Delhi'; document.querySelector('#mhSeason').checked = s; document.querySelector('#mhOut').innerHTML = ''; document.querySelector('#bMh').click(); }", [work, a, z, season])
                await g.wait_for_function("() => { const o = document.querySelector('#mhOut'); return o.querySelector('table') || (o.textContent.length > 60 && !o.textContent.includes('…')); }", timeout=60000)
                return await g.evaluate("() => ({ days: [...document.querySelectorAll('#mhOut tbody tr')].map(r => r.cells[0].textContent.trim()), skip: [...document.querySelectorAll('.mhskip li')].map(x => x.textContent), own: [...document.querySelectorAll('.mhself li')].map(x => x.textContent), text: document.querySelector('#mhOut').textContent })")
            await go(g, 's-muhurta'); mon = {m: i + 1 for i, m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())}
            y = await found('vivah', '2026-01-01', '2026-12-31'); ds = [(mon[d.split()[1][:3]], int(d.split()[0])) for d in y['days']]; out = sorted({d for d in ds if d[1] not in pub.get(d[0], [])})
            names = ['Kharmas', 'Shukra asta', 'Holashtak', 'Kharmas', 'Adhik maas', 'Guru asta', 'Chaturmas', 'Kharmas']
            check(len(set(ds)) > 18 and not out and [x.split(': ')[1].split(' (')[0] for x in y['skip']] == names, f"8 weddings 2026: {len(set(ds))} days, all of them in the published list, {len(y['skip'])} stretches left out {out[:5] if out else ''}{'' if [x.split(': ')[1].split(' (')[0] for x in y['skip']] == names else y['skip']}")
            y = await found('vivah', '2027-01-01', '2027-12-31'); ds = {(mon[d.split()[1][:3]], int(d.split()[0])) for d in y['days']}; out = sorted(d for d in ds if d[1] not in pub27.get(d[0], []))
            check(sum(map(len, pub27.values())) == 96 and len(ds) > 25 and not out and '1 Jan 2027 – 14 Jan 2027: Kharmas' in y['skip'][0] and 'Magha aur Mula ka pehla charan aur Revati ka aakhri charan' in y['text'] and 'Somvar, Budhvar, Guruvar, Shukravar' in y['text'], f'8 weddings 2027: {len(ds)} days, all of them among the 96 published ones; the joint quarters and the weekdays are explained {out[:5] if out else ""}')
            # house warming: the days published for New Delhi in 2026 (lists after Drik Panchang); this list is the stricter one, with no day of its own
            pub = {2: [6, 11, 19, 20, 21, 25, 26], 3: [4, 5, 6, 9, 13, 14], 4: [20], 5: [4, 8, 13], 6: [24, 26, 27], 7: [1, 2, 6], 11: [11, 14, 20, 21, 25, 26], 12: [2, 3, 4, 11, 12, 18, 19, 30]}
            y = await found('griha', '2026-01-01', '2026-12-31'); ds = {(mon[d.split()[1][:3]], int(d.split()[0])) for d in y['days']}; out = sorted(d for d in ds if d[1] not in pub.get(d[0], []))
            check(len(ds) > 6 and not out, f'8 house warming 2026: {len(ds)} days, all of them in the published list {out[:5] if out else ""}')
            # 2027 after astroyogi.com: only Magha, Phalguna, Vaishakha, Jyeshtha, Kartika and Margashirsha, counted from new moon to new moon
            pub = {1: [1], 2: [10, 11, 15, 22, 24, 25, 27], 3: [3, 4, 10, 11, 15, 22, 24, 26, 27, 31], 4: [1], 5: [7, 8, 15, 17, 20, 21, 24, 31], 6: [5, 14, 16, 21, 26], 11: [1, 4, 5, 10, 11, 12, 15, 22], 12: [2, 8, 9, 13, 22]}
            y = await found('griha', '2027-01-01', '2027-12-31'); ds = {(mon[d.split()[1][:3]], int(d.split()[0])) for d in y['days']}; out = sorted(d for d in ds if d[1] not in pub.get(d[0], [])); sk = [x.split(': ')[1].split(' (')[0] for x in y['skip']]
            check(len(ds) > 12 and not out and sk == ['Kharmas', 'Paush maas', 'Kharmas', 'Chaitra maas', 'Ashadh maas', 'Chaturmas', 'Kharmas'] and 'pehla charan' not in y['text'], f'8 house warming 2027: {len(ds)} days, all of them in the published list, {sk} {out[:5] if out else ""}')
            # a work of the day starts with the box 'daytime only'; a mundan has no hour of the night and no day of Chaitra (the six days named are those on which published lists agree)
            y = await found('mundan', '2027-01-01', '2027-12-31'); r = [await g.is_checked('#mhDayOnly'), await g.evaluate("() => [...document.querySelectorAll('#mhOut tbody tr')].map(r => r.cells[1].textContent.trim()).filter(x => { const [a, b] = x.split(' – ').map(z => +z.slice(0, 2)); return !(a >= 5 && b <= 19 && b >= a); })")]
            await g.select_option('#mhWork', 'vivah'); r.append(await g.is_checked('#mhDayOnly')); ds = {(mon[d.split()[1][:3]], int(d.split()[0])) for d in y['days']}
            check(r == [True, [], False] and {(1, 15), (1, 20), (3, 11), (6, 7), (6, 14), (7, 5)} <= ds and not [d for d in ds if (3, 15) <= d <= (5, 6) or d[0] in (8, 9, 10, 11, 12)], f'8 mundan 2027: by day only, {len(ds)} days, none in Kharmas, Chaitra or Dakshinayan {sorted(ds)} {r}')
            # a whole year of vehicle days: the list goes on to December, Pitru Paksha is left out, and the days that are good in themselves are named
            y = await found('vahan', '2026-01-01', '2026-12-31'); ds = {(mon[d.split()[1][:3]], int(d.split()[0])) for d in y['days']}; sk = [x.split(': ')[1].split(' (')[0] for x in y['skip']]
            check({m for m, _ in ds} >= {1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12} and not [d for d in ds if (9, 27) <= d <= (10, 9)] and 'Pitru Paksha' in sk and [' '.join(x.split()[:3]) for x in y['own']] == ['19 Apr 2026', '20 Oct 2026', '6 Nov 2026'], f"8 vehicle days 2026: {len(ds)} days in {len({m for m, _ in ds})} months, {sk}, {y['own']}")
            x1 = await found('vivah', '2026-12-17', '2027-01-13'); x2 = await found('vivah', '2026-12-17', '2027-01-13', False); x3 = await found('yatra', '2026-12-17', '2027-01-13')
            check(not x1['days'] and 'samay 15 Jan 2027 se' in x1['text'] and len(x1['skip']) == 1 and len(x2['days']) > 3 and not x2['skip'] and len(x3['days']) > 3 and not x3['skip'], f"8 Kharmas: no wedding day, the next open day is named; the box brings them back; a journey is free {len(x1['days'])} {len(x2['days'])} {len(x3['days'])}")
            r = await g.evaluate("""N => { const E = __t; let s = 20261224; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, ri = (a, b) => a + Math.floor(rnd() * (b - a + 1)), A = E('A'), bad = []; let n = 0, lords = 0;
              const plain = h => { const d = document.createElement('div'); d.innerHTML = h; return d; };
              for (let i = 0; i < N; i++) { const inp = { y: ri(1935, 2024), m: ri(1, 12), d: ri(1, 28), hh: ri(0, 23), mm: ri(0, 59), ss: 0, tz: 5.5, lat: ri(8, 34) + rnd(), lon: ri(69, 95) + rnd(), nodeMode: 'mean', ayan: 'lahiri', rise: 'visible', name: 'x', gender: rnd() < .5 ? 'male' : 'female' };
                const c = A.makeChart(inp), X = E('ctx23')('en', c), SB = E('SB23'), id = JSON.stringify([inp.y, inp.m, inp.d, inp.hh, inp.mm]); n++;
                const p1 = plain(SB['s-planets'](X)).querySelectorAll('.s3q')[1].textContent, p2 = plain(SB['s-bala'](X)).querySelectorAll('.s3q')[1].textContent, a = p1.match(/Strong: .*? Weak: .*?\\./), b = p2.match(/Strong: .*? Weak: .*?\\./); if (!a || !b || a[0] !== b[0]) bad.push([id, 'strength', a && a[0], b && b[0]]);
                const H = [...plain(E('bhava23')(X)).querySelectorAll('.s3c')].map(e => e.textContent); for (const k of E('AREA23')) { const z = E('area23')(c, k), it = z.items.find(q => q[1] === 'lord'); if (!it || !it[0]) continue; lords++; const t = E('lordLine23')(X, it[2], it[3], it[0]); if (!H.some(h => h.toLowerCase().includes(t.toLowerCase()))) bad.push([id, k, t]); }
                const g = E('gems23')(X); for (const [p] of g.X) if (E('kind23')(c, p) === 'good') bad.push([id, 'gem refused to a helper', p]);
                const T = E('gemTri31')(X); if (T.q2.length !== 3 || /[{}]|undefined/.test([T.h, T.q1, ...T.q2, T.q4].join(' '))) bad.push([id, 'three stones', T.q2]);
                const nm = E('naam31')(X), own = nm.q2[0].match(/"(.+?)"/)[1], rest = nm.q2[1].split(': ')[1].replace(/\\.$/, '').split(', '); if (rest.length !== 3) bad.push([id, 'letters', own, rest]); }
              return { n, lords, bad: bad.slice(0, 5), k: bad.length }; }""", int(os.environ.get('N8') or 250))
            check(r['n'] >= 40 and r['lords'] > 4 * r['n'] and r['k'] == 0, f"8 {r['n']} random births: the same words about strength, rulers and gems on every page ({r['lords']} rulers) {r['bad'] if r['k'] else ''}"); await c.close()
        if '9' in PARTS:
            for look in ('light', 'dark'):
                for view in VIEWS:
                    c, g = await opened('hn', view, 390, 800, look=look); bad = {}
                    for s in ['s-home'] + await g.evaluate(ids_js):
                        await go(g, s)
                        if s in PRESS: await g.evaluate(PRESS[s]); await g.wait_for_timeout(WAIT.get(s, 300))
                        for x in await g.evaluate(SEEN): bad.setdefault((s, x[0]), x)
                    check(not bad, f'9 {look} {view}: every text of every page can be read against its ground {list(bad.items())[:4] if bad else ""}'); await c.close()
        check(not errs, f'no page errors {errs[:3]}'); await b.close()
    print(f'\n{len(passes)} ok, {len(fails)} failed'); sys.exit(1 if fails else 0)
asyncio.run(main())
