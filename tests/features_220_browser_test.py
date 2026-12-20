"""2.2.0 features in a real browser (Chromium by default; BROWSER=firefox or webkit for the others):
  1  Kalachakra dasha in the Dasha screen and the Bhrigu screen (Bhrigu Bindu, Bhrigu Chakra Paddhati)
  2  Uranus, Neptune, Pluto: off by default, then in the birth chart and the planet table; the Western wheel with aspects
  3  Birth time not known: saved without a time, read from the Moon sign, screens that need the time say so
  4  Hast rekha: a synthetic palm photo, lines traced and points marked with the mouse, answers filled from the tracing,
     the reading, saving with the kundli and reading back; the AI request carries the photo
Run:  python tests/features_220_browser_test.py
"""
import asyncio, json, os, re, sys, tempfile
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = 'file://' + os.environ.get('APP', os.path.join(ROOT, 'index.html'))
FIX = os.path.join(ROOT, 'tests', 'fixtures', 'palm-synthetic.png')
passes, fails = [], []
def check(ok, msg):
    (passes if ok else fails).append(msg); print(('ok   ' if ok else 'FAIL ') + msg)

DELHI = dict(place='Delhi', lat=28.61, lon=77.21, tz=5.5, zone='Asia/Kolkata', node='mean', ayan='lahiri', rise='visible')
def person(pid, name, gender, date, time='12:00', **kw):
    p = dict(DELHI); p.update(kw); p.update(id=pid, name=name, gender=gender, date=date, time=time); return p

async def new_page(ctx, store=None, lang='en'):
    pg = await ctx.new_page(); pg.errs = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
    await pg.goto(PAGE); await pg.wait_for_timeout(500)
    if store is not None:
        await pg.evaluate("s => { localStorage.setItem('kundli-maker-v1', JSON.stringify(s)); }", store)
        await pg.reload(); await pg.wait_for_timeout(800)
    await pg.select_option('#uiSel', lang); await pg.wait_for_timeout(300)
    return pg

async def go(pg, scr):
    await pg.evaluate("id => document.querySelector('[data-go=\"' + id + '\"]').click()", scr); await pg.wait_for_timeout(500)

