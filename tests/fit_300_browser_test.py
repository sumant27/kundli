"""3.0.0: words stay inside their own box, at every width from a small phone to a large desktop, in every language.

The phone test looks for things that stick out of the screen. This one looks closer:
  1  no word sticks out of the button, card, chip or table cell it is written in
  2  no line of text lies on top of another line of text
on every screen, with the answers brought out, in the simple and in the Expert view, at 320 to 1440 px. People are made up.
  3  the website on a phone tells how to put the app on that phone: Android its file and steps, iPhone its own steps, a computer the
     older ones; nothing of it once the app is opened from its own icon
Run:  python tests/fit_300_browser_test.py        (LANGS=hn,hi  WIDTHS=360,1024  VIEWS=saral  to look at a part)
"""
import asyncio, os, re, sys, tempfile
from playwright.async_api import async_playwright

ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = (os.environ.get('LANGS') or 'hn,hi,en,sa,ta,te,kn,ml,ur').split(',')
WIDTHS = [int(x) for x in (os.environ.get('WIDTHS') or '320,360,412,600,768,900,1024,1280,1440').split(',')]
VIEWS = (os.environ.get('VIEWS') or 'saral,expert').split(',')
fails, passes = [], []
def check(ok, msg):
    (passes if ok else fails).append(msg); print(('ok   ' if ok else 'FAIL ') + msg, flush=True)

def test_page():
    html = open(os.path.join(ROOT, os.environ.get('APP', 'index.html')), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}'), 'app block end not found'
    hook = "\nwindow.__t = { get chart() { return chart; }, get screen() { return screen; }, fn(n) { try { return eval(n); } catch (e) { return undefined; } } };\n"
    js = js[:-1] + hook + '}'
    f = os.path.join(tempfile.mkdtemp(prefix='kundli-fit-'), 'index.html')
    out = html[:m.start(1)] + js + html[m.end(1):]
    # STRETCH=0.03: letters set a little apart, as a stand-in for a phone whose own letters are wider
    if os.environ.get('STRETCH'): out = out.replace('</style>', 'body *{letter-spacing:%sem}</style>' % float(os.environ['STRETCH']), 1)
    open(f, 'w', encoding='utf-8').write(out)
    return 'file://' + f

def person(pid, name, gender, date, time, place, lat, lon, **kw):
    p = dict(place=place, lat=lat, lon=lon, tz=5.5, zone='Asia/Kolkata', node='mean', ayan='lahiri', rise='visible')
    p.update(kw); p.update(id=pid, name=name, gender=gender, date=date, time=time); return p
PEOPLE = [person('pA', 'Venkatanarasimharaju Testpersonwala', 'male', '1988-08-08', '08:08', 'Thiruvananthapuram, Kerala', 8.52, 76.94, group='Parivar'),
          person('pB', 'Bhavika Samplename', 'female', '1991-01-19', '19:45', 'Lucknow', 26.85, 80.95, group='Parivar')]

# the buttons that bring out answers: pressed first, so that the answers are looked at too
PRESS = {'s-prashna': ['#bKpq'], 's-work': ['#wkGo'], 's-dasha': ['#dAtGo'], 's-bhrigu': ['#bcpMore'], 's-milan': ['#compGo'], 's-qa': ['#s-qa [data-q]'],
         's-num': ['#nmGo'], 's-events': ['#s-events [data-rc]'], 's-charts': ['#s-charts [data-p]'], 's-upay': ['#s-upay [data-upp="Saturn"]'], 's-home': ['#s-home .plb button']}
