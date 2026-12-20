"""2.2.0 on a phone, in a real browser with phone emulation (Chromium as a Pixel 7 by default; BROWSER=webkit runs it as
an iPhone 13 in WebKit, the engine of every iPhone browser; BROWSER=firefox at phone size). Profiles are made-up people.

  1  Every screen in every language (Hinglish, Hindi, English, Sanskrit, Tamil, Telugu, Kannada, Malayalam, Urdu) fits the
     phone: the page never scrolls sideways, and nothing sticks out of the screen unless it sits in a box that scrolls
     sideways on its own (wide tables), and no script error; 1b the same with the phone turned sideways and on a 320 px phone;
     1c the same after each button that brings out results or other views (milan, prashna, worksheet, styles, tabs, months)
  2  The home tiles reach every 2.2.0 screen, and a tap on a tile opens it
  3  A kundli without a birth time is made with taps on the form
  4  Hast rekha with a finger: a line drawn with touch is kept and the page does not scroll while drawing (Chromium sends real
     touch input; the other engines draw with the mouse)
  5  The app lock on a phone: the password box fits the screen, and after a reload the lock screen covers it all and opens
  6  Two kundlis side by side stack one above the other on a phone; the one-page print preview fits the screen width
Run:  python tests/mobile_220_browser_test.py
"""
import asyncio, os, re, sys, tempfile
from playwright.async_api import async_playwright

ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixtures', 'palm-synthetic.png')
fails, passes = [], []
def check(ok, msg):
    (passes if ok else fails).append(msg); print(('ok   ' if ok else 'FAIL ') + msg)

def test_page():
    html = open(os.path.join(ROOT, os.environ.get('APP', 'index.html')), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}'), 'app block end not found'
    hook = "\nwindow.__t = { get chart() { return chart; }, get screen() { return screen; }, fn(n) { try { return eval(n); } catch (e) { return undefined; } } };\n"
    js = js[:-1] + hook + '}'
    d = tempfile.mkdtemp(prefix='kundli-220mobile-'); f = os.path.join(d, 'index.html')
    open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):])
    return 'file://' + f

def person(pid, name, gender, date, time, place, lat, lon, **kw):
    p = dict(place=place, lat=lat, lon=lon, tz=5.5, zone='Asia/Kolkata', node='mean', ayan='lahiri', rise='visible')
    p.update(kw); p.update(id=pid, name=name, gender=gender, date=date, time=time); return p
PEOPLE = [person('pA', 'Arjunraj Testperson', 'male', '1988-08-08', '08:08', 'Jaipur', 26.91, 75.79, group='Parivar'),
          person('pB', 'Bhavika Samplename', 'female', '1991-01-19', '19:45', 'Lucknow', 26.85, 80.95, group='Parivar'),
          person('pC', 'Chirag Fictional', 'male', '1979-11-30', '12:00', 'Patna', 25.59, 85.14, tu=True)]
LANGS = ['hn', 'hi', 'en', 'sa', 'ta', 'te', 'kn', 'ml', 'ur']
NEW_SCREENS = ['s-bhrigu', 's-west', 's-palm', 's-work', 's-print', 's-side']   # Kalachakra is a part of the Dasha screen
# the buttons that bring out more on a screen (results, other tabs and styles): each is pressed and the screen must still fit
ACTS = {
  's-home': ['[data-hm="pro"]', '[data-hm="simple"]'], 's-prashna': ['#bKpq'], 's-sbc': ['[data-sbc="now"]', '[data-sbc="both"]'],
  's-charts': ['[data-degt]', '[data-outert]', '[data-style="south"]', '[data-style="east"]', '[data-style="north"]'],
  's-west': ['[data-hs="E"]', '[data-hs="W"]', '[data-hs="P"]'], 's-work': ['#wkGo'], 's-dasha': ['#dAtGo'],
  's-palm': ['[data-ptab="1"]', '[data-ptab="2"]', '[data-ptab="3"]', '[data-ptab="0"]', '[data-phelp]', '[data-pmode="mark"]'],
  's-bhrigu': ['#bcpMore'], 's-milan': ['#compGo'], 's-qa': ['#s-qa [data-q]'], 's-gochar': ['#gwM2', '#gwD2'], 's-events': ['#s-events [data-rc]'],
  's-num': ['#nmGo'], 's-cal': ['#calNext', '#calNext'], 's-eph': ['#ephNext'],
  's-khagol': ['#s-khagol [data-kh]:nth-of-type(1)', '#s-khagol [data-kh]:nth-of-type(2)', '#s-khagol [data-kh]:nth-of-type(3)', '#s-khagol [data-kh]:nth-of-type(4)'],
  's-upay': ['#s-upay [data-upp="Saturn"]'], 's-ppf': ['#s-ppf [data-upp="Rahu"]'], 's-privacy': ['#bKbHelp'],
}

