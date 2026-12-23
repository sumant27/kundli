"""3.0.0 hast rekha: the person only chooses a photo; the app finds the hand, the lines and the mounts by itself, on the device.
  - a drawn palm with four known creases (tests/fixtures, made by tools/fixtures/make_palm.py; no photo of a person): the four
    lines are found where they were drawn, a line that is not there (the sun line) is said to be not clear and is not read
  - no drawing or marking tools are left; nothing is sent over the network
  - the reading names the line behind each part, changes with the hand and the age, and has no death or illness in it
  - the mirrored photo is told to be the other hand; blurred, dark, cut and hand-less photos are turned down with a reason
  - saved with the kundli without the photo; read back after a reload; removed with its button
  - the AI button sends the photo only after a tap, with the safe-wording rules
  - all nine languages, on a phone width too
Run:  python tests/palm_300_browser_test.py      (BROWSER=firefox or webkit for the others)"""
import asyncio, base64, json, math, os, re, sys, tempfile
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FX = lambda n: os.path.join(ROOT, 'tests', 'fixtures', n)
passes, fails = [], []
def check(ok, msg):
    (passes if ok else fails).append(msg); print(('ok   ' if ok else 'FAIL ') + msg)

def test_page():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}')
    js = js[:-1] + '\nwindow.__t = { go, t, get pl() { return PL23; }, get profiles() { return profiles; }, b: (p, k) => ctx23().b(p, k) };\n}'
    f = os.path.join(tempfile.mkdtemp(prefix='kundli-palm-'), 'index.html'); open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):]); return 'file://' + f

# the creases as drawn: Bezier points in a 900 x 1200 picture
TRUE = {'life': [(285, 705), (430, 690), (500, 830), (455, 1035)], 'head': [(285, 700), (400, 715), (520, 770), (610, 850)], 'heart': [(655, 715), (560, 650), (450, 660), (375, 585)], 'fate': [(470, 1010), (475, 880), (455, 760), (430, 610)]}
def bez(p, n=80):
    k = len(p) - 1; return [tuple(sum(math.comb(k, i) * (1 - t) ** (k - i) * t ** i * p[i][d] for i in range(k + 1)) for d in (0, 1)) for t in (j / n for j in range(n + 1))]
PERSON = {'id': 'A', 'name': 'Asha', 'gender': 'female', 'date': '1991-05-04', 'time': '10:20', 'place': 'Delhi', 'lat': 28.61, 'lon': 77.21, 'tz': 5.5, 'zone': 'Asia/Kolkata', 'node': 'mean', 'ayan': 'lahiri', 'rise': 'visible'}
BAD = re.compile(r'undefined|NaN|\{\w+\}|\[object')
SCARY = re.compile(r'\b(death|die|dies|disease|cancer|accident|maut|mrityu|bimari se)\b', re.I)

async def shoot(pg, name):
    await pg.evaluate("() => { __t.pl.res = null; __t.pl.err = ''; }")
    await pg.set_input_files('#plFile', FX(name))
    await pg.wait_for_function("() => !__t.pl.busy && (__t.pl.res || __t.pl.err)", timeout=90000); await pg.wait_for_timeout(150)