FIT = r"""() => {
  const out = [], W = document.documentElement.clientWidth;
  const name = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
  const seen = e => { if (e.checkVisibility && !e.checkVisibility()) return false; for(let d = e.parentElement; d; d = d.parentElement) if (d.tagName === 'DETAILS' && !d.open && !(e.closest('summary') && e.closest('summary').parentElement === d)) return false; for (let a = e; a; a = a.parentElement) { const c = getComputedStyle(a); if (c.visibility === 'hidden' || c.display === 'none' || +c.opacity === 0) return false; } return true; };
  const boxy = cs => (cs.borderLeftStyle !== 'none' && parseFloat(cs.borderLeftWidth) > 0 && parseFloat(cs.borderRightWidth) > 0) || (cs.backgroundColor !== 'rgba(0, 0, 0, 0)' && cs.backgroundColor !== 'transparent');
  const roots = [...document.querySelectorAll('.screen:not([hidden]), .topbar, .side, .bottombar, #nowBox, dialog[open], .overlay:not([hidden])')].filter(r => r.getClientRects().length);
  const all = [];
  for (const root of roots) {
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let n = w.nextNode(); n; n = w.nextNode()) {
      if (!n.nodeValue.trim()) continue; const el = n.parentElement;
      if (el.closest('svg, select, option, textarea, script, style, .sr, .vh, .visually-hidden, .bbar')) continue;
      const rg = document.createRange(); rg.selectNodeContents(n);
      const rs = [...rg.getClientRects()].filter(r => r.width > 1 && r.height > 1); if (!rs.length || !seen(el)) continue;
      const cs0 = getComputedStyle(el); if (cs0.clip !== 'auto' || (cs0.clipPath && cs0.clipPath !== 'none')) continue;
      let box = null, scrolls = false, clip = null;
      for (let a = el; a && a !== document.body; a = a.parentElement) { const cs = getComputedStyle(a);
        if (a !== el && (cs.overflowX === 'auto' || cs.overflowX === 'scroll')) { scrolls = true; clip = clip || a; }
        if (!box && cs.display !== 'inline' && boxy(cs)) { box = a; if (scrolls) box = null; break; } }
      const own = getComputedStyle(el); const ell = own.textOverflow === 'ellipsis' && own.overflowX === 'hidden';
      if (box && !ell) { const b = box.getBoundingClientRect();
        for (const r of rs) if (r.right > b.right + 1 || r.left < b.left - 1 || r.bottom > b.bottom + r.height * .35 || r.top < b.top - r.height * .35) {
          out.push(`out of ${name(box)}: "${n.nodeValue.trim().slice(0, 30)}" ${Math.round(r.left)}..${Math.round(r.right)} in ${Math.round(b.left)}..${Math.round(b.right)}`); break; } }
      if (!ell) for (const r of rs) all.push([r, n, el, root]);
    }
  }
  // text on text: only within the same part of the page, and only where both are really on the screen's normal flow
  all.sort((a, b) => a[0].top - b[0].top);
  for (let i = 0; i < all.length && out.length < 8; i++) { const [a, na, ea, ra] = all[i];
    for (let j = i + 1; j < all.length; j++) { const [b, nb, eb, rb] = all[j]; if (b.top > a.bottom) break; if (na === nb || ra !== rb) continue;
      const ox = Math.min(a.right, b.right) - Math.max(a.left, b.left), oy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (ox > 3 && oy > Math.min(a.height, b.height) * .45) {
        const pin = e => { for (let x = e; x && x !== ra; x = x.parentElement) { const p = getComputedStyle(x).position; if (p === 'fixed' || p === 'sticky') return true; const o = getComputedStyle(x).overflowX; if (o === 'auto' || o === 'scroll') return true; } return false; };
        if (pin(ea) || pin(eb)) continue;
        out.push(`text on text: "${na.nodeValue.trim().slice(0, 24)}" (${name(ea)}) and "${nb.nodeValue.trim().slice(0, 24)}" (${name(eb)})`); break; } } }
  return out.slice(0, 6); }"""

