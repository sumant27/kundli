"""Many random kundlis, all done by the machine. Needs playwright with chromium.
  python3 many.py numbers <first> <count>              the app's numbers against a second program (check.py) written apart from it
  python3 many.py words <first> <count> <lang> <full>  every page read back: one verdict for one thing, one word for one stretch of time,
                                                       better times only in good spells, the same yogas everywhere, no broken text
                                                       (full: 0 the main pages, 1 every simple page, 2 the Expert pages too)
Prints a summary; the exit code is 1 when anything differs."""
import asyncio, json, os, re, subprocess, sys, tempfile
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

def page():   # the app as it is, with one way in for the audit
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}'); js = js[:-1] + '\nwindow.__audit = s => eval(s);\n}'
    f = os.path.join(tempfile.mkdtemp(prefix='kundli-many-'), 'index.html'); open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):]); return 'file://' + f

async def run(script, chunks):
    src = open(os.path.join(HERE, script), encoding='utf-8').read(); out, errs = [], []
    async with async_playwright() as p:
        b = await p.chromium.launch(); url = page()
        for a in chunks:   # a fresh page for each chunk keeps the memory small
            c = await b.new_context(viewport={'width': 1280, 'height': 900}); g = await c.new_page(); g.set_default_timeout(3600000); g.on('pageerror', lambda e: errs.append(str(e)[:300]))
            await c.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', body='{"results":[]}'))
            await g.goto(url); await g.wait_for_timeout(400)
            out.append(await g.evaluate("s => window.__audit('(async () => {' + s + '})()')", src.replace('__ARGS__', json.dumps(a)))); await c.close()
        await b.close()
    return out, errs

def main():
    mode, first, count = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); step = 125 if mode == 'numbers' else 40
    lang, full = (sys.argv[4:] + ['hn', '2'][len(sys.argv) - 4:])[:2]
    parts = [(i, min(step, first + count - i)) for i in range(first, first + count, step)]
    if mode == 'numbers':
        out, errs = asyncio.run(run('dump.js', [f'{a} {n}' for a, n in parts])); f = os.path.join(tempfile.mkdtemp(prefix='kundli-many-'), 'dump.txt')
        open(f, 'w', encoding='utf-8').write('\n'.join(out) + '\n'); r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), f], capture_output=True, text=True)
        print((r.stdout + r.stderr[-3000:]).rstrip()); [print('page error', e) for e in errs]; return 1 if r.returncode or errs or not re.search(r'^no difference$', r.stdout, re.M) else 0
    out, errs = asyncio.run(run('words.js', [f'{a} {n} {lang} {full}' for a, n in parts])); cnt, faults = {}, {}
    for z in map(json.loads, out):
        for k, v in z['cnt'].items(): cnt[k] = cnt.get(k, 0) + v
        for k, v in z['faults'].items(): o = faults.setdefault(k, {'n': 0, 'eg': []}); o['n'] += v['n']; o['eg'] = (o['eg'] + v['eg'])[:4]
    print(f"{lang}: " + ', '.join(f'{v:,} {k}' for k, v in cnt.items()))
    for k, v in sorted(faults.items(), key=lambda x: -x[1]['n']): print(f"FAULT {k}: {v['n']}\n   " + '\n   '.join(v['eg']))
    [print('page error', e) for e in errs[:10]]; print('no fault' if not faults and not errs else f'{len(faults)} kinds of faults'); return 1 if faults or errs else 0

if __name__ == '__main__': sys.exit(main())
