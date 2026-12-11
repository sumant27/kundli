"""200 random moments 1900-2099: sidereal (Lahiri) positions of the planets and nodes, and the ascendant at a random place,
from Swiss Ephemeris (pyswisseph, Moshier mode if no ephemeris files), written to tools/audit/logs/se_sample.json for
se_compare.cjs. Run: python tools/audit/se_sample.py && node tools/audit/se_compare.cjs"""
import json, os, random
import swisseph as swe
random.seed(1211); swe.set_sid_mode(swe.SIDM_LAHIRI)
P = {'Sun': swe.SUN, 'Moon': swe.MOON, 'Mercury': swe.MERCURY, 'Venus': swe.VENUS, 'Mars': swe.MARS, 'Jupiter': swe.JUPITER, 'Saturn': swe.SATURN}
out = []
for i in range(200):
    jd = random.uniform(swe.julday(1900, 1, 1, 0), swe.julday(2099, 12, 31, 0)); lat = round(random.uniform(-60, 66), 3); lon = round(random.uniform(-180, 180), 3)
    r = {'jdUT': jd, 'lat': lat, 'lon': lon, 'sid': {}}
    for k, b in P.items(): r['sid'][k] = swe.calc_ut(jd, b, swe.FLG_SIDEREAL | swe.FLG_MOSEPH)[0][0]
    r['sid']['MeanRahu'] = swe.calc_ut(jd, swe.MEAN_NODE, swe.FLG_SIDEREAL | swe.FLG_MOSEPH)[0][0]
    r['sid']['TrueRahu'] = swe.calc_ut(jd, swe.TRUE_NODE, swe.FLG_SIDEREAL | swe.FLG_MOSEPH)[0][0]
    cusps, ascmc = swe.houses_ex(jd, lat, lon, b'P', swe.FLG_SIDEREAL)
    r['asc'] = ascmc[0]; out.append(r)
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logs'); os.makedirs(d, exist_ok=True)
json.dump({'source': 'pyswisseph ' + swe.version + ' (Moshier)', 'cases': out}, open(os.path.join(d, 'se_sample.json'), 'w'))
print(len(out), 'moments')