async def main():
    page = test_page()
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get('BROWSER', 'chromium')).launch(); net, errs = [], []
        ctx = await b.new_context(viewport={'width': 1280, 'height': 900}, timezone_id='Asia/Kolkata')
        async def route(r):
            'fonts.g' in r.request.url or net.append((r.request.url, r.request.post_data or ''))
            if ':streamGenerateContent' in r.request.url: await r.fulfill(status=200, content_type='text/event-stream', headers={'Access-Control-Allow-Origin': '*'}, body='data: {"candidates":[{"content":{"parts":[{"text":"## Nature\\n\\nThe heart line is clear."}]}}]}\n\n')
            else: await r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body='{"results":[]}')
        await ctx.route('https://**/*', route)
        pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(page); await pg.evaluate("s => localStorage.setItem('kundli-maker-v1', JSON.stringify(s))", {'profiles': [PERSON], 'curId': 'A', 'ui': 'en'}); await pg.reload(); await pg.wait_for_timeout(800)
        await pg.evaluate("__t.go('s-palm')"); await pg.wait_for_timeout(300); net.clear()

        check(await pg.locator('#s-palm [data-pline], #s-palm [data-pmode], #palmFill').count() == 0, 'no drawing or marking tools are left: only a photo is asked for')
        fi = await pg.evaluate("() => { const f = document.querySelector('#plFile'); return [f.accept, f.hasAttribute('capture')]; }"); check(fi == ['image/*', False], f'the photo comes from the gallery or the camera ({fi})')
        check(await pg.is_visible('#plHand') and await pg.is_visible('#plDom') and await pg.is_visible('#plAge'), 'asked: which hand, the writing hand and the age')

        await shoot(pg, 'palm-drawn.jpg'); R = await pg.evaluate("() => JSON.parse(JSON.stringify(__t.pl.res))")
        check(bool(R) and [R['lines'][k]['lv'] for k in ('life', 'head', 'heart', 'fate', 'sun')] == [2, 2, 2, 2, 0], f"four drawn lines found clearly, the missing sun line not ({R and {k: v['lv'] for k, v in R['lines'].items()}})")
        for k, q in TRUE.items():
            T = bez(q); pts = [(x * 900, y * 1200) for x, y in R['lines'][k]['p']]; d = [min(math.hypot(x - a, y - c) for a, c in T) for x, y in pts]
            cover = sum(min(math.hypot(x - a, y - c) for x, y in pts) < 25 for a, c in T) / len(T)
            check(sum(d) / len(d) < 9 and cover > 0.55, f'{k} line: on the drawn crease (mean {sum(d) / len(d):.1f} px of a 900 px photo, {cover:.0%} of its length)')
        check(len(R['mounts']) == 7, 'seven mounts marked'); check(not net, f'nothing sent over the network ({len(net)})')
        tx = await pg.inner_text('#palmOut'); flat = await pg.evaluate("() => ['hd'].map(k => 0) && document.querySelector('#palmOut').innerText")
        check(R['side'] == 'left' and 'looks like the left hand' in tx, 'the app tells that this is the left hand when "right" was chosen')
        for w in ('Nature', 'Studies', 'Career', 'Money', 'marriage', 'time ahead'): check(w in tx, f'reading has: {w}')
        check(tx.count('From the ') >= 6 and 'not clear in this photo' in tx, 'each part names its line; the unclear line is said to be unclear')
        check(not BAD.search(tx) and not SCARY.search(tx.replace('never tells the length of life or a disease', '')), 'no empty places and no frightening words')
        await pg.fill('#plAge', '62'); await pg.press('#plAge', 'Tab'); await pg.wait_for_timeout(200); t62 = await pg.inner_text('#palmOut'); check('At age 62' in t62, 'the time ahead follows the age')
        await pg.select_option('#plHand', 'left'); await pg.wait_for_timeout(200); tl = await pg.inner_text('#palmOut'); check('looks like' not in tl and tl != t62, 'the other hand chosen: the note goes and the reading says what that hand means')

        sv = await pg.evaluate("() => { const s = localStorage.getItem('kundli-maker-v1'); const p = JSON.parse(s).profiles[0].palm23; return [p && p.hand, p && p.age, JSON.stringify(p || {}).length, /data:image/.test(s)]; }")
        check(sv[0] == 'left' and sv[1] == 62 and sv[2] < 900 and not sv[3], f'saved with the kundli, without the photo ({sv})')
        await pg.reload(); await pg.wait_for_timeout(800); await pg.evaluate("__t.go('s-palm')"); await pg.wait_for_timeout(300); check('At age 62' in await pg.inner_text('#palmOut'), 'read back after a reload')

        for lang in ['hn', 'hi', 'sa', 'ta', 'te', 'kn', 'ml', 'ur']:
            await pg.select_option('#uiSel', lang); await pg.wait_for_timeout(200); await shoot(pg, 'palm-drawn.jpg'); x = await pg.inner_text('#palmOut')
            check(len(x) > 1200 and not BAD.search(x) and 'From the' not in x, f'{lang}: full reading ({len(x)} characters)')
        await pg.select_option('#uiSel', 'en'); await pg.wait_for_timeout(200)

        await shoot(pg, 'palm-left.jpg'); check(await pg.evaluate("() => (__t.pl.res || {}).side") == 'right', 'the mirrored photo is seen as the other hand')
        for f, want in [('palm-blur.jpg', ('blur',)), ('palm-dark.jpg', ('dark',)), ('palm-cut.jpg', ('cut',)), ('../../icon-512.png', ('nohand',))]:
            await shoot(pg, f); st = await pg.evaluate("() => [__t.pl.err, !!__t.pl.res, (document.querySelector('#plErr') || {}).innerText || '']"); check(st[0] in want and not st[1] and len(st[2]) > 20, f'{f}: turned down, "{st[2][:70]}"')
        txt = os.path.join(tempfile.mkdtemp(), 'x.jpg'); open(txt, 'w').write('not a picture'); await pg.set_input_files('#plFile', txt); await pg.wait_for_timeout(500)
        check(await pg.evaluate("() => __t.pl.err") == 'img', 'a file that is no picture is turned down')

        await shoot(pg, 'palm-drawn.jpg'); check(not net, f'still nothing sent over the network ({[u[:50] for u, _ in net][:2]})')
        await pg.evaluate("() => localStorage.setItem('kundli-ai-v1', JSON.stringify({ p: 'gemini', key: 'test-key', model: 'gemini-flash-latest' }))"); await pg.click('#plAi'); await pg.wait_for_timeout(1200)
        body = json.loads(net[-1][1]) if net else {}; parts = body.get('contents', [{}])[0].get('parts', []); img = [q for q in parts if 'inline_data' in q]
        check(img and img[0]['inline_data']['mime_type'] == 'image/jpeg' and len(img[0]['inline_data']['data']) > 1000 and 'never speak of death' in json.dumps(parts).lower() and 'heart line is clear' in await pg.inner_text('#plAiOut'), 'AI button: the photo goes only now, with the safe-wording rules; the answer is shown')

        await pg.click('#plDel'); await pg.wait_for_timeout(200); check(not await pg.evaluate("() => __t.profiles[0].palm23"), 'the saved reading can be removed'); await ctx.close()
        ph = await b.new_context(viewport={'width': 360, 'height': 740}, has_touch=True, timezone_id='Asia/Kolkata'); pg = await ph.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(page); await pg.evaluate("s => localStorage.setItem('kundli-maker-v1', JSON.stringify(s))", {'profiles': [PERSON], 'curId': 'A', 'ui': 'hn'}); await pg.reload(); await pg.wait_for_timeout(700); await pg.evaluate("__t.go('s-palm')"); await shoot(pg, 'palm-drawn.jpg')
        w = await pg.evaluate("() => [document.documentElement.scrollWidth, innerWidth, document.querySelector('#plCv').getBoundingClientRect().width]"); check(w[0] <= w[1] + 1 and 200 < w[2] <= w[1], f'phone: the picture and the reading fit ({w})')
        check(not errs, f'no page errors {errs[:2]}'); await b.close()
    print(f'{len(passes)} passed, {len(fails)} failed'); sys.exit(1 if fails else 0)

asyncio.run(main())
