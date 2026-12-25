"""A second look with PyJHora (the open port of Jagannatha Hora) on random births, for tests/jhora_second_browser_test.py: the five dashas that
BPHS gives for some kundlis only and their conditions, the reductions of the Ashtakavarga (Shodhya Pinda), Vimshopaka strength in four sets of
charts, Bhava, Hora, Ghati, Sree and Indu lagna, Bhrigu Bindu, upagrahas, Rahu kaal, Yamaganda, Gulika, Abhijit, choghadiya, horas, yogas whose rule
is the same in both programs, Manglik from three places, Guru Chandal, Shrapit. Needs PyJHora 5.0.8 and pyswisseph; made-up births only.
  python tools/audit/jhora_second_ref.py SEED HOW_MANY OUT.json
"""
import inspect, json, random, sys
import swisseph as swe
from jhora import const, utils
from jhora.panchanga import drik
from jhora.horoscope.chart import ashtakavarga, charts, dosha, house, yoga
from jhora.horoscope.dhasa.graha import chathuraaseethi_sama, dwisatpathi, panchottari, sataatbika, shastihayani, shattrimsa_sama
drik.set_ayanamsa_mode('LAHIRI'); const.set_node_mode(False); YR = const.DHASA_YEAR_DURATION.MEAN_TROPICAL_YEAR; const.dhasa_year_duration_default = YR; const.tropical_year = 365.25
SEED, N, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; rnd = random.Random(SEED); r4 = lambda x: round(float(x), 5)
CD = {'pan': panchottari, 'sha': sataatbika, 'cha': chathuraaseethi_sama, 'dwi': dwisatpathi, 'shd': shattrimsa_sama}
LORD = [2, 5, 3, 1, 0, 3, 5, 2, 4, 6, 6, 4]; EX = [0, 1, 9, 5, 3, 11, 6]   # lords of the signs and signs of exaltation, Sun 0 to Saturn 6
W = {'shad': {1: 6, 2: 2, 3: 4, 9: 5, 12: 2, 30: 1}, 'sapta': {1: 5, 2: 2, 3: 3, 7: 2.5, 9: 4.5, 12: 2, 30: 1}, 'dasha': {1: 3, 2: 1.5, 3: 1.5, 7: 1.5, 9: 1.5, 10: 1.5, 12: 1.5, 16: 1.5, 30: 1.5, 60: 5},
     'shodasha': {1: 3.5, 2: 1, 3: 1, 4: 0.5, 7: 0.5, 9: 3, 10: 0.5, 12: 0.5, 16: 2, 20: 0.5, 24: 0.5, 27: 0.5, 30: 1, 40: 0.5, 45: 0.5, 60: 4}}
