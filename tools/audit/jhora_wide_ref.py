"""Wide PyJHora reference for tools/audit/jhora_wide_compare.cjs: 200 random charts (1900-2099, 60°S to 60°N) and 40 charts
picked at boundaries (the Moon just inside or just past a nakshatra edge, the lagna just inside or past a sign edge).
For each: positions, all fifteen divisional charts D2-D60, Vimshottari antardashas, Yogini, Ashtottari, Shodashottari,
Dwadashottari, Chara dasha (P.V.R. Narasimha Rao and K.N. Rao), panchang, sunrise and sunset, Ashtakavarga, chara karakas
and arudha padas. Same settings as tools/reference/make_jhora_reference.py (PyJHora git 6fca1477, pyswisseph 2.10.04,
Lahiri, PyJHora's default node, 365.25-day dasha year). Needs PyJHora and pyswisseph on PYTHONPATH; random, made-up births only.
Run:  python tools/audit/jhora_wide_ref.py   (writes tools/audit/logs/jhora_wide.json)
"""
import json, os, random, datetime
import swisseph as swe
from jhora.panchanga import drik
from jhora import utils, const
from jhora.horoscope.chart import charts, house, ashtakavarga, arudhas
from jhora.horoscope.dhasa.graha import vimsottari, yogini, ashtottari, shodasottari, dwadasottari
from jhora.horoscope.dhasa.raasi import chara

drik.set_ayanamsa_mode('LAHIRI')
const.set_node_mode(False)
GY = const.DHASA_YEAR_DURATION.MEAN_TROPICAL_YEAR
const.dhasa_year_duration_default = GY
const.tropical_year = 365.25

def plain(x):
    return json.loads(json.dumps(x, default=lambda o: list(o) if isinstance(o, tuple) else str(o)))

def local_from_jd(jd_ut, tz):
    y, m, d, h = swe.revjul(jd_ut + tz / 24)
    hh = int(h); mi = int(round((h - hh) * 60))
    if mi == 60: hh, mi = hh + 1, 0
    if hh == 24:  # roll over to the next day
        y, m, d, _ = swe.revjul(swe.julday(y, m, d, 0) + 1); hh = 0
    return (y, m, d), (hh, mi, 0)

rnd = random.Random(20261211)
CHARTS = []
for i in range(200):
    y = rnd.randint(1900, 2099); m = rnd.randint(1, 12); d = rnd.randint(1, 28); hh = rnd.randint(0, 23); mi = rnd.randint(0, 59)
    lat = round(rnd.uniform(-60, 60), 2); lon = round(rnd.uniform(-179, 179), 2); tz = round(lon / 15 * 2) / 2
    CHARTS.append((f'r{i:03d}', (y, m, d), (hh, mi, 0), lat, lon, tz, 'random'))
# boundary charts: the time is chosen so that the Moon (or the lagna) stands 0.01°-0.05° inside or past an edge
swe.set_sid_mode(swe.SIDM_LAHIRI)
def moon(jd): return swe.calc_ut(jd, swe.MOON, swe.FLG_SIDEREAL)[0][0]
def asc(jd, lat, lon): return swe.houses_ex(jd, lat, lon, b'P', swe.FLG_SIDEREAL)[1][0]
for i in range(40):
    lat = round(rnd.uniform(-55, 55), 2); lon = round(rnd.uniform(-179, 179), 2); tz = round(lon / 15 * 2) / 2
    jd = swe.julday(rnd.randint(1900, 2099), rnd.randint(1, 12), rnd.randint(1, 28), 12.0)
    off = rnd.choice([-1, 1]) * rnd.uniform(0.01, 0.05)
    if i < 20:   # Moon at a nakshatra edge (13°20')
        edge = (int(moon(jd) / (40 / 3)) + 1) * 40 / 3 + off
        for _ in range(8): jd += (((edge - moon(jd) + 180) % 360) - 180) / 13.2
        kind = 'moon-edge'
    else:        # lagna at a sign edge
        edge = (int(asc(jd, lat, lon) / 30) + 1) * 30 + off
        for _ in range(12): jd += (((edge - asc(jd, lat, lon) + 180) % 360) - 180) / 361
        kind = 'lagna-edge'
    jd = round(jd * 1440) / 1440      # whole minutes, as a birth time is written
    dob, tob = local_from_jd(jd, tz)
    CHARTS.append((f'b{i:02d}', dob, tob, lat, lon, tz, kind))

out = {'meta': {'source': 'PyJHora 5.0.8.2 (git 6fca147) on pyswisseph 2.10.04', 'generated': str(datetime.date.today()),
                'settings': 'Lahiri ayanamsa, PyJHora default node, 365.25-day dasha year, PyJHora default (geometric) planet positions'},
       'charts': {}}
for name, dob, tob, lat, lon, tz, kind in CHARTS:
    place = drik.Place(name, lat, lon, tz)
    jd = utils.julian_day_number(dob, tob)
    r = {'in': [*dob, tob[0], tob[1], lat, lon, tz], 'kind': kind}
    try:
        pp = charts.rasi_chart(jd, place)
        r['pos'] = [[str(p), h, l] for p, (h, l) in pp]
        r['varga'] = {f: [[str(p), h] for p, (h, l) in charts.divisional_chart(jd, place, divisional_chart_factor=f, chart_method=(2 if f == 2 else 1))]
                      for f in [2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60]}
        r['vim'] = plain(vimsottari.get_dhasa_antardhasa(dob, tob, place, dhasa_duration_type=GY)[:40])
        r['yog'] = plain(yogini.get_dhasa_antardhasa(dob, tob, place, dhasa_duration_type=GY)[:40])
        r['ao'] = plain(ashtottari.get_dhasa_antardhasa(dob, tob, place, dhasa_duration_type=GY)[:40])
        r['sho'] = plain(shodasottari.get_dhasa_antardhasa(dob, tob, place, dhasa_duration_type=GY)[:40])
        r['dwa'] = plain(dwadasottari.get_dhasa_antardhasa(dob, tob, place, dhasa_duration_type=GY)[:40])
        r['chara'] = plain(chara.get_dhasa_antardhasa(dob, tob, place, chara_method=const.CHARA_TYPE.PVN_RAO, dhasa_duration_type=GY, dhasa_level_index=1)[:30])
        r['charaKn'] = plain(chara.get_dhasa_antardhasa(dob, tob, place, chara_method=const.CHARA_TYPE.KN_RAO, dhasa_duration_type=GY, dhasa_level_index=1)[:30])
        for key, fn in [('tithi', drik.tithi), ('nak', drik.nakshatra), ('yoga', drik.yogam), ('karana', drik.karana), ('vaara', drik.vaara), ('sunrise', drik.sunrise), ('sunset', drik.sunset)]:
            r[key] = plain(fn(jd, place))
        bav, sav, _ = ashtakavarga.get_ashtaka_varga(utils.get_house_planet_list_from_planet_positions(pp))
        r['bav'], r['sav'] = plain(bav), plain(sav)
        r['karakas'] = plain(house.chara_karakas(pp))
        r['arudha'] = plain(arudhas.bhava_arudhas_from_planet_positions(pp))
    except Exception as e:
        r['error'] = repr(e)
    out['charts'][name] = r
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logs'); os.makedirs(d, exist_ok=True)
json.dump(out, open(os.path.join(d, 'jhora_wide.json'), 'w'), separators=(',', ':'))
print('charts', len(out['charts']), 'errors', sum(1 for r in out['charts'].values() if 'error' in r))
