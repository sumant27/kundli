"""2.2.0 family groups, two kundlis side by side and keyboard shortcuts, checked in a real browser (Chromium through
Playwright; BROWSER=firefox or webkit for the others). Profiles are made-up people.

  1  A group typed in the form is saved with the kundli, shown as a tag, offered again, and the list can be filtered by it;
     the search finds it; a group's backup holds only that group's kundlis; clearing the box removes the group
  2  Side by side: both kundlis' D1 and D9 charts, the facts and planet tables, each one's planets in the other's houses
     (checked against the signs), close contacts within 5 degrees (checked against the longitudes), the same kundli twice
     refused, and the Milan button opens Milan with the second kundli filled in
  3  Keyboard: n, h, b, d, /, ? work outside boxes; typing the same letters in a box does not move the app; Escape closes help
Run:  python tests/desk_220_browser_test.py
"""
import asyncio, json, os, re, sys, tempfile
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
    hook = "\nwindow.__t = { get profiles() { return profiles; }, get curId() { return curId; }, get screen() { return screen; }, fn(n) { try { return eval(n); } catch (e) { return undefined; } } };\n"
    js = js[:-1] + hook + '}'
    d = tempfile.mkdtemp(prefix='kundli-220desk-'); f = os.path.join(d, 'index.html')
    open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):])
    return 'file://' + f

def person(pid, name, gender, date, time, place, lat, lon, **kw):
    p = dict(place=place, lat=lat, lon=lon, tz=5.5, zone='Asia/Kolkata', node='mean', ayan='lahiri', rise='visible')
    p.update(kw); p.update(id=pid, name=name, gender=gender, date=date, time=time); return p
PEOPLE = [person('pA', 'Arjunraj Testperson', 'male', '1988-08-08', '08:08', 'Jaipur', 26.91, 75.79),
          person('pB', 'Bhavika Samplename', 'female', '1991-01-19', '19:45', 'Lucknow', 26.85, 80.95),
          person('pC', 'Chirag Fictional', 'male', '1959-12-30', '03:20', 'Patna', 25.59, 85.14)]

