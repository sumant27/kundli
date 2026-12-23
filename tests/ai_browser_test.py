"""The AI parts of the app in a real browser, against stand-ins for the AI companies (no real account is used, nothing leaves
this computer): every request the app sends is checked against the company's published interface, and the answers come back
the way those companies send them.
  - OpenRouter sign-in (PKCE, as in openrouter.ai/docs/guides/overview/auth/oauth): the sign-in address, the way back with
    code and state, the key exchange (the code verifier must match the challenge), the key saved; a wrong state, an expired
    sign-in and a refused exchange are each turned down with the right message.
  - Own keys for Gemini, OpenAI (ChatGPT), Claude (Anthropic) and OpenRouter: the right headers, the model list, a question
    answered as a stream, the chart details inside the question.
  - Errors: wrong key, no credit, rate limit and no network each give their own message.
  - "Only for this session": the key goes to session storage, not local storage.
  - No key: no "copy it to your chat app" button anywhere; a typed question is answered in place, without any AI or network.
  - The phone apps: the login opens in the phone's browser with this app's own small page as the way back; that page opens the
    app again, which takes the code only for the login it started itself.
Run: python tests/ai_browser_test.py"""
import asyncio, base64, hashlib, json, os, re, sys, tempfile, threading, functools, http.server, socketserver, urllib.parse
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []
def check(ok, msg):
    print(('ok   ' if ok else 'FAIL ') + msg)
    if not ok: fails.append(msg)

def page_dir():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}')
    js = js.replace("s.viewMode === 'expert' || (!s.viewMode && s.homeMode === 'pro')", "s.viewMode !== 'saral'")   # this file reads the full technical screens (Expert view)
    js = js[:-1] + '\nwindow.__t = { go, t };\n}'
    d = tempfile.mkdtemp(prefix='kundli-ai-'); open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):])
    return d

def serve(d):
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Quiet, directory=d)
    s = socketserver.TCPServer(('127.0.0.1', 0), h); threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, f'http://127.0.0.1:{s.server_address[1]}/index.html'

def sse(chunks):
    return ''.join(f'data: {json.dumps(c)}\n\n' for c in chunks)

STREAM = {
    'gemini': lambda t: sse([{'candidates': [{'content': {'parts': [{'text': w}]}}]} for w in t]),
    'anthropic': lambda t: sse([{'type': 'message_start'}] + [{'type': 'content_block_delta', 'delta': {'type': 'text_delta', 'text': w}} for w in t] + [{'type': 'message_stop'}]),
    'openai': lambda t: sse([{'choices': [{'delta': {'content': w}}]} for w in t]) + 'data: [DONE]\n\n',
}
STREAM['openrouter'] = STREAM['openai']
MODELS = {
    'gemini': {'models': [{'name': 'models/gemini-flash-latest', 'supportedGenerationMethods': ['generateContent']}, {'name': 'models/gemini-2.5-pro', 'supportedGenerationMethods': ['generateContent']}]},
    'openai': {'data': [{'id': 'gpt-4o-mini'}, {'id': 'gpt-4o'}]},
    'anthropic': {'data': [{'id': 'claude-sonnet-4-5'}, {'id': 'claude-haiku-4-5'}]},
    'openrouter': {'data': [{'id': 'google/gemini-2.0-flash-exp:free', 'pricing': {'prompt': '0', 'completion': '0'}}, {'id': 'openai/gpt-4o', 'pricing': {'prompt': '0.0000025', 'completion': '0.00001'}}]},
}
KEYS = {'gemini': 'AIzaTESTKEY000000000000000000000000000', 'openai': 'sk-proj-TESTKEY0000000000', 'anthropic': 'sk-ant-api03-TESTKEY0000', 'openrouter': 'sk-or-v1-TESTKEY0000'}

