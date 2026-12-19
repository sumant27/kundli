"""A fresh Swiss Ephemeris reference, made with the swetest program of the Swiss Ephemeris C library and its own JPL-based files
(sepl_18.se1, semo_18.se1), not the Moshier series. 600 random moments 1900-2100: 400 at ordinary latitudes (60 S to 66 N) and
200 beyond the polar circles (66.6 to 89 degrees north and south), each at a random longitude. For each: the sidereal (Lahiri)
longitude and daily speed of the Sun to Saturn and of the mean and true node, the ascendant and MC (sidereal), and the Sun's
and Moon's apparent right ascension and declination (true equator and equinox of date). Written to tests/se-fresh-reference.json
for tests/se_fresh.test.cjs.
Run: python3 tools/audit/se_fresh.py /path/to/swetest /path/to/ephe"""
import json, os, random, subprocess, sys
swetest, ephe = sys.argv[1], sys.argv[2]
for f in ('sepl_18.se1', 'semo_18.se1'): assert os.path.exists(os.path.join(ephe, f)), f + ' missing'
NAMES = {'Sun': 'Sun', 'Moon': 'Moon', 'Mercury': 'Mercury', 'Venus': 'Venus', 'Mars': 'Mars', 'Jupiter': 'Jupiter', 'Saturn': 'Saturn', 'mean Node': 'MeanRahu', 'true Node': 'TrueRahu'}
def run(jd, lat, lon):
    out = subprocess.run([swetest, '-edir' + ephe, f'-bj{jd:.8f}', '-ut', '-sid1', '-p0123456mt', '-fPls', '-head', f'-house{lon},{lat},O'], capture_output=True, text=True, check=True).stdout
    if 'Moshier' in out or 'not found' in out: raise SystemExit('swetest did not use the Swiss Ephemeris files:\n' + out)
    r = {'jdUT': jd, 'lat': lat, 'lon': lon, 'sid': {}, 'speed': {}, 'ra': {}, 'dec': {}}
    for line in out.splitlines():
        name = line[:17].strip(); f = line[17:].split()
        if name in NAMES:
            k = NAMES[name]; r['sid'][k] = float(f[0]); r['speed'][k] = float(f[1])
        elif name == 'Ascendant': r['asc'] = float(f[0])
        elif name == 'MC': r['mc'] = float(f[0])
    # right ascension and declination of date come from a second call without -sid1: with it, swetest gives them in the
    # sidereal frame, not against the true equator and equinox of date
    out2 = subprocess.run([swetest, '-edir' + ephe, f'-bj{jd:.8f}', '-ut', '-p01', '-fPad', '-head'], capture_output=True, text=True, check=True).stdout
    for line in out2.splitlines():
        name = line[:17].strip(); f = line[17:].split()
        if name in ('Sun', 'Moon'): r['ra'][name] = float(f[0]); r['dec'][name] = float(f[1])
    assert len(r['sid']) == 9 and 'asc' in r and 'mc' in r and len(r['ra']) == 2, out
    return r
random.seed(1219)
J0, J1 = 2415020.5, 2488069.5   # 1900-01-01 to 2100-12-31
cases = []
for i in range(400): cases.append(run(random.uniform(J0, J1), round(random.uniform(-60, 66), 3), round(random.uniform(-180, 180), 3)))
for i in range(200): cases.append(run(random.uniform(J0, J1), round(random.choice([1, -1]) * random.uniform(66.6, 89), 3), round(random.uniform(-180, 180), 3)))
ver = 'Swiss Ephemeris ' + (subprocess.run(['grep', '-o', 'SE_VERSION *"[^"]*"', os.path.join(os.path.dirname(swetest), 'sweph.h')], capture_output=True, text=True).stdout.split('"')[1:2] or ['?'])[0]
dst = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'tests', 'se-fresh-reference.json')
json.dump({'source': 'Swiss Ephemeris swetest (C library) with sepl_18.se1 and semo_18.se1; Lahiri (-sid1); houses -house lon,lat,O', 'swetest': ver, 'cases': cases}, open(dst, 'w'), separators=(',', ':'))
print(len(cases), 'moments written to', dst)
