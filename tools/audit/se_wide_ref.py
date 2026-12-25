"""Swiss Ephemeris on random births, days and places, for tools/audit/se_wide_compare.cjs (and, with small numbers, tests/se-wide-reference.json):
the other ayanamsas, Placidus and KP cusps, KP lords, tropical places, solar returns, rising, setting and transit, altitude, azimuth and
brightness, the limbs of a day, eclipses as seen from a place, lunar eclipses, every sign change of the slow planets and both nodes 1850-2150,
and their passing over a point (Bhrigu Bindu). Needs pyswisseph and the ephemeris files sepl_18.se1 and semo_18.se1; made-up births only.
  python tools/audit/se_wide_ref.py EPHE_DIR SEED OUT.json births days places points
"""
import bisect, json, random, sys
from fractions import Fraction as Fr
import swisseph as swe
EPHE, SEED, OUT, NB, ND, NP, NQ = sys.argv[1], int(sys.argv[2]), sys.argv[3], *map(int, sys.argv[4:8])
swe.set_ephe_path(EPHE); rnd = random.Random(SEED); SW = swe.FLG_SWIEPH; SI = SW | swe.FLG_SIDEREAL
MODE = {'lahiri': swe.SIDM_LAHIRI, 'raman': swe.SIDM_RAMAN, 'kp': swe.SIDM_KRISHNAMURTI, 'yukteshwar': swe.SIDM_YUKTESHWAR, 'fagan': swe.SIDM_FAGAN_BRADLEY}
P = dict(Sun=0, Moon=1, Mercury=2, Venus=3, Mars=4, Jupiter=5, Saturn=6); r7 = lambda x: round(x, 6)
sid = lambda t, i: swe.calc_ut(t, i, SI)[0][0]
def rt(jd, body, geo, flag):   # the next one after jd: upper edge, refraction at 1013.25 hPa and 10 degrees
    r, t = swe.rise_trans(jd, body, flag, geo, 1013.25, 10, SW); return round(t[0], 6) if r == 0 else None
def birth():
    y, m, d, hh, mm = rnd.randint(1900, 2099), rnd.randint(1, 12), rnd.randint(1, 28), rnd.randint(0, 23), rnd.randint(0, 59)
    return [y, m, d, hh, mm, round(rnd.uniform(-58, 64), 4), round(rnd.uniform(-180, 180), 4)]
# star, sub and sub-sub: every edge of the circle as an exact fraction of a degree
ORDER = ['Ketu', 'Venus', 'Sun', 'Moon', 'Mars', 'Rahu', 'Jupiter', 'Saturn', 'Mercury']; YRS = [7, 20, 6, 10, 7, 18, 16, 19, 17]; EDGE = []
for n in range(27):
    a = n * Fr(40, 3)
    for j in range(9):
        k = (n + j) % 9; w = Fr(40, 3) * YRS[k] / 120; b = a
        for q in range(9): z = (k + q) % 9; EDGE.append((b, n % 9, k, z)); b += w * YRS[z] / 120
        a += w
AT = [float(e[0]) for e in EDGE]
def lords(L):   # three lords and the distance to the nearest edge in seconds of arc
    i = bisect.bisect_right(AT, L) - 1; return ''.join(str(x) for x in EDGE[i][1:]) + ' ' + str(round(min(L - AT[i], (AT[i + 1] if i + 1 < len(AT) else 360) - L) * 3600, 1))
out = {'meta': {'source': 'pyswisseph ' + swe.version + ', sepl_18 and semo_18', 'order': ORDER}, 'births': [], 'days': [], 'solar': [], 'lunar': [], 'signs': {}, 'points': []}
for _ in range(NB):
    b = birth(); y, m, d, hh, mm, lat, lon = b; jd = swe.julday(y, m, d, hh + mm / 60); geo = (lon, lat, 0); r = {'in': b, 'ay': {}}
    for k, mode in MODE.items(): swe.set_sid_mode(mode); r['ay'][k] = r7(sid(jd, 1))
    swe.set_sid_mode(swe.SIDM_KRISHNAMURTI); cu = swe.houses_ex(jd, lat, lon, b'P', swe.FLG_SIDEREAL)[0]; r['cusp'] = [r7(x) for x in cu]; r['cl'] = [lords(x) for x in cu]
    pk = {k: sid(jd, i) for k, i in {**P, 'Rahu': swe.MEAN_NODE}.items()}; r['pl'] = {k: lords(L) for k, L in pk.items()}
    r['ho'] = {k: next(h + 1 for h in range(12) if (L - cu[h]) % 360 < (cu[(h + 1) % 12] - cu[h]) % 360) for k, L in pk.items()}
    r['trop'] = {k: r7(swe.calc_ut(jd, i, SW)[0][0]) for k, i in P.items()}
    swe.set_sid_mode(swe.SIDM_LAHIRI); r['bh'] = [[r7(x) for x in swe.houses_ex(jd, lat, lon, q, swe.FLG_SIDEREAL)[0]] for q in (b'O', b'S')]   # middles and beginnings of the houses after Sripati
    age = rnd.randint(1, 90); s0 = sid(jd, 0); t = jd + age * 365.256363
    for _k in range(8): v = swe.calc_ut(t, 0, SI | swe.FLG_SPEED)[0]; t += (((s0 - v[0] + 540) % 360) - 180) / v[3]
    r['ret'] = [age, round(t, 6), r7(swe.houses_ex(t, lat, lon, b'P', swe.FLG_SIDEREAL)[1][0]), [r7(sid(t, i)) for i in P.values()]]
    r['rt'] = {k: [rt(jd, i, geo, f) for f in (swe.CALC_RISE, swe.CALC_SET, swe.CALC_MTRANSIT)] for k, i in P.items()}; swe.set_topo(lon, lat, 0); r['sky'] = {}
    for k, i in P.items():
        x = swe.calc_ut(jd, i, SW | swe.FLG_TOPOCTR | swe.FLG_EQUATORIAL)[0]; a = swe.azalt(jd, swe.EQU2HOR, geo, 1013.25, 10, x[:3]); q = swe.pheno_ut(jd, i, SW)
        r['sky'][k] = [round((a[0] + 180) % 360, 5), round(a[1], 5), round(q[0], 4), round(q[2], 4), round(q[4], 3)]
    out['births'].append(r)