class Fake:
    """Stand-in for the four AI companies; records what the app sent and checks it."""
    def __init__(self): self.mode = 'ok'; self.seen = []; self.oauth = {}; self.exchanges = 0
    async def handle(self, route):
        req = route.request; u = urllib.parse.urlparse(req.url); hd = {k.lower(): v for k, v in req.headers.items()}
        cors = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': 'GET, POST, OPTIONS'}
        if req.method == 'OPTIONS': return await route.fulfill(status=204, headers=cors)
        host, p = u.netloc, u.path
        prov = 'gemini' if 'googleapis' in host else 'anthropic' if 'anthropic' in host else 'openai' if 'openai.com' in host else 'openrouter' if 'openrouter' in host else None
        if host == 'openrouter.ai' and p == '/auth':      # the sign-in page: come back the way OpenRouter does
            q = dict(urllib.parse.parse_qsl(u.query)); self.oauth = q
            st = q.get('state', '') if self.mode != 'bad-state' else 'someone-else'
            back = q['callback_url'] + ('&' if '?' in q['callback_url'] else '?') + urllib.parse.urlencode({'code': 'TESTCODE123', 'state': st})
            return await route.fulfill(status=302, headers={'Location': back})
        if host == 'openrouter.ai' and p == '/api/v1/auth/keys':
            self.exchanges += 1
            b = json.loads(req.post_data or '{}'); ch = base64.urlsafe_b64encode(hashlib.sha256(b.get('code_verifier', '').encode()).digest()).decode().rstrip('=')
            ok = b.get('code') == 'TESTCODE123' and b.get('code_challenge_method') == 'S256' and ch == self.oauth.get('code_challenge')
            self.seen.append(('exchange', ok))
            if self.mode == 'refuse' or not ok: return await route.fulfill(status=400, headers=cors, content_type='application/json', body=json.dumps({'error': {'message': 'Invalid code'}}))
            return await route.fulfill(status=200, headers=cors, content_type='application/json', body=json.dumps({'key': 'sk-or-v1-FROMLOGIN', 'user_id': 'u1'}))
        if prov is None: return await route.fulfill(status=200, headers=cors, content_type='application/json', body='{"results":[]}')
        key = {'gemini': hd.get('x-goog-api-key'), 'anthropic': hd.get('x-api-key')}.get(prov) or (hd.get('authorization', '').replace('Bearer ', '') or None)
        if req.method == 'GET':
            self.seen.append(('models', prov, key, hd))
            return await route.fulfill(status=200, headers=cors, content_type='application/json', body=json.dumps(MODELS[prov]))
        body = req.post_data or ''
        self.seen.append(('ask', prov, key, hd, body))
        if self.mode == 'offline': return await route.abort()
        st = {'401': 401, '402': 402, '429': 429}.get(self.mode)
        if st: return await route.fulfill(status=st, headers=cors, content_type='application/json', body=json.dumps({'error': {'message': f'test {st}'}}))
        return await route.fulfill(status=200, headers={**cors, 'Content-Type': 'text/event-stream'}, body=STREAM[prov](['Namaste, ', f'jawab {prov} se.']))

async def make_chart(pg):
    await pg.click('#bNewTop'); await pg.wait_for_timeout(80)
    await pg.fill('#iName', 'AI Test'); await pg.fill('#iDate', '1990-05-10'); await pg.fill('#iTime', '10:30')
    await pg.type('#iPlace', 'Delhi', delay=5); await pg.wait_for_timeout(150); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(100)
    await pg.click('#f button[type=submit]'); await pg.wait_for_timeout(500)

async def open_ai_settings(pg):
    await pg.evaluate("__t.go('s-report')"); await pg.wait_for_timeout(200)
    await pg.evaluate("document.querySelector('#aiSet').open = true; document.querySelectorAll('#aiSet details').forEach(d => { d.open = true; })"); await pg.wait_for_timeout(100)