async def main():
    PAGE = test_page(); found = {}
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get('BROWSER', 'chromium')).launch()
        for view in VIEWS:
            for lang in LANGS:
                ctx = await b.new_context(viewport={'width': 1280, 'height': 900}); pg = await ctx.new_page(); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
                await ctx.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body='{"results":[]}'))
                await pg.goto(PAGE)
                await pg.evaluate("([pp, l, v]) => localStorage.setItem('kundli-maker-v1', JSON.stringify({ profiles: pp, curId: 'pA', ui: l, viewMode: v }))", [PEOPLE, lang, view])
                await pg.reload(); await pg.wait_for_timeout(700)
                screens = await pg.evaluate("[...document.querySelectorAll('section.screen')].map(e => e.id)")
                bad = []
                for s in screens:
                    await pg.evaluate("s => window.__t.fn('go')(s)", s); await pg.wait_for_timeout(120)
                    if s == 's-milan':   # the second person from the saved list, then the match itself
                        got = await pg.evaluate("""() => { const e = document.querySelector('#pSaved'); if (!e || !e.options.length) return false; e.value = e.options[e.options.length - 1].value; e.dispatchEvent(new Event('change', { bubbles: true })); const f = document.querySelector('#fm'); f.requestSubmit ? f.requestSubmit() : f.querySelector('.btn').click(); return true; }""")
                        await pg.wait_for_timeout(500)
                        if not got or not await pg.evaluate("document.querySelector('#s-milan').innerText.length > 1200"): bad.append('s-milan: no result to look at')
                    for q in PRESS.get(s, []):
                        if await pg.evaluate("q => { const e = [...document.querySelectorAll(q)].find(x => x.getClientRects().length); if (!e) return false; e.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true })); return true; }", q): await pg.wait_for_timeout(350)
                    for w in WIDTHS:
                        await pg.set_viewport_size({'width': w, 'height': 900}); await pg.wait_for_timeout(25)
                        for m in await pg.evaluate(FIT):
                            key = re.sub(r'"[^"]*"|\d+\.\.-?\d+|-?\d+\.\.', '', m)
                            bad.append(f'{s} {w}px {m}'); found.setdefault((s, key), []).append(f'{view} {lang} {w}px {m}')
                check(not bad and not errs, f'{view}, {lang}: {len(screens)} screens at {len(WIDTHS)} widths, every word inside its box and no text on text' + ('' if not bad and not errs else f' ({len(bad)}): {bad[:3]} {errs[:2]}'))
                await ctx.close()
        # 3 the install panel, on a web address
        html = open(PAGE[7:], encoding='utf-8').read(); kind = os.environ.get('BROWSER', 'chromium'); bad = []
        async def serve(r):
            if r.request.url.rstrip('/') == 'https://kundli.example.org': await r.fulfill(status=200, content_type='text/html', body=html)
            else: await r.fulfill(status=404, body='')
        for dev, want in (('Pixel 7', 'a'), ('iPhone 13', 'i'), ('Desktop Chrome', '')):
            opt = dict(p.devices[dev]); opt.pop('default_browser_type', None)
            if kind == 'firefox': opt.pop('is_mobile', None)
            ctx = await b.new_context(**opt); await ctx.route('**/*', serve); pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
            await pg.goto('https://kundli.example.org/'); await pg.wait_for_timeout(700)
            for lang in LANGS:
                await pg.select_option('#uiSel', lang); await pg.wait_for_timeout(250)
                await pg.evaluate("w => document.querySelector(w ? '#bInst2' : '#bInstall').click()", want); await pg.wait_for_timeout(200)
                g = await pg.evaluate("""() => { const v = s => { const e = document.querySelector(s); return !!e && e.getClientRects().length > 0; };
                  return { open: v('#installPanel'), steps: document.querySelectorAll('#instSteps li').length, text: document.querySelector('#instSteps').innerText, title: document.querySelector('#instT').textContent, small: v('#bInst2'), and: v('#aAnd'), win: v('#aWin'), mac: v('#aMac') }; }""")
                fit = await pg.evaluate(FIT)
                ok = g['open'] and not fit and (g['small'], g['and'], g['win'], g['mac']) == {'a': (True, True, False, False), 'i': (True, False, False, False), '': (False, True, True, True)}[want]
                ok = ok and ({'a': 'Chrome', 'i': 'Safari', '': 'Edge'}[want] in g['text']) and g['steps'] == {'a': 3, 'i': 5, '': 5}[want]
                if not ok or errs: bad.append(f'{dev} {lang} {g} {fit} {errs}')
                await pg.click('#bInstClose')
            # a low window (a small laptop, a phone on its side): the panel scrolls and its last button can be reached
            await pg.set_viewport_size({'width': opt['viewport']['width'], 'height': 420}); await pg.evaluate("w => document.querySelector(w ? '#bInst2' : '#bInstall').click()", want); await pg.wait_for_timeout(250)
            try: await pg.click('#bInstClose', timeout=3000)
            except Exception: bad.append(f'{dev}: the close button cannot be reached in a low window')
            await ctx.close()
        ctx = await b.new_context(viewport={'width': 390, 'height': 800}); await ctx.route('**/*', serve); pg = await ctx.new_page()
        await pg.add_init_script("const m = window.matchMedia.bind(window); window.matchMedia = q => /standalone/.test(q) ? { matches: true, addEventListener() {}, addListener() {} } : m(q);")
        await pg.goto('https://kundli.example.org/'); await pg.wait_for_timeout(600)
        if await pg.evaluate("document.querySelector('#bInst2').getClientRects().length + document.querySelector('#bInstall').getClientRects().length"): bad.append('the button is still there inside the installed app')
        await ctx.close()
        check(not bad, f'3 how to install: Android, iPhone and computer each get their own steps in {len(LANGS)} languages; nothing inside the installed app' + (f': {bad[:2]}' if bad else ''))
        await b.close()
    if found:
        print('\nby place:')
        for k, v in sorted(found.items(), key=lambda x: -len(x[1])): print(len(v), k[0], '|', v[0])
    print(f'\n{len(passes)} passed, {len(fails)} failed'); sys.exit(1 if fails else 0)

asyncio.run(main())