# elements that stick out of the screen with no box around them that scrolls or clips sideways
# the width of the page's own box: a phone browser that is told the page is for phones (Chromium) reports a larger innerWidth
# when something is wider than the screen, so innerWidth would hide the very thing being looked for
CUT = r"""() => { const W = document.documentElement.clientWidth, out = [];
  // only a box that scrolls sideways is fine: a box that clips would hide the part that sticks out
  const clips = e => { for (let a = e.parentElement; a && a !== document.body; a = a.parentElement) { const o = getComputedStyle(a).overflowX; if (o === 'auto' || o === 'scroll') return true; } return false; };
  const scr = document.querySelector('.screen:not([hidden])'); if (!scr) return ['no screen'];
  for (const e of scr.querySelectorAll('*')) { if (e.closest('svg') && e.tagName.toLowerCase() !== 'svg') continue; const r = e.getBoundingClientRect(); if (!r.width || !r.height) continue;
    const cs = getComputedStyle(e); if (cs.visibility === 'hidden' || cs.position === 'fixed') continue;
    if ((r.right > W + 1 || r.left < -1) && !clips(e)) { out.push(`${e.tagName.toLowerCase()}${e.id ? '#' + e.id : ''}${e.className && typeof e.className === 'string' ? '.' + e.className.split(' ')[0] : ''} ${Math.round(r.left)}..${Math.round(r.right)}`); if (out.length > 2) break; } }
  return out; }"""