async def main():
    d = page_dir(); srv, url = serve(d); fake = Fake()
    async with async_playwright() as p:
        b = await p.chromium.launch()
        async def fresh():
            ctx = await b.new_context(viewport={'width': 1280, 'height': 900})
            await ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin=url.rsplit('/', 1)[0])
            await ctx.route('https://**/*', fake.handle)
            pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(url); await pg.wait_for_timeout(700)
            return ctx, pg, errs
        T = lambda pg, k: pg.evaluate(f"__t.t('{k}')")

        # ---- OpenRouter sign-in: there and back ----
        ctx, pg, errs = await fresh(); fake.mode = 'ok'; fake.exchanges = 0
        await make_chart(pg); await open_ai_settings(pg)
        await pg.click('#bOrLogin'); await pg.wait_for_url(re.compile(r'.*index\.html.*'), timeout=10000); await pg.wait_for_timeout(1500)
        q = fake.oauth
        check(q.get('callback_url') == url and q.get('code_challenge_method') == 'S256' and len(q.get('code_challenge', '')) == 43 and len(q.get('state', '')) >= 16,
              f"sign-in address: callback, S256 challenge and state ({sorted(q)})")
        check(fake.exchanges == 1 and ('exchange', True) in fake.seen, 'code exchanged once, with the verifier that matches the challenge')
        saved = await pg.evaluate("JSON.parse(localStorage.getItem('kundli-ai-v1') || 'null')")
        check(saved and saved.get('p') == 'openrouter' and saved.get('key') == 'sk-or-v1-FROMLOGIN', 'OpenRouter key saved after sign-in')
        check('code=' not in pg.url, 'the code is taken out of the address')
        check(not await pg.evaluate("sessionStorage.getItem('kundli-or-ver') || localStorage.getItem('kundli-or-ver')"), 'the one-time verifier is removed')
        check(not errs, f'no script errors {errs[:1]}')
        await ctx.close()
        for mode, label, want in [('bad-state', 'a wrong state', 'aiLoginFail'), ('refuse', 'a refused exchange', 'aiLoginFail'), ('expired', 'a sign-in older than 30 minutes', 'aiLoginExp')]:
            ctx, pg, errs = await fresh(); fake.mode = mode if mode != 'expired' else 'ok'; fake.exchanges = 0
            if mode == 'expired':   # the way back arrives 31 minutes after the sign-in began
                await ctx.add_init_script("if (location.search.includes('code=')) { const n = Date.now; Date.now = () => n() + 31 * 60 * 1000; }")
            await open_ai_settings(pg); await pg.click('#bOrLogin'); await pg.wait_for_url(re.compile(r'.*index\.html.*'), timeout=10000); await pg.wait_for_timeout(1200)
            st = await pg.inner_text('#aiState'); want_t = await T(pg, want)
            check(st.startswith(want_t) and not await pg.evaluate("localStorage.getItem('kundli-ai-v1')"), f'{label}: turned down ("{st[:50]}")')
            if mode in ('bad-state', 'expired'): check(fake.exchanges == 0, f'{label}: the code is never exchanged')
            await ctx.close()

        # ---- own keys, four companies: headers, model list, a streamed answer ----
        for prov in ['gemini', 'openai', 'anthropic', 'openrouter']:
            ctx, pg, errs = await fresh(); fake.mode = 'ok'; fake.seen = []
            await make_chart(pg); await open_ai_settings(pg)
            await pg.fill('#gmKey', KEYS[prov]); await pg.click('#bGmSave'); await pg.wait_for_timeout(800)
            models = [s for s in fake.seen if s[0] == 'models']
            check(models and models[-1][1] == prov and (prov == 'openrouter' or models[-1][2] == KEYS[prov]), f'{prov}: key recognised, model list asked with the key')
            if prov == 'anthropic': check(models and models[-1][3].get('anthropic-version') == '2023-06-01', 'anthropic: version header')
            check((await pg.inner_text('#aiState')).strip() != '' and await pg.evaluate("!!JSON.parse(localStorage.getItem('kundli-ai-v1')||'null')"), f'{prov}: key saved and shown as working')
            await pg.evaluate("__t.go('s-qa')"); await pg.wait_for_timeout(200)
            await pg.fill('#iAsk', 'Meri naukri kab badlegi?'); await pg.click('#bAsk'); await pg.wait_for_timeout(1200)
            out = await pg.inner_text('#askOut')
            ask = [s for s in fake.seen if s[0] == 'ask']
            check(f'jawab {prov} se' in out, f'{prov}: streamed answer shown ("{out[:40]}")')
            check(ask and ask[-1][2] == KEYS[prov] and 'Meri naukri kab badlegi?' in ask[-1][4] and 'AI Test' in ask[-1][4], f'{prov}: question sent with the key and the chart details')
            check(not errs, f'{prov}: no script errors {errs[:1]}')
            if prov == 'openai':     # the errors, one by one
                for mode, key in [('401', 'aiBadKey'), ('402', 'aiCredit'), ('429', 'limited'), ('offline', 'aiNet')]:
                    fake.mode = mode; await pg.click('#bAsk'); await pg.wait_for_timeout(700)
                    out = (await pg.inner_text('#askOut')).strip(); want_t = (await T(pg, key)).strip()
                    check(out == want_t, f'error {mode}: "{out[:50]}"')
                fake.mode = 'ok'
            await ctx.close()

        # ---- key only for this session ----
        ctx, pg, errs = await fresh(); fake.mode = 'ok'
        await open_ai_settings(pg); await pg.check('#aiSess'); await pg.fill('#gmKey', KEYS['gemini']); await pg.click('#bGmSave'); await pg.wait_for_timeout(800)
        check(await pg.evaluate("!localStorage.getItem('kundli-ai-v1') && !!sessionStorage.getItem('kundli-ai-v1')"), 'only for this session: key in session storage, not in local storage')
        await ctx.close()

        # ---- no key: answered in the app itself, and nothing asks the person to copy anything to a chat app ----
        ctx, pg, errs = await fresh(); fake.seen = []
        await make_chart(pg); await pg.evaluate("__t.go('s-qa')"); await pg.wait_for_timeout(200)
        await pg.fill('#iAsk', 'Shaadi kab hogi?'); await pg.click('#bQa23'); await pg.wait_for_timeout(300)
        out = await pg.inner_text('#qAns')
        check(len(out) > 200 and re.search(r'(19|20)\d\d', out), f'typed question answered in place with a reason and dates ({len(out)} characters)')
        check(not [x for x in fake.seen if x[0] in ('ask', 'models')], 'nothing sent to any AI company')
        check(await pg.locator('.chatapps, [data-chat]').count() == 0, 'no chat-app copy buttons on the page')
        for lang in ['hn', 'hi', 'en', 'sa', 'ta', 'te', 'kn', 'ml', 'ur']:
            await pg.select_option('#uiSel', lang); await pg.evaluate("document.querySelector('#aiSet').open = true"); await pg.wait_for_timeout(150)
            tx = await pg.evaluate("['aiSetNote','aiNoKey','aiLoginNote'].map(k => __t.t(k)).join(' ')")
            check('undefined' not in tx and not re.search(r'(copy|कॉपी|نقل).{0,60}(chat app|चैट ऐप|چیٹ ایپ)', tx), f'{lang}: AI texts do not send the person to a chat app')
        check(not errs, f'no script errors {errs[:1]}'); await ctx.close()

        # ---- the phone apps ----
        for shell in ['KundliAndroid', 'KundliIOS']:
            ctx, pg, errs = await fresh(); fake.mode = 'ok'; fake.exchanges = 0
            await ctx.add_init_script(f'window.{shell} = {{ save() {{}}, print() {{}} }};'); outside = []
            async def nav(route): outside.append(route.request.url); await route.fulfill(status=204)    # the shell hands this address to the phone's browser
            await pg.route('https://openrouter.ai/auth?**', nav); await pg.reload(); await pg.wait_for_timeout(700)
            await make_chart(pg); await pg.evaluate("__t.go('s-qa')"); await pg.click('#bAiCon'); await pg.wait_for_timeout(700)
            q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(outside[-1]).query)); fake.oauth = q
            check(q.get('callback_url', '').startswith('https://sumant27.github.io/') and q['callback_url'].endswith('/app-login.html') and len(q.get('state', '')) >= 16, f'{shell}: login address with the way back')
            # the small page, as the phone's browser shows it
            lp = await ctx.new_page(); await lp.route('**/app-login.html*', lambda r: r.fulfill(status=200, content_type='text/html', body=open(os.path.join(ROOT, 'app-login.html'), encoding='utf-8').read()))
            await lp.goto(url.rsplit('/', 1)[0] + '/app-login.html?' + urllib.parse.urlencode({'code': 'TESTCODE123', 'state': q['state']})); await lp.wait_for_timeout(200)
            href = await lp.get_attribute('#open', 'href'); back = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(href).query))
            check(href.startswith('io.github.sumant27.kundli://login?') and back == {'code': 'TESTCODE123', 'state': q['state']} and 'code=' not in lp.url, f'{shell}: the page opens the app again with the code'); await lp.close()
            await pg.evaluate("window.__loginBack('TESTCODE123', 'someone-elses-state')"); await pg.wait_for_timeout(300)
            check(fake.exchanges == 0 and (await pg.inner_text('#aiState')).startswith(await T(pg, 'aiLoginFail')), f'{shell}: a wrong state is turned down')
            await pg.evaluate("a => window.__loginBack(a.code, a.state)", back); await pg.wait_for_timeout(1200)
            saved = await pg.evaluate("JSON.parse(localStorage.getItem('kundli-ai-v1') || 'null')")
            check(saved and saved.get('key') == 'sk-or-v1-FROMLOGIN' and fake.exchanges == 1 and await pg.is_visible('#bAsk'), f'{shell}: logged in, the AI question button is there')
            await pg.evaluate("a => window.__loginBack(a.code, a.state)", back); await pg.wait_for_timeout(300)
            check(fake.exchanges == 1, f'{shell}: the same code is not taken twice'); check(not errs, f'{shell}: no script errors {errs[:1]}')
            if shell != 'KundliIOS': await ctx.close()
        await ctx.close(); await b.close()
    srv.shutdown()
    print('AI test ' + ('passed' if not fails else f'FAILED ({len(fails)})'))
    sys.exit(1 if fails else 0)

asyncio.run(main())