async def main():
    PAGE = test_page()
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get('BROWSER', 'chromium')).launch()
        ctx = await b.new_context(viewport={'width': 1280, 'height': 900}, timezone_id='Asia/Kolkata', accept_downloads=True)
        await ctx.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', body='{"results":[]}'))
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(PAGE); await pg.wait_for_timeout(500)
        await pg.evaluate("pp => localStorage.setItem('kundli-maker-v1', JSON.stringify({ profiles: pp, curId: 'pA', ui: 'en' }))", PEOPLE)
        await pg.reload(); await pg.wait_for_timeout(800)

        # 1 groups
        async def set_group(pid, g):
            await pg.evaluate("id => __t.fn('editProfile')(id)", pid); await pg.wait_for_timeout(200)
            await pg.fill('#iGroup', g); await pg.click('#f button[type=submit]'); await pg.wait_for_timeout(500)
        await set_group('pA', 'Sharma Parivar'); await set_group('pB', '  Sharma   Parivar '); await set_group('pC', 'Clients')
        gs = await pg.evaluate("() => __t.profiles.map(p => [p.id, p.group || ''])")
        check(dict(gs) == {'pA': 'Sharma Parivar', 'pB': 'Sharma Parivar', 'pC': 'Clients'}, f'1 groups are saved with the kundlis, spaces tidied ({gs})')
        await pg.evaluate("() => __t.fn('go')('s-new')"); await pg.wait_for_timeout(250)
        check(await pg.is_visible('#profGroupWrap') and await pg.locator('#profList .gtag').count() == 3, '1 the group filter shows and every kundli carries its group tag')
        dl = await pg.evaluate("() => [...document.querySelectorAll('#grpList option')].map(o => o.value)")
        check(dl == ['Clients', 'Sharma Parivar'], f'1 the groups are offered again when typing ({dl})')
        await pg.select_option('#profGroup', 'Sharma Parivar'); await pg.wait_for_timeout(200)
        shown = await pg.evaluate("() => [...document.querySelectorAll('#profList [data-open]')].map(b => b.dataset.open)")
        check(sorted(shown) == ['pA', 'pB'], f'1 filtering by a group shows only its kundlis ({shown})')
        check(await pg.is_visible('#bGrpBk'), "1 the group's backup button appears")
        async with pg.expect_download() as d:
            await pg.click('#bGrpBk')
        f = await d.value; body = json.loads(open(str(await f.path()), encoding='utf-8').read())
        # WebKit writes the space of a downloaded file's name as _
        check(sorted(x['id'] for x in body['profiles']) == ['pA', 'pB'] and re.search(r'Sharma[ _]Parivar', f.suggested_filename), f"1 the group's backup holds only its two kundlis ({sorted(x['id'] for x in body['profiles'])}; {f.suggested_filename})")
        await pg.select_option('#profGroup', ''); await pg.wait_for_timeout(150)
        await pg.evaluate("() => { const w = document.querySelector('#profSearchWrap'); w.hidden = false; }")
        await pg.fill('#profSearch', 'clients'); await pg.wait_for_timeout(200)
        shown = await pg.evaluate("() => [...document.querySelectorAll('#profList [data-open]')].map(b => b.dataset.open)")
        check(shown == ['pC'], f'1 the search finds a kundli by its group ({shown})')
        await pg.fill('#profSearch', ''); await set_group('pC', '')
        check(await pg.evaluate("() => !('group' in __t.profiles.find(p => p.id === 'pC')) || !__t.profiles.find(p => p.id === 'pC').group"), '1 clearing the box removes the group')
        raw = json.loads(await pg.evaluate("() => localStorage.getItem('kundli-maker-v1')"))
        check({x['id']: x.get('group') for x in raw['profiles']} == {'pA': 'Sharma Parivar', 'pB': 'Sharma Parivar', 'pC': None}, '1 the groups are in storage too')

        # 2 side by side
        await pg.evaluate("() => __t.fn('go')('s-side')"); await pg.wait_for_timeout(400)
        n_svg = await pg.locator('#sideOut .side-grid svg').count()
        check(n_svg == 4, f'2 four charts: D1 and D9 of both ({n_svg})')
        a, bb, cur = await pg.evaluate("() => [document.querySelector('#sdA').value, document.querySelector('#sdB').value, __t.curId]")
        check(a == cur and bb != a, f'2 the open kundli is first, another second ({a}, {bb}, open {cur})')
        await pg.select_option('#sdA', 'pA'); await pg.wait_for_timeout(300)
        await pg.select_option('#sdB', 'pB'); await pg.wait_for_timeout(300)
        chk = await pg.evaluate("""() => {
          const pr = __t.profiles, ca = __t.fn('sideChart')(pr.find(p => p.id === 'pA')), cb = __t.fn('sideChart')(pr.find(p => p.id === 'pB')), ALL = __t.fn('A').ALL;
          // houses: counted independently from the signs
          let houseOk = true; for (const p of ALL) { const h = ((cb.planets[p].sign - ca.lagna + 12) % 12) + 1; if (__t.fn('sideHouse')(cb.planets[p].sign, ca.lagna) !== h) houseOk = false; }
          // contacts: every pair checked by brute force
          const got = __t.fn('sideContacts')(ca, cb), want = [];
          for (const x of ALL) for (const y of ALL) { if (['Rahu','Ketu'].includes(x) && ['Rahu','Ketu'].includes(y)) continue; let d = Math.abs(ca.sid[x] - cb.sid[y]) % 360; if (d > 180) d = 360 - d; if (d <= 5) want.push(x + y + 'c'); else if (d >= 175) want.push(x + y + 'o'); }
          const g2 = got.map(c => c.pa + c.pb + (c.kind === 'conj' ? 'c' : 'o')).sort();
          return { houseOk, contactsOk: JSON.stringify(g2) === JSON.stringify(want.sort()), n: got.length, sorted: got.every((c, i) => !i || got[i - 1].orb <= c.orb) };
        }""")
        check(chk['houseOk'], '2 planets in the other\'s houses match a count from the signs')
        check(chk['contactsOk'] and chk['sorted'], f"2 close contacts match a brute-force check of all pairs, closest first ({chk['n']})")
        txt = await pg.inner_text('#sideOut')
        check('Arjunraj Testperson' in txt and 'Bhavika Samplename' in txt and "planets in" in txt and 'Main facts' in txt, '2 facts, planets and house tables are shown with both names')
        mg = await pg.evaluate("() => { const tr = [...document.querySelectorAll('#sideOut table.tbl tr')].find(r => r.firstElementChild && r.firstElementChild.textContent === 'Manglik'); return tr ? [...tr.children].slice(1).map(x => x.textContent) : null; }")
        want = await pg.evaluate("() => { const pr = __t.profiles, m = { yes: __t.fn('t')('doshYes'), no: __t.fn('t')('doshNo'), part: __t.fn('t')('doshPart'), bhang: __t.fn('t')('doshBhang') }; return ['pA', 'pB'].map(id => m[__t.fn('doshas')(__t.fn('sideChart')(pr.find(p => p.id === id))).manglik]); }")
        check(mg == want and all(x and x != '—' for x in mg), f'2 Manglik is read the same way as the Dosh screen ({mg})')
        await pg.select_option('#sdB', 'pA'); await pg.wait_for_timeout(200)
        check('Choose two different kundlis' in await pg.inner_text('#sideOut'), '2 the same kundli twice is refused')
        await pg.select_option('#sdB', 'pB'); await pg.wait_for_timeout(200)
        await pg.click('#sdMilan'); await pg.wait_for_timeout(700)
        st = await pg.evaluate("() => [__t.screen, document.querySelector('#pName') && document.querySelector('#pName').value]")
        check(st[0] == 's-milan' and st[1] == 'Bhavika Samplename', f'2 the Milan button opens Milan with the second kundli filled in ({st})')

        # 3 keyboard
        await pg.evaluate("() => __t.fn('go')('s-home')"); await pg.wait_for_timeout(200); await pg.evaluate("() => document.activeElement && document.activeElement.blur()")
        await pg.keyboard.press('b'); await pg.wait_for_timeout(250); s1 = await pg.evaluate("() => __t.screen")
        await pg.keyboard.press('d'); await pg.wait_for_timeout(250); s2 = await pg.evaluate("() => __t.screen")
        await pg.keyboard.press('h'); await pg.wait_for_timeout(250); s3 = await pg.evaluate("() => __t.screen")
        check([s1, s2, s3] == ['s-side', 's-dasha', 's-home'], f'3 b, d and h open their screens ({[s1, s2, s3]})')
        await pg.keyboard.press('n'); await pg.wait_for_timeout(300)
        st = await pg.evaluate("() => [__t.screen, document.activeElement && document.activeElement.id]")
        check(st == ['s-new', 'iName'], f'3 n opens a new kundli with the cursor in the name box ({st})')
        await pg.keyboard.type('hdb'); await pg.wait_for_timeout(200)
        st = await pg.evaluate("() => [__t.screen, document.querySelector('#iName').value]")
        check(st == ['s-new', 'hdb'], f'3 the same letters typed in a box stay in the box ({st})')
        await pg.evaluate("() => document.activeElement.blur()"); await pg.keyboard.press('/'); await pg.wait_for_timeout(300)
        check(await pg.evaluate("() => document.activeElement && document.activeElement.id") == 'profSearch', '3 / goes to the search box')
        await pg.evaluate("() => document.activeElement.blur()"); await pg.keyboard.press('?'); await pg.wait_for_timeout(200)
        check(await pg.is_visible('.kbov') and 'New kundli' in await pg.inner_text('.kbov'), '3 ? lists the shortcuts')
        await pg.keyboard.press('h'); await pg.wait_for_timeout(150)
        check(await pg.evaluate("() => __t.screen") == 's-new', '3 keys do nothing while the list is open')
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(150)
        check(not await pg.is_visible('.kbov'), '3 Escape closes it')
        check(not errs, f'no page errors ({errs[:2]})')
        await b.close()
    print(f'\n{len(passes)} passed, {len(fails)} failed')
    sys.exit(1 if fails else 0)

asyncio.run(main())