async def main():
    PAGE = test_page()
    kind = os.environ.get('BROWSER', 'chromium')
    async with async_playwright() as p:
        b = await getattr(p, kind).launch()
        phone = dict(p.devices['iPhone 13' if kind == 'webkit' else 'Pixel 7'])
        if kind == 'firefox': phone.pop('is_mobile', None)
        ctx = await b.new_context(**phone, timezone_id='Asia/Kolkata', accept_downloads=True)
        await ctx.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body='{"results":[]}'))
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await pg.goto(PAGE); await pg.wait_for_timeout(500)
        W = await pg.evaluate('document.documentElement.clientWidth')
        print(f'{kind} at {W} px wide')

        # 1 every screen, every language
        wide, cut, screens = [], [], []
        for lang in LANGS:
            await pg.evaluate("([pp, l]) => localStorage.setItem('kundli-maker-v1', JSON.stringify({ profiles: pp, curId: 'pA', ui: l }))", [PEOPLE, lang])
            await pg.reload(); await pg.wait_for_timeout(700)
            if not screens: screens = await pg.evaluate("() => [...document.querySelectorAll('section.screen')].map(s => s.id)")
            for sc in screens:
                await pg.evaluate("s => __t.fn('go')(s)", sc); await pg.wait_for_timeout(120)
                sw = await pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                if sw > 1: wide.append(f'{lang}:{sc} +{sw}px')
                c = await pg.evaluate(CUT)
                if c: cut.append(f'{lang}:{sc} {c}')
        check(not wide, f'1 no screen scrolls sideways, {len(screens)} screens x {len(LANGS)} languages ({wide[:4]})')
        check(not cut, f'1 nothing sticks out of the screen outside a sideways-scrolling box ({len(cut)}: {cut[:4]})')

        # 1c results and other views: every button in ACTS pressed in turn, in English and Urdu
        bad3, n3, gone = [], 0, []
        for lang in ['en', 'ur']:
            await pg.evaluate("([pp, l]) => localStorage.setItem('kundli-maker-v1', JSON.stringify({ profiles: pp, curId: 'pA', ui: l }))", [PEOPLE, lang])
            await pg.reload(); await pg.wait_for_timeout(700)
            for sc, acts in ACTS.items():
                await pg.evaluate("s => __t.fn('go')(s)", sc); await pg.wait_for_timeout(400)
                for a in acts:
                    if not await pg.evaluate("q => { const e = document.querySelector(q); if (!e || !e.getBoundingClientRect().width) return false; e.click(); return true; }", a): gone.append(f'{lang}:{a}'); continue
                    await pg.wait_for_timeout(300); n3 += 1
                    sw = await pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth"); c = await pg.evaluate(CUT)
                    if sw > 1 or c: bad3.append(f'{lang}:{sc} after {a}: +{sw}px {c[:3]}')
                    await pg.evaluate("() => { const d = document.querySelector('dialog[open]'); if (d) d.close(); }")
        check(not bad3 and not gone and n3 == 2 * sum(len(v) for v in ACTS.values()), f'1c {n3} buttons that show results or other views, pressed on the phone: every screen still fits ({bad3[:3]}; not found {gone[:3]})')

        # 1b the phone turned sideways, and the narrowest phone (320 px), in Hinglish, Tamil, Telugu, Malayalam and Urdu
        for dev in ['iPhone 13 landscape' if kind == 'webkit' else 'Pixel 7 landscape', 'iPhone SE']:
            d2 = dict(p.devices[dev]); d2.pop('default_browser_type', None)
            if kind == 'firefox': d2.pop('is_mobile', None)
            c2 = await b.new_context(**d2, timezone_id='Asia/Kolkata')
            await c2.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body='{"results":[]}'))
            p2 = await c2.new_page(); p2.on('pageerror', lambda e: errs.append(str(e)))
            await p2.goto(PAGE); w2 = await p2.evaluate('document.documentElement.clientWidth'); wide2, cut2 = [], []
            for lang in ['hn', 'ta', 'te', 'ml', 'ur']:
                await p2.evaluate("([pp, l]) => localStorage.setItem('kundli-maker-v1', JSON.stringify({ profiles: pp, curId: 'pA', ui: l }))", [PEOPLE, lang])
                await p2.reload(); await p2.wait_for_timeout(700)
                for sc in screens:
                    await p2.evaluate("s => __t.fn('go')(s)", sc); await p2.wait_for_timeout(100)
                    sw = await p2.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    if sw > 1: wide2.append(f'{lang}:{sc} +{sw}px')
                    c = await p2.evaluate(CUT)
                    if c: cut2.append(f'{lang}:{sc} {c[:3]}')
            check(not wide2 and not cut2, f'1b {dev} ({w2} px wide): {len(screens)} screens x 5 languages fit, nothing sticks out ({wide2[:3]} {cut2[:3]})')
            await c2.close()
        check(not errs, f'1 no script errors ({errs[:2]})')

        # 2 home tiles to the new screens
        await pg.evaluate("pp => localStorage.setItem('kundli-maker-v1', JSON.stringify({ profiles: pp, curId: 'pA', ui: 'en' }))", PEOPLE)
        await pg.reload(); await pg.wait_for_timeout(700)
        await pg.evaluate("() => __t.fn('go')('s-home')"); await pg.wait_for_timeout(200)
        have = await pg.evaluate("ids => ids.filter(i => document.querySelector(`#tiles [data-go=\"${i}\"]`))", NEW_SCREENS)
        check(have == NEW_SCREENS, f'2 the home tiles include every new screen ({have})')
        opened = []
        for sc in NEW_SCREENS:
            await pg.evaluate("() => __t.fn('go')('s-home')"); await pg.wait_for_timeout(150)
            t = pg.locator(f'#tiles [data-go="{sc}"]'); await t.scroll_into_view_if_needed(); await t.tap(); await pg.wait_for_timeout(350)
            if await pg.evaluate("() => __t.screen") == sc: opened.append(sc)
        check(opened == NEW_SCREENS, f'2 a tap on each tile opens its screen ({opened})')
        await pg.tap('#bottom [data-go="s-dasha"]'); await pg.wait_for_timeout(500)
        kc = await pg.evaluate("() => { const e = document.getElementById('kcOut'); const t = e && e.querySelector('table'); return [__t.screen, e ? e.querySelectorAll('tr').length : 0, t ? Math.round(getComputedStyle(t.parentElement).overflowX === 'auto' ? 0 : t.getBoundingClientRect().right - document.documentElement.clientWidth) : -1]; }")
        check(kc[0] == 's-dasha' and kc[1] > 8 and kc[2] <= 1, f'2 the bottom bar opens Dasha, with the Kalachakra table on the phone ({kc})')
        bb = await pg.evaluate("() => { const r = document.getElementById('bottom').getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), innerHeight, r.width]; }")
        check(bb[1] <= bb[2] + 1 and bb[1] - bb[0] >= 50 and bb[3] >= W - 1, f'2 the bottom bar sits at the foot of the screen ({bb})')

        # 3 a kundli without a birth time, with taps
        await pg.tap('#bNewTop'); await pg.wait_for_timeout(150)
        await pg.fill('#iName', 'Tapwala Testnaam'); await pg.fill('#iDate', '1995-03-14')
        await pg.type('#iPlace', 'Delhi', delay=5); await pg.wait_for_timeout(150); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(150)
        await pg.locator('#iTu').scroll_into_view_if_needed(); await pg.tap('#iTu'); await pg.wait_for_timeout(100)
        await pg.locator('#f button[type=submit]').scroll_into_view_if_needed(); await pg.tap('#f button[type=submit]'); await pg.wait_for_timeout(900)
        st = await pg.evaluate("() => { const s = JSON.parse(localStorage.getItem('kundli-maker-v1')); const q = s.profiles.find(x => x.name === 'Tapwala Testnaam'); return q ? !!q.tu : null; }")
        await pg.tap('#bottom [data-go="s-dasha"]'); await pg.wait_for_timeout(500)
        ban = await pg.evaluate("() => document.querySelectorAll('#s-dasha .tuban').length")
        check(st is True and ban > 0, f'3 saved without a time, and the Dasha screen says how far its dates can move (tu={st}, notes {ban})')

        # 4 hast rekha with a finger
        await pg.evaluate("() => { const s = JSON.parse(localStorage.getItem('kundli-maker-v1')); s.curId = 'pA'; localStorage.setItem('kundli-maker-v1', JSON.stringify(s)); }")
        await pg.reload(); await pg.wait_for_timeout(700)
        await pg.evaluate("() => __t.fn('go')('s-palm')"); await pg.wait_for_timeout(300)
        await pg.set_input_files('#palmFile', FIX); await pg.wait_for_timeout(900)
        await pg.tap('[data-pline="life"]'); await pg.wait_for_timeout(100)
        await pg.evaluate("() => document.querySelector('#palmCv').scrollIntoView({ block: 'center' })"); await pg.wait_for_timeout(250)
        x0, y0, wc, hc = await pg.evaluate("() => { const r = document.querySelector('#palmCv').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
        check(wc <= W + 1 and wc > W * 0.6, f'4 the palm photo fits the phone width ({wc:.0f} of {W} px)')
        pts = [(x0 + wc * (0.3 + 0.012 * i), y0 + hc * (0.4 + 0.035 * i)) for i in range(12)]
        sy0 = await pg.evaluate('scrollY')
        if kind == 'chromium':
            cdp = await ctx.new_cdp_session(pg)
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': pts[0][0], 'y': pts[0][1]}]})
            for q in pts[1:]:
                await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': q[0], 'y': q[1]}]}); await pg.wait_for_timeout(16)
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        else:
            await pg.mouse.move(*pts[0]); await pg.mouse.down()
            for q in pts[1:]: await pg.mouse.move(*q, steps=3)
            await pg.mouse.up()
        await pg.wait_for_timeout(200)
        n = await pg.evaluate("() => { const t = __t.fn('PALM').tr.life; return t ? (Array.isArray(t[0]) ? t.flat().length : t.length) : 0; }")
        sy1 = await pg.evaluate('scrollY')
        check(n >= 6, f'4 the line drawn with {"a finger" if kind == "chromium" else "the mouse"} is kept ({n} points)')
        check(abs(sy1 - sy0) < 2, f'4 the page does not scroll while drawing ({sy0} -> {sy1})')

        # 5 the app lock on a phone
        await pg.evaluate("() => __t.fn('go')('s-privacy')"); await pg.wait_for_timeout(300)
        await pg.locator('#lockCard [data-lk=on]').scroll_into_view_if_needed(); await pg.tap('#lockCard [data-lk=on]'); await pg.wait_for_timeout(250)
        box = await pg.evaluate("() => { const d = document.querySelector('.pwov .pwbox') || document.querySelector('.pwov > *'); const r = d.getBoundingClientRect(); return [r.left, r.right, r.top, r.bottom, document.documentElement.clientWidth, innerHeight]; }")
        check(box[0] >= -1 and box[1] <= box[4] + 1 and box[2] >= -1 and box[3] <= box[5] + 1, f'5 the password box fits the screen ({[round(v) for v in box]})')
        await pg.fill('.pwov #pw1', 'mobile-lock-55'); await pg.fill('.pwov #pw2', 'mobile-lock-55'); await pg.tap('.pwov #pwOk')
        for _ in range(40):
            await pg.wait_for_timeout(100)
            if not await pg.is_visible('.pwov'): break
        await pg.reload(); await pg.wait_for_timeout(900)
        g = await pg.evaluate("() => { const o = document.querySelector('.pwov.gate'); if (!o) return null; const r = o.getBoundingClientRect(); return [r.left, r.top, r.width, r.height, innerWidth, innerHeight]; }")
        check(g is not None and g[2] >= g[4] - 1 and g[3] >= g[5] - 1, f'5 after a reload the lock screen covers the whole phone screen ({g})')
        await pg.fill('.pwov #pw1', 'mobile-lock-55'); await pg.tap('.pwov #pwOk')
        for _ in range(40):
            await pg.wait_for_timeout(100)
            if not await pg.is_visible('.pwov'): break
        nm = await pg.evaluate("() => __t.fn('profiles').length")
        check(not await pg.is_visible('.pwov') and nm >= 4, f'5 the right password opens it with every kundli ({nm})')
        await pg.evaluate("() => __t.fn('go')('s-privacy')"); await pg.wait_for_timeout(300)
        await pg.locator('#lockCard [data-lk=off]').scroll_into_view_if_needed(); await pg.tap('#lockCard [data-lk=off]'); await pg.wait_for_timeout(250)
        await pg.fill('.pwov #pw1', 'mobile-lock-55'); await pg.tap('.pwov #pwOk')
        for _ in range(40):
            await pg.wait_for_timeout(100)
            if not await pg.is_visible('.pwov'): break
        plain = await pg.evaluate("() => { const s = JSON.parse(localStorage.getItem('kundli-maker-v1')); return !!(s.profiles && s.profiles.length) && !s.lock; }")
        check(plain, '5 turned off again: the kundlis are stored as before')

        # 6 side by side and the print preview
        await pg.evaluate("() => __t.fn('go')('s-side')"); await pg.wait_for_timeout(500)
        c = await pg.evaluate("() => [...document.querySelectorAll('#s-side svg')].slice(0, 2).map(s => { const r = s.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; })")
        check(len(c) == 2 and c[1][1] >= c[0][3] - 1 and all(r[2] <= W + 1 and r[0] >= -1 for r in c), f'6 side by side: the two charts stack and fit ({c})')
        # chart labels big enough to read on a phone (the chart screens and side by side)
        small = []
        for sc in ['s-home', 's-charts', 's-side', 's-vargas']:
            await pg.evaluate("s => __t.fn('go')(s)", sc); await pg.wait_for_timeout(500)
            fs = await pg.evaluate("sc => [...document.querySelectorAll(`#${sc} svg`)].filter(s => s.getBoundingClientRect().width > 100 && s.querySelector('tspan.pc')).map(s => { const t = s.querySelector('tspan.pc'), vb = s.viewBox.baseVal.width || s.getBoundingClientRect().width; return +(parseFloat(getComputedStyle(t).fontSize) * s.getBoundingClientRect().width / vb).toFixed(1); })", sc)
            if not fs or min(fs) < 9: small.append(f'{sc}: {fs[:4]}')
        check(not small, f'6 chart labels are at least 9 px on the phone ({small})')
        await pg.evaluate("() => __t.fn('go')('s-print')"); await pg.wait_for_timeout(700)
        pr = await pg.evaluate("() => { const e = document.querySelector('#s-print .op-wrap') || document.querySelector('#s-print .op-page'); const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right), document.documentElement.clientWidth]; }")
        check(pr[0] >= -1 and pr[1] <= pr[2] + 1, f'6 the one-page preview fits the screen width ({pr})')
        check(not errs, f'no script errors ({errs[:2]})')
        await b.close()
    print(f'\n{len(passes)} passed, {len(fails)} failed')
    sys.exit(1 if fails else 0)

asyncio.run(main())
