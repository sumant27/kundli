"""Adds up the parts of the 5000-kundli audit: python3 total.py many-*.txt"""
import re, sys
num = lambda s: int(s.replace(',', '')); k = c = 0; parts = 0; bad = []; W = {}; lang = {}
for f in sys.argv[1:]:
    s = open(f, encoding='utf-8').read(); parts += 1
    m = re.search(r'^([\d,]+) kundlis, ([\d,]+) comparisons', s, re.M)
    if m: k += num(m[1]); c += num(m[2])
    for m in re.finditer(r'^([a-z]{2}): (.*births.*)$', s, re.M):
        for x in m[2].split(', '):
            n, w = x.split(' ', 1); W[w] = W.get(w, 0) + num(n)
        lang[m[1]] = lang.get(m[1], 0) + num(m[2].split(' ')[0])
    ok = len(re.findall(r'^(?:no difference|no fault)$', s, re.M)); want = len(re.findall(r'^== ', s, re.M))
    if ok != want or not want: bad.append(f'{f}: {ok} of {want} parts without a fault; ' + '; '.join(x[:220] for x in re.findall(r'^(?:FAIL|FAULT|page error|Traceback).*$', s, re.M)[:6]))
print(f'{parts} parts: numbers {k:,} kundlis, {c:,} comparisons; words ' + ', '.join(f'{n:,} {w}' for w, n in W.items()) + ' (births by language: ' + ', '.join(f'{l} {n}' for l, n in sorted(lang.items())) + ')')
print('\n'.join('FAIL ' + b for b in bad) if bad else 'many random kundlis: no difference, no fault')
