"""1000 random moments 1900-2099: sidereal (Lahiri) positions of the planets and nodes, and the ascendant at a random place
(60°S to 66°N), from Swiss Ephemeris with its own ephemeris files (sepl_18.se1, semo_18.se1: the full JPL-based Swiss
Ephemeris, not the shorter Moshier series). Written to tools/audit/logs/se_sample.json for se_compare.cjs.
Run: python tools/audit/se_sample.py /path/to/ephe && node tools/audit/se_compare.cjs
(the ephemeris folder of PyJHora, jhora/data/ephe, holds the files)."""
import json, os, random, sys
import swisseph as swe
ephe = sys.argv[1]
assert os.path.exists(os.path.join(ephe, 'sepl_18.se1')) and os.path.exists(os.path.join(ephe, 'semo_18.se1')), 'ephemeris files missing'
swe.set_ephe_path(ephe)
random.seed(1211); swe.set_sid_mode(swe.SIDM_LAHIRI)
P = {'Sun': swe.SUN, 'Moon': swe.MOON, 'Mercury': swe.MERCURY, 'Venus': swe.VENUS, 'Mars': swe.MARS, 'Jupiter': swe.JUPITER, 'Saturn': swe.SATURN}
F = swe.FLG_SIDEREAL | swe.FLG_SWIEPH
out = []
for i in range(1000):
    jd = random.uniform(swe.julday(1900, 1, 1, 0), swe.julday(2099, 12, 31, 0)); lat = round(random.uniform(-60, 66), 3); lon = round(random.uniform(-180, 180), 3)
    r = {'jdUT': jd, 'lat': lat, 'lon': lon, 'sid': {}}
    for k, b in P.items():
        x, flag = swe.calc_ut(jd, b, F)
        assert flag & swe.FLG_SWIEPH, 'Swiss Ephemeris files not used'   # fails if it fell back to Moshier
        r['sid'][k] = x[0]
    r['sid']['MeanRahu'] = swe.calc_ut(jd, swe.MEAN_NODE, F)[0][0]
    r['sid']['TrueRahu'] = swe.calc_ut(jd, swe.TRUE_NODE, F)[0][0]
    cusps, ascmc = swe.houses_ex(jd, lat, lon, b'P', swe.FLG_SIDEREAL)
    r['asc'] = ascmc[0]; out.append(r)
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logs'); os.makedirs(d, exist_ok=True)
json.dump({'source': 'pyswisseph ' + swe.version + ' with the Swiss Ephemeris files sepl_18 and semo_18', 'cases': out}, open(os.path.join(d, 'se_sample.json'), 'w'))
print(len(out), 'moments')
