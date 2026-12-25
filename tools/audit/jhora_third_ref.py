"""A third look with PyJHora (the open port of Jagannatha Hora) on random births, for tests/jhora_third_browser_test.py: which lords of angles and
trines are tied (Raja yoga), the lords of the 9th and 10th (Dharma-Karmadhipati), the five-fold friendship of the planets, whom each planet looks at,
the sign drishti of Jaimini, the yearly Mudda dasha, all planets on one side of the nodes, Gand Mool, argala on the lagna, and which planets of a chart
close in on each other by the Tajik rule. Needs PyJHora 5.0.8 and pyswisseph; made-up births only.
  python tools/audit/jhora_third_ref.py SEED HOW_MANY OUT.json

Places of that program that are read by the rule its own text gives, or left out, because its code does something else there:
 * graha_drishti_of_the_planet() adds the sign drishti of Jaimini to the drishti of the planet, so mutual drishti for the Raja yoga is taken from its
   table of graha drishti;
 * the lord of Vrishchika and Kumbha is one planet here (Mars, Saturn: BPHS 4); its own choice there is the stronger of two;
 * the first lord of the Mudda dasha of a year is worked out there with the number of a planet where the place of its dasha in the list is meant;
 * that dasha runs on a sidereal year of 365.2564 days;
 * its Tajik pairs take in planets in neighbouring signs, which the Tajika Neelakanthi leaves without drishti: the test passes over those.
"""
import json, random, sys
import swisseph as swe
from jhora import const, utils
from jhora.panchanga import drik
from jhora.horoscope.chart import charts, dosha, house
from jhora.horoscope.dhasa.graha import vimsottari
from jhora.horoscope.transit import tajaka, tajaka_yoga
drik.set_ayanamsa_mode('LAHIRI'); const.dhasa_year_duration_default = const.DHASA_YEAR_DURATION.MEAN_SIDEREAL_YEAR   # Rahu and Ketu: the true node, its default
SEED, N, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; rnd = random.Random(SEED); r5 = lambda x: round(float(x), 5); out = []; Y = 365.2564
OWN = [2, 5, 3, 1, 0, 3, 5, 2, 4, 6, 6, 4]; nums = lambda s: sorted(int(x) for x in str(s).replace('\n', '/').split('/') if x.strip().isdigit() and int(x) < 9)
for _ in range(N):
    y, m, d, hh, mi = rnd.randint(1900, 2070), rnd.randint(1, 12), rnd.randint(1, 28), rnd.randint(0, 23), rnd.randint(0, 59); lat, lon = round(rnd.uniform(-55, 57), 2), round(rnd.uniform(-179, 179), 2); tz = round(lon / 15 * 2) / 2
    dob, tob, place = drik.Date(y, m, d), (hh, mi, 0), drik.Place('x', lat, lon, tz); jd = utils.julian_day_number(dob, tob); pp = charts.rasi_chart(jd, place); r = {'in': [y, m, d, hh, mi, lat, lon, tz], 'pos': [r5(h * 30 + l) for _p, (h, l) in pp[:10]]}
    h2p = utils.get_house_planet_list_from_planet_positions(pp); nine = ['/'.join(x for x in z.split('/') if x in ('L', '0', '1', '2', '3', '4', '5', '6', '7', '8')) for z in h2p]; p2h = utils.get_planet_to_house_dict_from_chart(nine)
    look = house.graha_drishti_from_chart(nine)[2]; r['gd'] = [sorted(set(look[p]) - {p}) for p in range(7)]
    own = lambda s: OWN[s % 12]; L0 = p2h['L']; tied = lambda a, b: a != b and (p2h[a] == p2h[b] or (b in look[a] and a in look[b]) or (own(p2h[b]) == a and own(p2h[a]) == b))   # together, looking at each other, in each other's signs
    r['rj'] = [list(p) for p in sorted({tuple(sorted((own(L0 + k), own(L0 + t)))) for k in (0, 3, 6, 9) for t in (0, 4, 8) if tied(own(L0 + k), own(L0 + t))})]; r['dk'] = tied(own(L0 + 8), own(L0 + 9))
    cr = house._get_compound_relationships_of_planets(nine); r['cr'] = [''.join(str(cr[a][b]) for b in range(7)) for a in range(7)]
    r['rd'] = [sorted(int(x) for x in house.raasi_drishti_from_chart(nine)[0][p]) for p in range(9)]
    r['age'] = age = rnd.randint(1, 70); star = drik.nakshatra(jd, place)[0]; V = const.varsha_vimsottari_adhipati_list; first = V[(V.index(const.vimsottari_adhipati_list[(star - 1) % 9]) + age - 1) % 9]; ml = r['pos'][2]
    start = jd + (age - 1) * Y - (ml % (40 / 3)) / (40 / 3) * vimsottari.vimsottari_dict[first] / 120 * Y
    md = vimsottari.get_dhasa_antardhasa(dob, tob, place, dhasa_level_index=1, varsha_vimsottari=True, seed_lord_and_start=(first, start), return_exact_bounds=False)[1]; r['mu'] = [[int(a[0][0]), r5(swe.julday(a[1][0], a[1][1], a[1][2], a[1][3]) - tz / 24)] for a in md]
    r['ks'] = bool(dosha.kala_sarpa(nine)); g = dosha.ganda_moola(star); r['gm'] = bool(g[0] if isinstance(g, (list, tuple)) else g)
    ar, vi = house.get_argala(nine, separator='/'); r['ar'] = [[nums(x) for x in ar[0]], [nums(x) for x in vi[0]]]
    r['tj'] = [[a, b, 1 if tajaka.both_planets_approaching(pp, a, b) else 0] for a in range(7) for b in range(a + 1, 7) if tajaka.planets_have_aspects(nine, a, b) and tajaka.both_planets_within_their_deeptamsa(pp, a, b)[0]]
    out.append(r)
json.dump({'meta': {'source': 'PyJHora 5.0.8.5 on pyswisseph ' + swe.version, 'argala': [const.argala_houses, const.virodhargala_houses]}, 'charts': out}, open(OUT, 'w'), separators=(',', ':')); print(len(out), 'births')