swe.set_sid_mode(swe.SIDM_LAHIRI)
LIMB = {'tithis': (lambda t: (sid(t, 1) - sid(t, 0)) % 360, 12), 'karanas': (lambda t: (sid(t, 1) - sid(t, 0)) % 360, 6), 'naks': (lambda t: sid(t, 1), 360 / 27), 'yogas': (lambda t: (sid(t, 1) + sid(t, 0)) % 360, 360 / 27), 'moonSigns': (lambda t: sid(t, 1), 30)}
for _ in range(ND):
    y, m, d, _h, _m, lat, lon = birth(); lat = max(-55, min(58, lat)); tz = round(lon / 15 * 2) / 2; geo = (lon, lat, 0); rise = rt(swe.julday(y, m, d, 0) - tz / 24, 0, geo, swe.CALC_RISE); r = {'in': [y, m, d, lat, lon, tz], 'rise': rise, 'set': rt(rise, 0, geo, swe.CALC_SET), 'next': rt(rise + .5, 0, geo, swe.CALC_RISE)}
    for n, (f, size) in LIMB.items():
        L, t = [], rise
        while t < r['next']:
            i = int(f(t) // size); lo, hi = t, t + 0.05
            while int(f(hi) // size) == i: lo = hi; hi += 0.05
            for _k in range(34):
                q = (lo + hi) / 2
                if int(f(q) // size) == i: lo = q
                else: hi = q
            L.append([i, round(hi, 6)]); t = hi + 1e-6
        r[n] = L
    out['days'].append(r)
for _ in range(NP):
    lat, lon = round(rnd.uniform(-58, 62), 4), round(rnd.uniform(-180, 180), 4); jd = swe.julday(rnd.randint(1950, 2060), rnd.randint(1, 12), 1, 0); r, t, a = swe.sol_eclipse_when_loc(jd, (lon, lat, 0), SW)
    out['solar'].append([lat, lon, jd, r & 28, [round(x, 6) for x in t[:5]], [round(a[8], 5), round(a[2], 5)]])
jd = swe.julday(1900, 1, 1, 0)
while NP and jd < swe.julday(2099, 12, 1, 0):
    r, t = swe.lun_eclipse_when(jd, SW, 0); a = swe.lun_eclipse_how(t[0], (0, 0, 0), SW)[1]; out['lunar'].append([r & 84, [round(x, 6) for x in t[:6]], [round(a[0], 5), round(a[1], 5)]]); jd = t[0] + 20
def cross(g, a, b, step):   # moments at which g changes its sign, without the jump on the other side of the circle
    L, t, ga = [], a, g(a)
    while t < b:
        u = min(t + step, b); gb = g(u)
        if ga * gb <= 0 and abs(ga - gb) < 30:
            lo, hi, gl = t, u, ga
            for _k in range(40):
                q = (lo + hi) / 2; gq = g(q)
                if gl * gq <= 0: hi = q
                else: lo, gl = q, gq
            L.append(round(hi, 5))
        t, ga = u, gb
    return L
SLOW = {'Saturn': (6, .25), 'Jupiter': (5, .25), 'Rahu': (10, 1), 'RahuTrue': (11, .05)}
for n, (i, st) in SLOW.items() if NQ else []:
    a, b = swe.julday(1850, 1, 1, 0), swe.julday(2150, 1, 1, 0); L, t, s = [], a, int(sid(a, i) // 30)
    while t < b:
        u = t + st; q = int(sid(u, i) // 30)
        if q != s:
            lo, hi = t, u
            for _k in range(40):
                z = (lo + hi) / 2
                if int(sid(z, i) // 30) == s: lo = z
                else: hi = z
            L.append([round(hi, 5), s, q]); s = q
        t = u
    out['signs'][n] = L
for _ in range(NQ):
    bb = round(rnd.uniform(0, 360), 6); a = swe.julday(rnd.randint(1920, 2040), 1, 1, 0); b = a + 20 * 365.25
    out['points'].append([bb, a, b, {n + s: cross(lambda t: ((sid(t, i) + o - bb + 540) % 360) - 180, a, b, st) for n, (i, st) in SLOW.items() for s, o in ((('', 0), ('/Ketu', 180)) if 'Rahu' in n else (('', 0),))}])
json.dump(out, open(OUT, 'w'), separators=(',', ':')); print({k: len(v) for k, v in out.items()})
