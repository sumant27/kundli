"""Swiss Ephemeris reference for Uranus, Neptune and Pluto (2.2.0): swetest of the Swiss Ephemeris C library with its own
JPL-based file sepl_18.se1 (not the Moshier series). 400 random moments 1900-2100, plus 100 in 1800-1900 for Uranus and
Neptune. For each: sidereal (Lahiri, -sid1) longitude and daily speed, and the tropical longitude. Written to
tests/se-outer-reference.json for tests/outer_planets.test.cjs.
Run: python3 tools/audit/se_outer.py /path/to/swetest /path/to/ephe"""
import json, os, random, subprocess, sys
swetest, ephe = sys.argv[1], sys.argv[2]
assert os.path.exists(os.path.join(ephe, 'sepl_18.se1')), 'sepl_18.se1 missing'
NAMES = {'Uranus': 'Uranus', 'Neptune': 'Neptune', 'Pluto': 'Pluto'}
def call(jd, sid):
    args = [swetest, '-edir' + ephe, f'-bj{jd:.8f}', '-ut', '-p789', '-fPls', '-head'] + (['-sid1'] if sid else [])
    out = subprocess.run(args, capture_output=True, text=True, check=True).stdout
    if 'Moshier' in out or 'not found' in out: raise SystemExit('swetest did not use the Swiss Ephemeris files:\n' + out)
    r = {}
    for line in out.splitlines():
        name = line[:17].strip(); f = line[17:].split()
        if name in NAMES: r[NAMES[name]] = (float(f[0]), float(f[1]))
    assert len(r) == 3, out
    return r
random.seed(2200)
cases = []
for i in range(500):
    jd = random.uniform(2415020.5, 2488069.5) if i < 400 else random.uniform(2378496.5, 2415020.5)  # 1900-2100, then 1800-1900
    s, t = call(jd, True), call(jd, False)
    cases.append({'jdUT': jd, 'sid': {k: v[0] for k, v in s.items()}, 'speed': {k: v[1] for k, v in s.items()}, 'trop': {k: v[0] for k, v in t.items()}})
dst = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'tests', 'se-outer-reference.json')
json.dump({'source': 'Swiss Ephemeris swetest (C library) with sepl_18.se1; Lahiri (-sid1) and tropical; Uranus, Neptune, Pluto', 'cases': cases}, open(dst, 'w'), separators=(',', ':'))
print(len(cases), 'moments written to', dst)
