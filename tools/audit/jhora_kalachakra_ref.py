"""PyJHora reference for Kalachakra dasha (2.2.0): the BPHS reading of R. Santhanam (PyJHora's SANTHANAM method), Moon based,
maha and antar dashas with exact start and end. 200 random charts (1900-2099) and 60 with the Moon a little inside or past a
pada edge. Same settings as tools/audit/jhora_wide_ref.py (Lahiri, mean node, 365.25-day dasha year). Needs PyJHora and
pyswisseph on PYTHONPATH; random, made-up births only.
Run:  python tools/audit/jhora_kalachakra_ref.py   (writes tools/audit/logs/jhora_kalachakra.json)"""
import json, os, random
import swisseph as swe
from jhora.panchanga import drik
from jhora import utils, const
from jhora.horoscope.dhasa.raasi import kalachakra

drik.set_ayanamsa_mode('LAHIRI')
const.set_node_mode(False)
const.dhasa_year_duration_default = const.DHASA_YEAR_DURATION.MEAN_TROPICAL_YEAR
const.tropical_year = 365.25

def local_from_jd(jd_ut, tz):
    y, m, d, h = swe.revjul(jd_ut + tz / 24)
    hh = int(h); mi = int(round((h - hh) * 60))
    if mi == 60: hh, mi = hh + 1, 0
    if hh == 24:
        y, m, d, _ = swe.revjul(swe.julday(y, m, d, 0) + 1); hh = 0
    return (y, m, d), (hh, mi, 0)

rnd = random.Random(20261219)
CHARTS = []
for i in range(200):
    y = rnd.randint(1900, 2099); m = rnd.randint(1, 12); d = rnd.randint(1, 28); hh = rnd.randint(0, 23); mi = rnd.randint(0, 59)
    lat = round(rnd.uniform(-60, 60), 2); lon = round(rnd.uniform(-179, 179), 2); tz = round(lon / 15 * 2) / 2
    CHARTS.append((f'r{i:03d}', (y, m, d), (hh, mi, 0), lat, lon, tz, 'random'))
swe.set_sid_mode(swe.SIDM_LAHIRI)
def moon(jd): return swe.calc_ut(jd, swe.MOON, swe.FLG_SIDEREAL)[0][0]
for i in range(60):
    lat = round(rnd.uniform(-55, 55), 2); lon = round(rnd.uniform(-179, 179), 2); tz = round(lon / 15 * 2) / 2
    jd = swe.julday(rnd.randint(1900, 2099), rnd.randint(1, 12), rnd.randint(1, 28), 12.0)
    off = rnd.choice([-1, 1]) * rnd.uniform(0.01, 0.05)
    edge = (int(moon(jd) / (10 / 3)) + 1) * 10 / 3 + off   # a pada edge (3°20')
    for _ in range(8): jd += (((edge - moon(jd) + 180) % 360) - 180) / 13.2
    jd = round(jd * 1440) / 1440
    dob, tob = local_from_jd(jd - tz / 24 + tz / 24, tz) if False else local_from_jd(jd, tz)
    CHARTS.append((f'b{i:02d}', dob, tob, lat, lon, tz, 'pada-edge'))

out = {'meta': {'source': 'PyJHora (git 6fca147) kalachakra SANTHANAM on pyswisseph 2.10.04', 'year': 365.25}, 'charts': []}
for cid, dob, tob, lat, lon, tz, kind in CHARTS:
    place = drik.Place('x', lat, lon, tz)
    jd = utils.julian_day_number(drik.Date(*dob), tob)
    moon_lon = drik.dhasavarga(jd, place, divisional_chart_factor=1)[1][1][0] if False else None
    md = kalachakra.get_dhasa_antardhasa(drik.Date(*dob), tob, place, dhasa_level_index=1, dhasa_method=const.KALACHAKRA_TYPE.SANTHANAM, return_exact_bounds=True)
    ad = kalachakra.get_dhasa_antardhasa(drik.Date(*dob), tob, place, dhasa_level_index=2, dhasa_method=const.KALACHAKRA_TYPE.SANTHANAM, return_exact_bounds=True)
    jd_ut = jd - tz / 24
    out['charts'].append({'id': cid, 'kind': kind, 'dob': list(dob), 'tob': list(tob), 'lat': lat, 'lon': lon, 'tz': tz, 'jdUT': jd_ut,
                          'moon': moon(jd_ut),
                          'md': [[r[0][0], r[1] - tz / 24, r[2] - tz / 24, r[3]] for r in md],
                          'ad': [[r[0][0], r[0][1], r[1] - tz / 24, r[2] - tz / 24, r[3]] for r in ad]})
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logs', 'jhora_kalachakra.json')
json.dump(out, open(dst, 'w'), separators=(',', ':'))
print(len(out['charts']), 'charts written to', dst)