async def main():
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get('BROWSER', 'chromium')).launch()
        errs = []
        ctx = await b.new_context(viewport={'width': 1280, 'height': 900}, timezone_id='Asia/Kolkata')
        ai_bodies = []
        async def route(r):
            if 'generativelanguage.googleapis.com' in r.request.url and ':streamGenerateContent' in r.request.url:
                ai_bodies.append(r.request.post_data or '')
                await r.fulfill(status=200, content_type='text/event-stream', body='data: {"candidates":[{"content":{"parts":[{"text":"## Your palm\\n\\nThe heart line is clear."}]}}]}\n\n')
            else:
                await r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body='{"results":[]}')
        await ctx.route('https://**/*', route)
        pg = await new_page(ctx, {'profiles': [person('A', 'Asha', 'female', '1990-07-15', '06:45')], 'curId': 'A'})

        # 1: Kalachakra and Bhrigu
        await go(pg, 's-dasha')
        kc = await pg.evaluate("() => { const t = document.querySelector('#tKc'); return t ? [t.querySelectorAll('tbody tr').length, document.querySelector('#kcOut').innerText.slice(0, 200)] : null; }")
        check(kc and kc[0] >= 5 and 'Revati' in kc[1], f'1 Kalachakra: {kc and kc[0]} maha dashas listed, birth pada shown ({kc and kc[1][:60]!r})')
        rows = await pg.evaluate("() => document.querySelectorAll('#tKc tbody tr').length")
        await pg.click('#tKc tbody tr:nth-child(3)'); await pg.wait_for_timeout(200)
        ads = await pg.evaluate("() => { const h = [...document.querySelectorAll('#kcOut h4')].map(x => x.textContent); const t = document.querySelectorAll('#kcOut table'); return [h[0] || '', t.length > 1 ? t[1].querySelectorAll('tbody tr').length : 0]; }")
        check(ads[1] == 9, f'1 Kalachakra: a tap on a maha dasha lists its 9 antardashas ({ads})')
        await go(pg, 's-bhrigu')
        bb = await pg.evaluate("() => document.querySelector('#bhriguOut').innerText")
        check('Bhrigu Bindu: Aquarius 18°50' in bb, f'1 Bhrigu Bindu shown ({re.search(r"Bhrigu Bindu: [^;]*", bb).group(0) if "Bhrigu Bindu:" in bb else bb[:80]!r})')
        bcp = await pg.evaluate("() => [...document.querySelectorAll('#bhriguOut table')].pop().querySelectorAll('tbody tr').length")
        await pg.click('#bcpMore'); await pg.wait_for_timeout(200)
        bcp2 = await pg.evaluate("() => [...document.querySelectorAll('#bhriguOut table')].pop().querySelectorAll('tbody tr').length")
        check(bcp >= 10 and bcp2 >= 100, f'1 Bhrigu Chakra Paddhati: {bcp} years around today, {bcp2} with all shown')

        # 2: modern planets and the Western wheel
        d1 = await pg.evaluate("() => document.querySelectorAll('#d1box [data-p=Uranus]').length")
        check(d1 == 0, f'2 Uranus, Neptune, Pluto off by default (Uranus in the chart: {d1})')
        await go(pg, 's-planets'); await pg.click('#s-planets [data-outert]'); await pg.wait_for_timeout(400)
        tab = await pg.evaluate("() => document.querySelector('#tOuter').innerText")
        d1b = await pg.evaluate("() => ['Uranus', 'Neptune', 'Pluto'].map(p => document.querySelectorAll('#d1box [data-p=' + p + ']').length)")
        check('Uranus' in tab and 'Sagittarius' in tab and d1b == [1, 1, 1], f'2 turned on: the planet table lists them and the birth chart shows each once ({d1b})')
        await go(pg, 's-west')
        w = await pg.evaluate("() => [document.querySelectorAll('#westOut .westw .wpl').length, document.querySelectorAll('#westOut .westw .wa').length, document.querySelector('#westOut').innerText.includes('Sun in Cancer')]")
        check(w[0] == 12 and w[1] >= 3 and w[2], f'2 Western wheel: {w[0]} bodies, {w[1]} aspect lines, tropical Sun in Cancer: {w[2]}')
        # labels on the wheel do not sit on each other
        ov = await pg.evaluate("""() => { const r = [...document.querySelectorAll('#westOut .wpl')].map(e => e.getBoundingClientRect()); let n = 0;
          for (let i = 0; i < r.length; i++) for (let j = i + 1; j < r.length; j++) { const a = r[i], b = r[j]; if (a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1) n++; } return n; }""")
        check(ov == 0, f'2 Western wheel: no planet label on another ({ov})')
        await pg.click('#s-west [data-hs="W"]'); await pg.wait_for_timeout(300)
        cus = await pg.evaluate("() => document.querySelector('#westOut').innerText.match(/1: \\S+ 0°00'00\"/) != null")
        check(cus, '2 Western: whole-sign houses start at 0° of a sign')
        await go(pg, 's-planets'); await pg.click('#s-planets [data-outert]'); await pg.wait_for_timeout(300)
        errs += pg.errs

        # 3: birth time not known
        await go(pg, 's-new'); await pg.evaluate("__t => { const b = document.querySelector('[data-new]'); }", None)
        await pg.evaluate("() => { document.querySelector('#iName').value = ''; }")
        await pg.evaluate("() => { const f = document.querySelector('#f'); f.reset && f.reset(); }")
        await pg.fill('#iName', 'Unk'); await pg.fill('#iDate', '1991-03-04'); await pg.check('#iTu')
        dis = await pg.evaluate("() => document.querySelector('#iTime').disabled")
        await pg.fill('#iPlace', ''); await pg.fill('#iLat', '28.61'); await pg.fill('#iLon', '77.21'); await pg.fill('#iTz', '5.5'); await pg.click('#f button[type=submit]'); await pg.wait_for_timeout(900)
        saved = await pg.evaluate("() => { const s = JSON.parse(localStorage.getItem('kundli-maker-v1')); const p = s.profiles.find(x => x.name === 'Unk'); return p ? [p.time, p.tu] : null; }")
        check(dis and saved == ['12:00', 1], f'3 time box off and the kundli saved as time not known ({saved})')
        hb = await pg.inner_text('#hBirth'); fa = await pg.inner_text('#facts')
        check('time not known' in hb and '12:00' not in hb and 'not known (Chandra lagna)' in fa, f'3 the birth line and the lagna say not known ({hb!r})')
        card = await pg.inner_text('#tuBox')
        check('Virgo → Libra at 06:51' in card and 'Chitra → Swati at 19:24' in card and 'Sun: Aquarius' in card, f'3 the whole-day card: what stays and when the Moon changes ({card[card.find("Moon:"):card.find("Moon:") + 140]!r})')
        await go(pg, 's-kp')
        kp = await pg.evaluate("() => [document.querySelector('#s-kp .tuban') ? document.querySelector('#s-kp .tuban').textContent : '', [...document.querySelectorAll('#s-kp > *')].filter(e => getComputedStyle(e).display !== 'none').length]")
        check('needs the exact birth time' in kp[0] and kp[1] == 2, f'3 KP needs the time: only the title and the note show ({kp[1]})')
        await go(pg, 's-dasha')
        dn = await pg.evaluate("() => (document.querySelector('#s-dasha .tuban') || {}).textContent || ''")
        check(re.search(r'up to about \d+ years', dn) is not None, f'3 Dasha says how far the dates can move ({re.search(r"up to about [0-9]+ years", dn).group(0) if re.search(r"up to about [0-9]+ years", dn) else dn[:80]!r})')
        # the same kundli opened for editing keeps the box ticked; a known time takes the mark away
        await pg.evaluate("() => document.querySelector('#bEdit').click()"); await pg.wait_for_timeout(300)
        tick = await pg.evaluate("() => document.querySelector('#iTu').checked")
        await pg.uncheck('#iTu'); await pg.fill('#iTime', '10:15'); await pg.click('#f button[type=submit]'); await pg.wait_for_timeout(900)
        s2 = await pg.evaluate("() => { const s = JSON.parse(localStorage.getItem('kundli-maker-v1')); const p = s.profiles.find(x => x.name === 'Unk'); return p ? [p.time, p.tu === undefined] : null; }")
        ban = await pg.evaluate("() => document.querySelectorAll('.tuban').length")
        check(tick and s2 == ['10:15', True] and ban == 0, f'3 editing: the box comes back ticked; with a time the mark goes ({s2}, notes left {ban})')
        errs += pg.errs

        # 4: hast rekha with a synthetic photo
        await pg.evaluate("() => { const s = JSON.parse(localStorage.getItem('kundli-maker-v1')); }")
        await pg.evaluate("id => document.querySelector('[data-open=\"A\"]') && document.querySelector('[data-open=\"A\"]').click()", None); await pg.wait_for_timeout(600)
        await go(pg, 's-palm')
        # a phone browser offers its camera and its gallery for this button only when the input does not ask for the camera alone
        fi = await pg.evaluate("() => { const f = document.querySelector('#palmFile'); return [f.accept, f.hasAttribute('capture')]; }")
        check(fi == ['image/*', False], f'4 palm: the photo button takes a picture from the gallery or the camera ({fi})')
        await pg.set_input_files('#palmFile', FIX); await pg.wait_for_timeout(900)
        await pg.evaluate("() => document.querySelector('#palmCv').scrollIntoView({ block: 'center' })"); await pg.wait_for_timeout(200)
        box = await pg.evaluate("() => { const r = document.querySelector('#palmCv').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
        X0, Y0, Wc, Hc = box
        P = lambda x, y: (X0 + x / 600 * Wc, Y0 + y / 800 * Hc)
        box = await pg.evaluate("() => { const r = document.querySelector('#palmCv').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
        X0, Y0, Wc, Hc = box
        async def drag(pts):
            await pg.mouse.move(*P(*pts[0])); await pg.mouse.down()
            for q in pts[1:]: await pg.mouse.move(*P(*q), steps=4)
            await pg.mouse.up(); await pg.wait_for_timeout(80)
        import math
        life = [(190 + 110 * math.sin(t * math.pi) * 0.9 + t * 60, 330 + t * 390) for t in [i / 12 for i in range(13)]]
        for line, pts in [('life', life), ('head', [(190, 335), (310, 402), (430, 470)]), ('heart', [(470, 330), (400, 312), (320, 300), (230, 300)]), ('fate', [(310, 740), (305, 510), (300, 280)])]:
            await pg.click(f'[data-pline="{line}"]'); await pg.wait_for_timeout(100)
            await pg.evaluate("() => document.querySelector('#palmCv').scrollIntoView({ block: 'center' })"); await pg.wait_for_timeout(100)
            box = await pg.evaluate("() => { const r = document.querySelector('#palmCv').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }"); X0, Y0, Wc, Hc = box
            await drag(pts)
        await pg.click('[data-pmode="mark"]'); await pg.wait_for_timeout(100)
        await pg.evaluate("() => document.querySelector('#palmCv').scrollIntoView({ block: 'center' })"); await pg.wait_for_timeout(100)
        box = await pg.evaluate("() => { const r = document.querySelector('#palmCv').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }"); X0, Y0, Wc, Hc = box
        for q in [(180, 250), (420, 250), (300, 760), (180, 40), (260, 250), (260, 20), (340, 250), (340, 40), (420, 110)]:
            await pg.mouse.click(*P(*q)); await pg.wait_for_timeout(40)
        done = await pg.inner_text('#palmNextPt')
        await pg.click('#palmFill'); await pg.wait_for_timeout(200)
        st = await pg.inner_text('#palmStatus')
        ans = await pg.evaluate("() => { const s = {}; return null; }")
        await pg.click('[data-ptab="1"]'); await pg.wait_for_timeout(200)
        ans = await pg.evaluate("() => Object.fromEntries([...document.querySelectorAll('#palmTab input[type=radio]:checked')].map(i => [i.name.slice(3), i.value]))")
        want = {'hand': 'fire', 'indexRing': 'equal', 'little': 'short', 'life': 'deep', 'lifeArc': 'wide', 'head': 'gentle', 'headStart': 'joined', 'heart': 'between', 'fate': 'wrist'}
        bad = {k: (ans.get(k), v) for k, v in want.items() if ans.get(k) != v}
        check('All points marked' in done and not bad, f'4 palm: traced lines and marked points fill the answers ({st!r}; differences {bad})')
        await pg.check('input[name="pq-mVenus"][value="raised"]'); await pg.check('[data-pmark="matsya"]')
        await pg.click('[data-ptab="2"]'); await pg.wait_for_timeout(200)
        rd = await pg.inner_text("#palmTab")
        check('Fire hand' in rd and 'between the index and middle fingers' in rd and "mount of venus" in rd.lower() and 'fish (matsya)' in rd.lower() and 'does not show the length of life' in rd, f'4 palm: the reading follows the answers ({len(rd)} characters)')
        await pg.click('#palmSave'); await pg.wait_for_timeout(300)
        sv = await pg.evaluate("() => { const s = JSON.parse(localStorage.getItem('kundli-maker-v1')); const p = s.profiles.find(x => x.id === 'A'); return p && p.palm ? [Object.keys(p.palm.ans).length, Object.keys(p.palm.tr).length, Object.keys(p.palm.pts).length, JSON.stringify(p.palm).length] : null; }")
        check(sv and sv[0] >= 11 and sv[1] == 4 and sv[2] == 9 and sv[3] < 8000, f'4 palm: saved with the kundli without the photo ({sv})')
        await pg.reload(); await pg.wait_for_timeout(900); await go(pg, 's-palm'); await pg.click('[data-ptab="2"]'); await pg.wait_for_timeout(200)
        rd2 = await pg.inner_text('#palmTab')
        check('Fire hand' in rd2, '4 palm: read back after a reload')
        # the AI reading sends the photo with the question (Gemini, mocked)
        await pg.evaluate("() => { localStorage.setItem('kundli-ai-v1', JSON.stringify({ p: 'gemini', key: 'test-key', model: 'gemini-flash-latest' })); }")
        await pg.click('[data-ptab="0"]'); await pg.set_input_files('#palmFile', FIX); await pg.wait_for_timeout(700)
        await pg.click('[data-ptab="3"]'); await pg.click('#palmAi'); await pg.wait_for_timeout(1200)
        aio = await pg.inner_text('#palmAiOut')
        body = json.loads(ai_bodies[-1]) if ai_bodies else {}
        parts = body.get('contents', [{}])[0].get('parts', []) if body else []
        has_img = any('inline_data' in q and q['inline_data'].get('mime_type') == 'image/jpeg' and len(q['inline_data'].get('data', '')) > 1000 for q in parts)
        check(has_img and 'heart line is clear' in aio and 'never speak of death' in (parts[0].get('text', '') if parts else '').lower(), f'4 palm AI: the request carries the photo and the safe-wording rules; the answer is shown ({len(ai_bodies)} request)')
        errs += pg.errs
        check(not errs, f'no page errors {errs[:3]}')
        await b.close()
    print(f'{len(passes)} passed, {len(fails)} failed'); sys.exit(1 if fails else 0)

asyncio.run(main())