# the count of signs (Dama, Yuga, Gola and so on) stands beside a figure there, only without one here; Kamala and Vapi there are met by some of their houses
SAME = ['chandra_mangala', 'ruchaka', 'bhadra', 'hamsa', 'maalavya', 'sasa', 'nipuna', 'guru_mangala', 'saraswathi', 'nala', 'gadaa', 'sakata', 'vihaga', 'sringaataka', 'hala', 'naukaa', 'koota', 'chatra', 'chaapa', 'ardha_chandra', 'chakra', 'samudra']
hrs = lambda s: r4(sum(int(x) / 60 ** i for i, x in enumerate(str(s).split(':'))))
out = []
for _ in range(N):
    y, m, d, hh, mi = rnd.randint(1900, 2099), rnd.randint(1, 12), rnd.randint(1, 28), rnd.randint(0, 23), rnd.randint(0, 59); lat, lon = round(rnd.uniform(-55, 57), 2), round(rnd.uniform(-179, 179), 2); tz = round(lon / 15 * 2) / 2
    dob, tob, place = drik.Date(y, m, d), (hh, mi, 0), drik.Place('x', lat, lon, tz); jd = utils.julian_day_number(dob, tob); pp = charts.rasi_chart(jd, place); r = {'in': [y, m, d, hh, mi, lat, lon, tz]}
    r['pos'] = [r4(h * 30 + l) for _p, (h, l) in pp[:10]]   # lagna, Sun to Saturn, Rahu, Ketu
    r['cd'] = {k: [[a[0][0], r4(swe.julday(a[1][0], a[1][1], a[1][2], a[1][3]) - tz / 24)] for a in f.get_dhasa_antardhasa(dob, tob, place, dhasa_level_index=1)] for k, f in CD.items()}
    r['ap'] = {'pan': bool(panchottari.applicability_check(charts.divisional_chart(jd, place, divisional_chart_factor=12))), 'sha': bool(sataatbika.applicability_check(dob, tob, place)), 'cha': bool(chathuraaseethi_sama.applicability_check(pp)), 'dwi': bool(dwisatpathi.applicability_check(pp)), 'shs': bool(shastihayani.applicability_check(pp))}
    h2p = utils.get_house_planet_list_from_planet_positions(pp); bav = ashtakavarga.get_ashtaka_varga(h2p)[0]; cr = house._get_compound_relationships_of_planets(h2p)
    seven = ['/'.join(x for x in z.split('/') if x in '0123456' and x) for z in h2p]; r['sod'] = [[int(x) for x in z[:7]] for z in ashtakavarga.sodhaya_pindas([q[:] for q in bav], seven, rasimana_option=const.RASIMANA_MULTIPLIER_OPTION.RASIMANA_ALTERNATE)]
    dv = {f: {p: h for p, (h, _l) in charts.divisional_chart(jd, place, divisional_chart_factor=f, chart_method=(2 if f == 2 else 1))[1:8]} for f in W['shodasha']}
    r['vim'] = {k: [r4(sum(w * (20 if LORD[dv[f][p]] == p or EX[p] == dv[f][p] else [5, 7, 10, 15, 18][cr[p][LORD[dv[f][p]]]]) for f, w in ww.items()) / 20) for p in range(7)] for k, ww in W.items()}
    lg = lambda f, **k: r4(f(jd, place, **k)[0] * 30 + f(jd, place, **k)[1]); r['lag'] = [lg(f, special_lagna_continuity=True) for f in (drik.bhava_lagna, drik.hora_lagna, drik.ghati_lagna)] + [lg(drik.sree_lagna), lg(drik.indu_lagna), lg(drik.bhrigu_bindhu_lagna)]
    r['sup'] = [r4(z[0] * 30 + z[1]) for z in (drik.solar_upagraha_longitudes(r['pos'][1], k) for k in ('dhuma', 'vyatipaata', 'parivesha', 'indrachaapa', 'upaketu'))]; r['gul'] = r4(drik._upagraha_longitude_full(dob, tob, place, 6, 'begin'))
    jn = utils.julian_day_number(dob, (12, 0, 0)); r['tm'] = [[hrs(x) for x in drik.trikalam(jn, place, k)] for k in ('raahu kaalam', 'yamagandam', 'gulikai')] + [[hrs(x) for x in drik.abhijit_muhurta(jn, place)]]; r['wd'] = int(drik.vaara(jn, place))
    r['ch'] = [[int(k), hrs(a)] for k, a, _b in drik.gauri_choghadiya(jn, place)]; r['ho'] = [[int(k), hrs(a)] for k, a, _b in drik.shubha_hora(jn, place)]
    r['yg'] = ''.join('1' if getattr(yoga, n + '_yoga_from_planet_positions')(pp) else '0' for n in SAME)
    first = lambda x: bool(x[0] if isinstance(x, (list, tuple)) else x); r['ds'] = [first(dosha.manglik(pp, q, include_lagna_house=True)) for q in ('L', 1, 5)] + [first(dosha.guru_chandala_dosha(pp)), first(dosha.shrapit(pp))]
    out.append(r)
json.dump({'meta': {'source': 'PyJHora 5.0.8.5 on pyswisseph ' + swe.version, 'yogas': SAME}, 'charts': out}, open(OUT, 'w'), separators=(',', ':')); print(len(out))
