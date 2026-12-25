"""A second program, written apart from the app, that works out thousands of random kundlis again and compares every number.

It reads the lines written by dump.js (birth details and the app's own numbers) and shares no code with the app:
  - Sun, Moon, planets, Rahu, ascendant, midheaven, Lahiri ayanamsa and sunrise from short published formulas (Meeus; the JPL table of
    mean elements). These are less exact than the app, so they are compared within the known error of the short formulas;
    the exact positions are compared with saved Swiss Ephemeris values in the other tests.
  - everything that follows from the positions is worked out again exactly: sign, degree, house, star, quarter, star lord, retrograde,
    combustion, dignity, the 16 divisional charts, Ashtakavarga and its two reductions with the Shodhya Pinda, Vimshottari (81 parts and
    a third level), Yogini, eight conditional dashas with their conditions, tithi, yoga, karana, weekday, the avakahada table, KP cusp and
    planet lords, Jaimini karakas, the year chart, drishti, Manglik and nine other doshas, 42 yogas and the 32 Nabhasa yogas, all parts
    of Shadbala with Ishta and Kashta phala, the time of every Sade Sati and Dhaiya.
Run: python3 check.py dump1.txt [dump2.txt ...]   (or many.py numbers, which does both)"""
import json, math, sys, collections

D = math.pi / 180
NAMES = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']
SU, MO, MA, ME, JU, VE, SA, RA, KE = range(9)
LORD = [MA, VE, ME, MO, SU, ME, VE, MA, JU, SA, SA, JU]            # lord of each sign, Aries first
VIM = [KE, VE, SU, MO, MA, RA, JU, SA, ME]; YRS = {KE: 7, VE: 20, SU: 6, MO: 10, MA: 7, RA: 18, JU: 16, SA: 19, ME: 17}
EXALT = {SU: 0, MO: 1, MA: 9, ME: 5, JU: 3, VE: 11, SA: 6}
FRIEND = {SU: ({MO, MA, JU}, {ME}), MO: ({SU, ME}, {MA, JU, VE, SA}), MA: ({SU, MO, JU}, {VE, SA}), ME: ({SU, VE}, {MA, JU, SA}),
          JU: ({SU, MO, MA}, {SA}), VE: ({ME, SA}, {MA, JU}), SA: ({ME, VE}, {JU})}          # natural friends, neutrals
n360 = lambda x: x % 360.0; KP_LESS = -(5 + 48.67 / 60) / 60      # the KP ayanamsa is 5'48.67" less than Lahiri
diff = lambda a, b: (a - b + 180) % 360 - 180

# ---------------------------------------------------------------- positions from short formulas
EL = {  # a, e, I, L, long. of perihelion, node, each with its change per century (J2000 ecliptic)
    ME: ((0.38709927, 0.00000037), (0.20563593, 0.00001906), (7.00497902, -0.00594749), (252.25032350, 149472.67411175), (77.45779628, 0.16047689), (48.33076593, -0.12534081)),
    VE: ((0.72333566, 0.00000390), (0.00677672, -0.00004107), (3.39467605, -0.00078890), (181.97909950, 58517.81538729), (131.60246718, 0.00268329), (76.67984255, -0.27769418)),
    'E': ((1.00000261, 0.00000562), (0.01671123, -0.00004392), (-0.00001531, -0.01294668), (100.46457166, 35999.37244981), (102.93768193, 0.32327364), (0.0, 0.0)),
    MA: ((1.52371034, 0.00001847), (0.09339410, 0.00007882), (1.84969142, -0.00813131), (-4.55343205, 19140.30268499), (-23.94362959, 0.44441088), (49.55953891, -0.29257343)),
    JU: ((5.20288700, -0.00011607), (0.04838624, -0.00013253), (1.30439695, -0.00183714), (34.39644051, 3034.74612775), (14.72847983, 0.21252668), (100.47390909, 0.20469106)),
    SA: ((9.53667594, -0.00125060), (0.05386179, -0.00050991), (2.48599187, 0.00193609), (49.95424423, 1222.49362201), (92.59887831, -0.41897216), (113.66242448, -0.28867794))}

def helio(k, T):
    a, e, I, L, w, O = [x + y * T for x, y in EL[k]]
    M = ((L - w + 180) % 360 - 180) * D; E = M + e * math.sin(M)
    for _ in range(12): E -= (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
    x, y = a * (math.cos(E) - e), a * math.sqrt(1 - e * e) * math.sin(E); W, O, I = (w - O) * D, O * D, I * D
    cw, sw, co, so, ci, si = math.cos(W), math.sin(W), math.cos(O), math.sin(O), math.cos(I), math.sin(I)
    return ((cw * co - sw * so * ci) * x + (-sw * co - cw * so * ci) * y, (cw * so + sw * co * ci) * x + (-sw * so + cw * co * ci) * y, sw * si * x + cw * si * y)

def delta_t(y):   # seconds, Espenak and Meeus
    t = y - 1900
    if y < 1920: return -2.79 + 1.494119 * t - 0.0598939 * t ** 2 + 0.0061966 * t ** 3 - 0.000197 * t ** 4
    if y < 1941: t = y - 1920; return 21.20 + 0.84493 * t - 0.076100 * t ** 2 + 0.0020936 * t ** 3
    if y < 1961: t = y - 1950; return 29.07 + 0.407 * t - t ** 2 / 233 + t ** 3 / 2547
    if y < 1986: t = y - 1975; return 45.45 + 1.067 * t - t ** 2 / 260 - t ** 3 / 718
    if y < 2005: t = y - 2000; return 63.86 + 0.3345 * t - 0.060374 * t ** 2 + 0.0017275 * t ** 3 + 0.000651814 * t ** 4 + 0.00002373599 * t ** 5
    t = y - 2000; return 62.92 + 0.32217 * t + 0.005589 * t ** 2

def nutation(T):
    om = (125.04452 - 1934.136261 * T) * D; L = (280.4665 + 36000.7698 * T) * D; l = (218.3165 + 481267.8813 * T) * D
    dpsi = -17.20 * math.sin(om) - 1.32 * math.sin(2 * L) - 0.23 * math.sin(2 * l) + 0.21 * math.sin(2 * om)
    deps = 9.20 * math.cos(om) + 0.57 * math.cos(2 * L) + 0.10 * math.cos(2 * l) - 0.09 * math.cos(2 * om)
    return dpsi / 3600, deps / 3600

def sun_moon(T):
    L0 = 280.46646 + 36000.76983 * T + 0.0003032 * T * T; M = (357.52911 + 35999.05029 * T - 0.0001537 * T * T) * D
    C = (1.914602 - 0.004817 * T) * math.sin(M) + (0.019993 - 0.000101 * T) * math.sin(2 * M) + 0.000289 * math.sin(3 * M)
    sun = L0 + C - 0.00569
    Lm = 218.3164477 + 481267.88123421 * T - 0.0015786 * T * T; Dm = (297.8501921 + 445267.1114034 * T - 0.0018819 * T * T) * D
    Mm = (134.9633964 + 477198.8675055 * T + 0.0087414 * T * T) * D; F = (93.2720950 + 483202.0175233 * T - 0.0036539 * T * T) * D; E = 1 - 0.002516 * T
    s = math.sin
    dl = (6.288774 * s(Mm) + 1.274027 * s(2 * Dm - Mm) + 0.658314 * s(2 * Dm) + 0.213618 * s(2 * Mm) - 0.185116 * E * s(M) - 0.114332 * s(2 * F) + 0.058793 * s(2 * Dm - 2 * Mm) + 0.057066 * E * s(2 * Dm - M - Mm)
          + 0.053322 * s(2 * Dm + Mm) + 0.045758 * E * s(2 * Dm - M) - 0.040923 * E * s(M - Mm) - 0.034720 * s(Dm) - 0.030383 * E * s(M + Mm) + 0.015327 * s(2 * Dm - 2 * F) - 0.012528 * s(Mm + 2 * F) + 0.010980 * s(Mm - 2 * F)
          + 0.010675 * s(4 * Dm - Mm) + 0.010034 * s(3 * Mm) + 0.008548 * s(4 * Dm - 2 * Mm) - 0.007888 * E * s(2 * Dm + M - Mm) - 0.006766 * E * s(2 * Dm + M) - 0.005163 * s(Dm - Mm) + 0.004987 * E * s(Dm + M)
          + 0.004036 * E * s(2 * Dm - M + Mm) + 0.003994 * s(2 * Dm + 2 * Mm) + 0.003861 * s(4 * Dm) + 0.003665 * s(2 * Dm - 3 * Mm) - 0.002689 * E * s(M - 2 * Mm) + 0.002390 * E * s(2 * Dm - M - 2 * Mm) - 0.002348 * s(Dm + Mm))
    return n360(sun), n360(Lm + dl), 1.000001018

def positions(jd):   # tropical, mean equinox of date
    yr = 2000 + (jd - 2451545) / 365.25; T = (jd + delta_t(yr) / 86400 - 2451545) / 36525
    s, m, _ = sun_moon(T); out = {SU: s, MO: m}; ex, ey, ez = helio('E', T); prec = 1.3969713 * T + 0.0003086 * T * T
    for k in (MA, ME, JU, VE, SA):
        t = T
        for _ in range(2):
            x, y, z = helio(k, t); dx, dy, dz = x - ex, y - ey, z - ez; r = math.sqrt(dx * dx + dy * dy + dz * dz); t = T - r * 0.0057755183 / 36525
        out[k] = n360(math.atan2(dy, dx) / D + prec - 0.0057 * math.cos((s - prec - math.atan2(dy, dx) / D) * D))
    node = 125.0445479 - 1934.1362891 * T + 0.0020754 * T * T; out[RA] = n360(node); out[KE] = n360(node + 180); return out, T

def ayan(T): return 23.857092 + (5028.796195 * T + 1.1054348 * T * T) / 3600

def ascendant(jd, lat, lon, T):
    dpsi, deps = nutation(T); eps = 23.4392911 - 0.0130042 * T + deps; u = (jd - 2451545) / 36525
    gmst = 280.46061837 + 360.98564736629 * (jd - 2451545) + 0.000387933 * u * u; ramc = n360(gmst + dpsi * math.cos(eps * D) + lon) * D; e = eps * D
    asc = n360(math.atan2(math.cos(ramc), -(math.sin(ramc) * math.cos(e) + math.tan(lat * D) * math.sin(e))) / D); mc = n360(math.atan2(math.sin(ramc), math.cos(ramc) * math.cos(e)) / D)
    return asc, mc, dpsi

def sun_alt(jd, lat, lon):
    T = (jd - 2451545) / 36525; s, _, _ = sun_moon(T); e = (23.4392911 - 0.0130042 * T) * D; l = s * D
    ra = math.atan2(math.sin(l) * math.cos(e), math.cos(l)); de = math.asin(math.sin(l) * math.sin(e)); th = (280.46061837 + 360.98564736629 * (jd - 2451545) + lon) * D
    return math.asin(math.sin(lat * D) * math.sin(de) + math.cos(lat * D) * math.cos(de) * math.cos(th - ra)) / D

# ---------------------------------------------------------------- divisional charts (Parashara)
def varga(L, n):
    s = int(L // 30) % 12; d = L - 30 * math.floor(L / 30); odd = s % 2 == 0; mv = s % 3; part = lambda k: min(k - 1, int(d * k / 30 + 1e-12))
    if n == 1: return s
    if n == 2: return (4 if d < 15 else 3) if odd else (3 if d < 15 else 4)
    if n == 3: return (s + 4 * part(3)) % 12
    if n == 4: return (s + 3 * part(4)) % 12
    if n == 7: return (s + (0 if odd else 6) + part(7)) % 12
    if n == 9: return ([0, 9, 6, 3][s % 4] + part(9)) % 12
    if n == 10: return (s + (0 if odd else 8) + part(10)) % 12
    if n == 12: return (s + part(12)) % 12
    if n == 16: return ([0, 4, 8][mv] + part(16)) % 12
    if n == 20: return ([0, 8, 4][mv] + part(20)) % 12
    if n == 24: return ((4 if odd else 3) + part(24)) % 12
    if n == 27: return ([0, 3, 6, 9][s % 4] + part(27)) % 12
    if n == 30:
        for lim, sg in ([(5, 0), (10, 10), (18, 8), (25, 2), (30, 6)] if odd else [(5, 1), (12, 5), (20, 11), (25, 9), (30, 7)]):
            if d < lim: return sg
    if n == 40: return ((0 if odd else 6) + part(40)) % 12
    if n == 45: return ([0, 4, 8][mv] + part(45)) % 12
    if n == 60: return (s + part(60)) % 12

# ---------------------------------------------------------------- Ashtakavarga (BPHS): places that give a point, counted from Sun .. Saturn, lagna
AV = {
    SU: ['1 2 4 7 8 9 10 11', '3 6 10 11', '1 2 4 7 8 9 10 11', '3 5 6 9 10 11 12', '5 6 9 11', '6 7 12', '1 2 4 7 8 9 10 11', '3 4 6 10 11 12'],
    MO: ['3 6 7 8 10 11', '1 3 6 7 10 11', '2 3 5 6 9 10 11', '1 3 4 5 7 8 10 11', '1 4 7 8 10 11 12', '3 4 5 7 9 10 11', '3 5 6 11', '3 6 10 11'],
    MA: ['3 5 6 10 11', '3 6 11', '1 2 4 7 8 10 11', '3 5 6 11', '6 10 11 12', '6 8 11 12', '1 4 7 8 9 10 11', '1 3 6 10 11'],
    ME: ['5 6 9 11 12', '2 4 6 8 10 11', '1 2 4 7 8 9 10 11', '1 3 5 6 9 10 11 12', '6 8 11 12', '1 2 3 4 5 8 9 11', '1 2 4 7 8 9 10 11', '1 2 4 6 8 10 11'],
    JU: ['1 2 3 4 7 8 9 10 11', '2 5 7 9 11', '1 2 4 7 8 10 11', '1 2 4 5 6 9 10 11', '1 2 3 4 7 8 10 11', '2 5 6 9 10 11', '3 5 6 12', '1 2 4 5 6 7 9 10 11'],
    VE: ['8 11 12', '1 2 3 4 5 8 9 11 12', '3 5 6 9 11 12', '3 5 6 9 11', '5 8 9 10 11', '1 2 3 4 5 8 9 10 11', '3 4 5 8 9 10 11', '1 2 3 4 5 8 9 11'],
    SA: ['1 2 4 7 8 10 11', '3 6 11', '3 5 6 10 11 12', '6 8 9 10 11 12', '5 6 11 12', '6 11 12', '3 5 6 11', '1 3 4 6 10 11']}
AV = {k: [set(map(int, x.split())) for x in v] for k, v in AV.items()}
RASHI_M = [7, 10, 8, 4, 10, 5, 7, 8, 9, 5, 11, 12]; GRAHA_M = {SU: 5, MO: 5, MA: 8, ME: 5, JU: 10, VE: 7, SA: 5}

def reduce_av(b, sign):   # trikona, then ekadhipatya reduction; then rashi and graha pinda
    b = b[:]
    for i in range(4):
        t = (i, i + 4, i + 8); v = [b[x] for x in t]
        if 0 in v: continue
        if v[0] == v[1] == v[2]:
            for x in t: b[x] = 0
        else:
            m = min(v)
            for x in t: b[x] -= m
    occ = {sign[p] for p in range(7)}
    for x, y in ((0, 7), (1, 6), (2, 5), (8, 11), (9, 10)):
        if b[x] == 0 or b[y] == 0: continue
        ox, oy = x in occ, y in occ
        if ox and oy: continue
        if not ox and not oy:
            if b[x] == b[y]: b[x] = b[y] = 0
            else: b[x] = b[y] = min(b[x], b[y])
        else:
            o, e = (x, y) if ox else (y, x); b[e] = 0 if b[e] <= b[o] else b[o]
    r = sum(b[s] * RASHI_M[s] for s in range(12)); g = sum(b[sign[p]] * GRAHA_M[p] for p in range(7)); return b, r, g

# ---------------------------------------------------------------- KP lords: star, sub, sub-sub by dasha years
def kp_lords(L):
    span = 360 / 27; k = int(L / span + 1e-12) % 27; star = VIM[k % 9]; pos = L - k * span; out = [LORD[int(L // 30) % 12], star]; w = span; lead = star
    for _ in range(2):
        i = VIM.index(lead); a = 0.0
        for j in range(9):
            p = VIM[(i + j) % 9]; ln = w * YRS[p] / 120
            if pos < a + ln or j == 8: break
            a += ln
        out.append(p); pos -= a; w = ln; lead = p
    return out, min(pos, w - pos)   # and the distance to the nearest edge, to skip cases that sit on it

# ---------------------------------------------------------------- avakahada
VASHYA = lambda s, d: {0: 0, 1: 0, 2: 1, 3: 2, 4: 3, 5: 1, 6: 1, 7: 4, 10: 1, 11: 2}.get(s, None) if s not in (8, 9) else ((1 if d < 15 else 0) if s == 8 else (0 if d < 15 else 2))
YONI = 'horse elephant sheep serpent serpent dog cat sheep cat rat rat cow buffalo tiger buffalo tiger deer deer dog monkey mongoose monkey lion horse lion cow elephant'.split()
GANA = 'D M R M D M D D R R M M D R D R D R R M M D R R M M D'.split()
NADI = [0, 1, 2, 2, 1, 0, 0, 1, 2, 2, 1, 0, 0, 1, 2, 2, 1, 0, 0, 1, 2, 2, 1, 0, 0, 1, 2]
LET = ('Chu Che Cho La|Li Lu Le Lo|A Ee Oo E|O Va Vi Vu|Ve Vo Ka Ki|Ku Gha Nga Chha|Ke Ko Ha Hi|Hu He Ho Da|Di Du De Do|Ma Mi Mu Me|Mo Ta Ti Tu|Te To Pa Pi|Pu Sha Na Tha|Pe Po Ra Ri|Ru Re Ro Ta|Ti Tu Te To|Na Ni Nu Ne|'
       'No Ya Yi Yu|Ye Yo Bha Bhi|Bhu Dha Pha Dha|Bhe Bho Ja Ji|Khi Khu Khe Kho|Ga Gi Gu Ge|Go Sa Si Su|Se So Da Di|Du Tha Jha Na|De Do Cha Chi').split('|')
LET = [x.split() for x in LET]
SKEL = lambda s: s.lower().replace('kh', 'g').replace('aa', 'a').replace('ee', 'i').replace('oo', 'u').replace('chh', 'ch').replace('w', 'v')

# ---------------------------------------------------------------- one kundli
class Chart:
    def __init__(s, d):
        s.d = d; s.sid = d['sid']; s.lag = int(d['as'] // 30) % 12; s.sg = [int(x // 30) % 12 for x in s.sid]; s.dg = [x % 30 for x in s.sid]
        s.h = [(g - s.lag) % 12 + 1 for g in s.sg]
    lord = lambda s, h: LORD[(s.lag + h - 1) % 12]
    owns = lambda s, p: [h for h in range(1, 13) if s.lord(h) == p]
    frm = lambda s, p, q: (s.sg[p] - s.sg[q]) % 12 + 1
    own = lambda s, p: LORD[s.sg[p]] == p
    exa = lambda s, p: EXALT.get(p) == s.sg[p]
    deb = lambda s, p: p in EXALT and (EXALT[p] + 6) % 12 == s.sg[p]
    great = lambda s, p: s.own(p) or s.exa(p)
    tog = lambda s, p, q: s.sg[p] == s.sg[q]
    opp = lambda s, p, q: (s.sg[p] - s.sg[q]) % 12 == 6
    swap = lambda s, p, q: p != q and LORD[s.sg[p]] == q and LORD[s.sg[q]] == p
    def sees(s, p, q):   # drishti of p on q
        k = s.frm(q, p); return k == 7 or (p == MA and k in (4, 8)) or (p in (JU, RA, KE) and k in (5, 9)) or (p == SA and k in (3, 10))

KEN = (1, 4, 7, 10)
def yogas(c, strong, female):
    """the 42 yogas from their rules in words (BPHS, Phaladeepika, B. V. Raman)"""
    Y = set(); h, sg = c.h, c.sg; BEN = (ME, JU, VE); HARD = (SU, MA, SA, RA, KE); five = (MA, ME, JU, VE, SA); L1 = c.lord(1)
    add = lambda k, x: Y.add(k) if x else None
    add('gk', c.frm(JU, MO) in KEN); add('bu', c.tog(SU, ME)); add('cm', c.tog(MO, MA)); add('gm', c.tog(JU, MA) or c.opp(JU, MA))
    for k, p in (('ru', MA), ('bh', ME), ('ha', JU), ('ma', VE), ('sh', SA)): add(k, c.great(p) and h[p] in KEN)
    add('vr', any(h[c.lord(x)] in (6, 8, 12) for x in (6, 8, 12)))
    # cancelled debilitation: one of the five classical grounds
    def nb(p):
        s0 = sg[p]; dl = LORD[s0]; ex = [q for q in EXALT if EXALT[q] == s0]; el = LORD[EXALT[p]]; cand = [dl, el] + ex
        return any(h[q] in KEN or c.frm(q, MO) in KEN for q in cand) or c.sees(dl, p) or c.swap(p, dl) or c.tog(dl, p)
    c.nbrule = {p: nb(p) for p in range(7) if c.deb(p)}
    pair = lambda a, b: a != b and (c.tog(a, b) or c.opp(a, b) or c.swap(a, b) or (c.sees(a, b) and c.sees(b, a)))   # the ties of BPHS: together, looking at each other (for Mars and Saturn also 4th and 10th), exchange
    add('rj', any(pair(c.lord(a), c.lord(b)) for a in KEN for b in (1, 5, 9)))
    add('yk', any(set(c.owns(p)) & {4, 7, 10} and set(c.owns(p)) & {5, 9} for p in range(7))); add('dk', pair(c.lord(9), c.lord(10)))
    add('dh', any(c.lord(a) != c.lord(b) and c.tog(c.lord(a), c.lord(b)) for a in (2, 11) for b in (1, 5, 9)))
    for a in range(7):
        for b in range(a + 1, 7):
            if c.swap(a, b): o = {h[a], h[b]}; Y.add('dp' if o & {6, 8, 12} else 'kp' if 3 in o else 'mp')   # the two houses whose signs are swapped (Phaladeepika 6.32)
    m2, m12 = any(c.frm(p, MO) == 2 for p in five), any(c.frm(p, MO) == 12 for p in five); add('du', m2 and m12); add('su', m2 and not m12); add('an', m12 and not m2)
    s2, s12 = any(c.frm(p, SU) == 2 for p in five), any(c.frm(p, SU) == 12 for p in five); add('ub', s2 and s12); add('ve', s2 and not s12); add('vo', s12 and not s2)
    add('ad', sum(c.frm(p, MO) in (6, 7, 8) for p in BEN) >= 2); add('ld', sum(h[p] in (6, 7, 8) for p in BEN) >= 2 and not any(h[p] in (6, 7, 8) for p in HARD))
    add('am', any(h[p] == 10 or c.frm(p, MO) == 10 for p in BEN))
    a, b = [p for p in range(7) if h[p] == 12], [p for p in range(7) if h[p] == 2]; soft = lambda p: p in BEN; tough = lambda p: p in (SU, MA, SA) or c.tog(p, RA)
    k1 = bool(a) and bool(b) and all(map(soft, a + b)); add('sk', k1); add('pk', not k1 and bool(a) and bool(b) and all(map(tough, a + b)))
    good = (1, 4, 5, 7, 9, 10); add('la', c.great(c.lord(9)) and h[c.lord(9)] in good and strong[L1])
    jl = LORD[sg[JU]]; add('sa', all(h[p] in (1, 2, 4, 5, 7, 9, 10) for p in BEN) and (c.great(JU) or jl in FRIEND[JU][0]))
    up = (3, 6, 10, 11); add('va', max(sum(h[p] in up for p in BEN), sum(c.frm(p, MO) in up for p in BEN)) >= 2)
    jd, (rise, sett) = c.d['jd'], c.d['sun']; day = rise is not None and sett is not None and rise <= jd < sett; odd = lambda x: x % 2 == 0
    add('mb', (day and odd(sg[SU]) and odd(sg[MO]) and odd(c.lag)) if not female else (not day and not odd(sg[SU]) and not odd(sg[MO]) and not odd(c.lag)))
    ang = lambda p, q: p != q and c.frm(p, q) in KEN; add('ka', ang(c.lord(4), c.lord(9)) and strong[L1]); add('sn', ang(c.lord(5), c.lord(6)) and strong[L1])
    add('ch', (c.exa(L1) and h[L1] in KEN and c.sees(JU, L1)) or any(sum(h[p] == x for p in BEN) >= 2 for x in (1, 7, 9, 10)))
    add('pa', any(h[p] in KEN for p in BEN) and not any(h[p] in (6, 8) for p in HARD))
    add('as', any(c.lord(x) == JU for x in (2, 5, 11)) and any(c.frm(c.lord(x), MO) in KEN for x in (2, 9, 11)))
    j = lambda p: c.tog(p, JU) or c.sees(p, JU); add('kn', h[JU] in (2, 5) and ((j(ME) and j(VE)) or LORD[sg[JU]] in (ME, VE)))
    add('cs', all(any(h[p] == x for p in range(7)) for x in KEN)); add('pv', max(collections.Counter(sg[:7]).values()) >= 4); add('sz', c.frm(MO, JU) in (6, 8, 12) and h[MO] not in KEN)
    return Y

def nabhasa(c):
    H = [c.h[p] for p in range(7)]; S = {c.sg[p] for p in range(7)}; hs = set(H); Y = []
    rot = lambda a, n: {(a + i - 1) % 12 + 1 for i in range(n)}
    # asraya
    if all(s % 3 == 0 for s in S): Y.append('rajju')
    elif all(s % 3 == 1 for s in S): Y.append('musala')
    elif all(s % 3 == 2 for s in S): Y.append('nala')
    # dala
    kb = {c.h[p] for p in (ME, JU, VE)} & set(KEN); km = {c.h[p] for p in (SU, MA, SA)} & set(KEN)
    if len(kb) == 3 and not km: Y.append('mala')
    elif len(km) == 3 and not kb: Y.append('sarpa')
    # akriti
    if hs in ({1, 4}, {4, 7}, {7, 10}, {10, 1}): Y.append('gada')
    if hs == {1, 7}: Y.append('shakata')
    if hs == {4, 10}: Y.append('vihaga')
    if hs == {1, 5, 9}: Y.append('shringataka')
    if hs in ({2, 6, 10}, {3, 7, 11}, {4, 8, 12}): Y.append('hala')
    if hs == set(KEN):
        soft, hard = {c.h[p] for p in (ME, JU, VE)}, {c.h[p] for p in (SU, MA, SA)}
        Y.append('vajra' if soft <= {1, 7} and hard <= {4, 10} else 'yava' if soft <= {4, 10} and hard <= {1, 7} else 'kamala')
    if len(hs) > 1 and (hs <= {2, 5, 8, 11} or hs <= {3, 6, 9, 12}): Y.append('vapi')
    for n, a in (('yupa', 1), ('shara', 4), ('shakti', 7), ('danda', 10)):
        if hs == rot(a, 4): Y.append(n)
    for n, a in (('nauka', 1), ('kuta', 4), ('chhatra', 7), ('chapa', 10)):
        if hs == rot(a, 7): Y.append(n)
    if any(hs == rot(a, 7) for a in (2, 3, 5, 6, 8, 9, 11, 12)): Y.append('ardhachandra')
    if hs == {1, 3, 5, 7, 9, 11}: Y.append('chakra')
    if hs == {2, 4, 6, 8, 10, 12}: Y.append('samudra')
    return Y or [{1: 'gola', 2: 'yuga', 3: 'shula', 4: 'kedara', 5: 'pasha', 6: 'dama', 7: 'vina'}[len(S)]]

def doshas(c):
    h, sg = c.h, c.sg; W = (1, 2, 4, 7, 8, 12); m = [h[MA] in W, c.frm(MA, MO) in W, c.frm(MA, VE) in W]
    seen = c.tog(JU, MA) or c.sees(JU, MA); can = sg[MA] in (0, 7, 9) or seen or sg[MA] in (4, 10) or {2: (2, 5), 4: (0, 7), 7: (3, 9), 8: (8, 11), 12: (1, 6)}.get(h[MA], ()) and sg[MA] in {2: (2, 5), 4: (0, 7), 7: (3, 9), 8: (8, 11), 12: (1, 6)}[h[MA]]
    arc = [n360(c.sid[p] - c.sid[RA]) for p in range(7)]; node = lambda p: c.tog(p, RA) or c.tog(p, KE); five = (MA, ME, JU, VE, SA); near = any(c.frm(p, MO) in (2, 12) for p in five); withm = any(c.tog(p, MO) for p in five); ken = any(h[p] in KEN or c.frm(p, MO) in KEN for p in five)
    return dict(manglik='no' if not any(m) else 'bhang' if can else 'yes' if m[0] or m[1] else 'part', kaalsarp=all(a < 180 for a in arc) or all(a > 180 for a in arc), pitra=node(SU) or h[RA] == 9 or h[KE] == 9, grahan=node(SU) or node(MO), guruchandal=node(JU),
                angarak=node(MA), shrapit=c.tog(SA, RA), vish=c.tog(MO, SA), kemadruma='no' if near or withm else 'bhang' if ken else 'yes', gandmool=int(c.sid[MO] / (360 / 27)) in (0, 8, 9, 17, 18, 26))

fail = collections.defaultdict(list); done = collections.Counter(); worst = collections.defaultdict(float)
def eq(k, a, b, i):
    done[k] += 1
    if a != b: fail[k].append((i, a, b))
def near(k, a, b, tol, i, turn=True):
    done[k] += 1; e = abs(diff(a, b)) if turn else abs(a - b); worst[k] = max(worst[k], e)
    if e > tol: fail[k].append((i, a, b, round(e, 5)))

# ---------------------------------------------------------------- Shadbala (BPHS 27; B.V. Raman, Graha and Bhava Balas), in virupas
DEEP = {SU: 10, MO: 33, MA: 298, ME: 165, JU: 95, VE: 357, SA: 200}                                      # deepest exaltation
MOOL = {SU: (4, 0, 20), MO: (1, 3, 30), MA: (0, 0, 12), ME: (5, 15, 20), JU: (8, 0, 10), VE: (6, 0, 15), SA: (10, 0, 20)}
NAT = [60, 51.43, 17.14, 25.71, 34.29, 42.86, 8.57]; CHALD = [SA, JU, MA, SU, VE, ME, MO]; FEM = (MO, VE)
PART = ['uchcha', 'saptavargaja', 'oja-yugma', 'kendradi', 'drekkana', 'dig', 'nathonnatha', 'paksha', 'tribhaga', 'year', 'month', 'day', 'hora', 'ayana', 'war', 'cheshta', 'naisargika', 'drik', 'total', 'ishta', 'kashta']
GAZE = [(0, 0), (30, 0), (60, 15), (90, 45), (120, 30), (150, 0), (180, 60), (300, 0), (360, 0)]         # how strongly a planet looks at a point so many degrees ahead
EXTRA = {MA: ((90, 120, 15), (210, 240, 15)), JU: ((120, 150, 30), (240, 270, 30)), SA: ((60, 90, 45), (270, 300, 45))}
def gaze(p, a):
    a %= 360
    for (x0, y0), (x1, y1) in zip(GAZE, GAZE[1:]):
        if x0 <= a < x1: v = y0 + (y1 - y0) * (a - x0) / (x1 - x0); break
    return min(60, v + sum(z for lo, hi, z in EXTRA.get(p, ()) if lo <= a < hi))
def crossing(jd, lat, lon, up, step):   # the next moment (or the last one, with a negative step) at which the upper edge of the Sun passes the horizon
    f = lambda t: sun_alt(t, lat, lon) + 0.8333; t, v = jd, f(jd)
    for _ in range(170):
        u = t + step; w = f(u); a, b = (v, w) if step > 0 else (w, v)
        if (a < 0 <= b) if up else (a >= 0 > b):
            lo, hi = (t, u) if step > 0 else (u, t)
            for _ in range(22):
                m = (lo + hi) / 2
                if (f(m) >= 0) == up: hi = m
                else: lo = m
            return (lo + hi) / 2
        t, v = u, w
    return None
def helpful(c):   # benefics of the moment: Jupiter, Venus, the waxing Moon, and Mercury by its company
    wax = n360(c.sid[MO] - c.sid[SU]) < 180; good = {JU, VE} | ({MO} if wax else set()); by = [q for q in range(9) if q != ME and c.tog(q, ME)]
    g, b = [q for q in by if q in good], [q for q in by if q not in good]
    if len(b) < len(g) or not b or (len(b) == len(g) and min(by, key=lambda q: abs(diff(c.sid[q], c.sid[ME]))) in good): good.add(ME)
    return good
def strength(c, d, i):
    jd, sid = d['jd'], c.sid; (_, _, _, _, _, tz, lat, lon, _) = d['b']; T = (jd + delta_t(2000 + (jd - 2451545) / 365.25) / 86400 - 2451545) / 36525; asc, mc = d['as'], n360(d['mc'] - d['ay']); good = helpful(c); own, wrong = [], set()
    e = n360(sid[MO] - sid[SU]); e = min(e, 360 - e); r0 = None if d['pol'] else crossing(jd, lat, lon, True, -0.01); s0 = r0 and crossing(r0 + 0.02, lat, lon, False, 0.01); r1 = s0 and crossing(s0, lat, lon, True, 0.01)
    lords = None
    if r1 and jd - r0 < 1.2:
        loc = r0 + tz / 24; wd = int(math.floor(loc + 1.5)) % 7; ah = int(math.floor(loc + 0.5)) - 2434012 + 174   # Raman's Table I: 174 days have gone at the end of 1951
        hr = (jd - r0) * 24; x = 3 * (jd - r0) / (s0 - r0) if jd < s0 else 3 + 3 * (jd - s0) / (r1 - s0)
        lords = [(3 + 3 * (ah // 360)) % 7, (3 + 2 * (ah // 30)) % 7, wd, CHALD.index(wk(wd)) + int(hr), [ME, SU, SA, MO, VE, MA][min(5, int(x))]]; lords = [wk(lords[0]), wk(lords[1]), wk(wd), CHALD[lords[3] % 7], lords[4]]
        edge = [jd - r0 < 0.002 or r1 - jd < 0.002] * 3 + [min(hr % 1, 1 - hr % 1) < 0.04, min(x % 1, 1 - x % 1) < 0.02]
        for k, (a, b, z) in enumerate(zip(lords, d['sl'], edge)):
            if not z: eq('lord of the ' + ['year', 'month', 'day', 'hora', 'third of the day'][k], a, b, i)
        hn = abs((jd - (r0 + s0) / 2) * 24) % 24; hn = min(hn, 24 - hn)
    lords = d['sl']; tot = {}
    for p in range(7):
        L, sg, dg = sid[p], c.sg[p], c.dg[p]; app = d['sb'][p]; m = [0.0] * 21
        m[0] = abs(diff(L, DEEP[p] + 180)) / 3
        for n in (1, 2, 3, 7, 9, 12, 30):
            v = varga(L, n) if n > 1 else sg; o = LORD[v]
            if n == 1 and v == MOOL[p][0] and MOOL[p][1] <= dg < MOOL[p][2]: m[1] += 45
            elif o == p: m[1] += 30
            else: f = (1 if o in FRIEND[p][0] else 0 if o in FRIEND[p][1] else -1) + (1 if c.frm(o, p) in (2, 3, 4, 10, 11, 12) else -1); m[1] += {2: 22.5, 1: 15, 0: 7.5, -1: 3.75, -2: 1.875}[f]
        m[2] = 15 * sum((v % 2 == 1) == (p in FEM) for v in (sg, varga(L, 9))); m[3] = {1: 60, 2: 30, 0: 15}[c.h[p] % 3]; m[4] = 15 if int(dg / 10) == (2 if p in FEM else 1 if p in (ME, SA) else 0) else 0
        weak = {SU: mc + 180, MA: mc + 180, MO: mc, VE: mc, ME: asc + 180, JU: asc + 180, SA: asc}[p]; m[5] = abs(diff(L, weak)) / 3
        m[6] = 60 if p == ME else (60 - 5 * hn if p in (SU, JU, VE) else 5 * hn) if r1 and jd - r0 < 1.2 else app[6]
        m[7] = e / 3 * 2 if p == MO else e / 3 if p in good else 60 - e / 3; m[8] = 60 if p == JU or p == lords[4] else 0; m[9], m[10], m[11], m[12] = 15 * (p == lords[0]), 30 * (p == lords[1]), 45 * (p == lords[2]), 60 * (p == lords[3])
        de = math.asin(math.sin((23.4392911 - 0.0130042 * T) * D) * math.sin(d['tr'][p] * D)) / D; m[13] = (24 + (abs(de) if p == ME else -de if p in (MO, SA) else de)) * 1.25 * (2 if p == SU else 1); m[14] = app[14]
        if p in (SU, MO): ck = min(60, m[13]) if p == SU else e / 3
        else:
            sun = 280.46646 + 36000.76983 * T; own_l = EL[p][3][0] + EL[p][3][1] * T + 1.3969713 * T; fast, mean = (own_l, sun) if p in (ME, VE) else (sun, own_l); tl = d['tr'][p]
            ck = m[15] = abs(diff(fast, mean + diff(tl, mean) / 2)) / 3
        m[16] = NAT[p]; m[17] = sum((1 if q in good else -1) * gaze(q, L - sid[q]) for q in range(7) if q != p) / 4; m[18] = sum(m[:18]); ck = ck if p in (SU, MO) else app[15]; m[19] = math.sqrt(m[0] * ck); m[20] = math.sqrt((60 - m[0]) * (60 - ck)); tot[p] = m[18]
        for k in range(21): near('shadbala ' + PART[k], m[k], app[k], {6: 0.25, 13: 0.02, 15: 0.4, 18: 0.6, 19: 0.02, 20: 0.02}.get(k, 2e-5), i, False)
    # house strength: its lord's Shadbala, the direction by the kind of sign on the house middle, and the drishti on that middle
    for h in range(12):
        md, ad, dg, dr, to = d['bh'][h]; z = int(md // 15) % 24; kind = 'man' if z // 2 in (2, 5, 6, 10) or z == 16 else 'four-footed' if z // 2 in (0, 1, 4) or z in (17, 18) else 'water' if z // 2 in (3, 11) or z == 19 else 'insect'; near('house strength, direction', abs(diff(md, {'man': asc + 180, 'four-footed': mc + 180, 'water': mc, 'insect': asc}[kind])) / 3, dg, 2e-5, i, False)
        near('house strength, lord', tot[LORD[int(md // 30) % 12]], ad, 0.6, i, False); near('house strength, drishti', sum((1 if q in good else -1) * gaze(q, md - sid[q]) for q in range(7)) / 4, dr, 2e-5, i, False); near('house strength, sum', ad + dg + dr, to, 2e-5, i, False)
wk = lambda n: [SU, MO, MA, ME, JU, VE, SA][n]

# ---------------------------------------------------------------- the dashas that BPHS 46 gives for some kundlis only, counted by stars
ST = 'Ashwini Bharani Krittika Rohini Mrigashira Ardra Punarvasu Pushya Ashlesha Magha P.Phalguni U.Phalguni Hasta Chitra Swati Vishakha Anuradha Jyeshtha Mula P.Ashadha U.Ashadha Shravana Dhanishta Shatabhisha P.Bhadra U.Bhadra Revati'.split()
BYSTAR = {'pan': ('Anuradha', [(SU, 12), (ME, 13), (SA, 14), (MA, 15), (VE, 16), (MO, 17), (JU, 18)]), 'sha': ('Revati', [(SU, 5), (MO, 5), (VE, 10), (ME, 10), (JU, 20), (MA, 20), (SA, 30)]),
          'cha': ('Swati', [(p, 12) for p in (SU, MO, MA, ME, JU, VE, SA)]), 'dwi': ('Mula', [(p, 9) for p in (SU, MO, MA, ME, JU, VE, SA, RA)]), 'shd': ('Shravana', [(MO, 1), (SU, 2), (JU, 3), (MA, 4), (ME, 5), (SA, 6), (VE, 7), (RA, 8)]),
          'sho': ('Pushya', [(SU, 11), (MA, 12), (JU, 13), (SA, 14), (KE, 15), (MO, 16), (ME, 17), (VE, 18)]), 'dwa': ('Revati', [(SU, 7), (JU, 9), (KE, 11), (ME, 13), (RA, 15), (MA, 17), (SA, 19), (MO, 21)])}
SIXTY = [(JU, 10, 3), (SU, 10, 4), (MA, 10, 3), (MO, 6, 4), (ME, 6, 3), (VE, 6, 4), (SA, 6, 3), (RA, 6, 4)]   # sixty years: 28 stars, Abhijit after Uttara Ashadha
def by_star(c, d, i):
    jd = d['jd']; m = c.sid[MO]; k = int(m * 27 / 360); f = m * 27 / 360 - k
    for q, (first, L) in BYSTAR.items():
        n = (ST.index(first) - k) % 27 if q == 'dwa' else (k - ST.index(first)) % 27; n %= len(L); t = jd - f * L[n][1] * 365.25; got = d[q] if q in ('sho', 'dwa') else d['cd'][q][1]
        for j, (l, a, b) in enumerate(got): p, y = L[(n + j) % len(L)]; eq('conditional dasha lord', p, l, i); near('conditional dasha start', t, a, 1e-5, i, False); t += y * 365.25; near('conditional dasha end', t, b, 1e-5, i, False)
    ed = [j * 40 / 3 for j in range(21)] + [276 + 2 / 3, 280 + 8 / 9] + [j * 40 / 3 for j in range(22, 28)]; j = max(z for z in range(28) if m >= ed[z]); at = j + (m - ed[j]) / (ed[j + 1] - ed[j]); a = 0; n = 0
    while at >= a + SIXTY[n][2]: a += SIXTY[n][2]; n += 1
    t = jd - (at - a) / SIXTY[n][2] * SIXTY[n][1] * 365.25
    for z, (l, a, b) in enumerate(d['cd']['shs'][1]): p, y, _ = SIXTY[(n + z) % 8]; eq('conditional dasha lord', p, l, i); near('conditional dasha start', t, a, 1e-5, i, False); t += y * 365.25; near('conditional dasha end', t, b, 1e-5, i, False)
    r, s = d['sun']; hora = varga(d['as'], 2); up = sun_alt(jd, d['b'][6], d['b'][7]) + 0.8333; want = dict(pan=varga(d['as'], 12) == 3, sha=varga(d['as'], 9) == c.lag, cha=c.h[c.lord(10)] == 10, dwi=c.h[c.lord(1)] == 7 or c.h[c.lord(7)] == 1, shs=c.h[SU] == 1, shd=hora == (4 if up > 0 else 3))
    for q, x in want.items():
        if q != 'shd' or (abs(up) > 0.05 and not d['pol']): eq('condition of a dasha', bool(x), bool(d['cd'][q][0]), i)

# ---------------------------------------------------------------- Sade Sati and Dhaiya, looked at every 20 days up to the year 2100
SAT = []
def saturn_times(c, d, i):
    if not SAT:
        for k in range(3660): t = 2415020.5 + 20 * k; q, T = positions(t); x = n360(q[SA] - ayan(T)); SAT.append((t, int(x // 30), 0.4 < x % 30 < 29.6))
    ph = {11: 'rising', 0: 'peak', 1: 'setting', 3: 'kantaka', 7: 'ashtama'}; seven = [z for x in d['ss'] for z in x]; half = d['dy']; a = b = 0; n = 0; ok = True
    for t, sg, sure in SAT:
        if t < d['jd'] or t > d['jd'] + 95 * 365.25 or not sure: continue
        n += 1; want = ph.get((sg - c.sg[MO]) % 12); got = next((z[2] for z in seven if z[0] <= t < z[1]), None); h = next((z[2] for z in half if z[0] <= t < z[1]), None)
        if want in ('rising', 'peak', 'setting') or got: ok &= want == got
        if want in ('kantaka', 'ashtama'): ok &= want == h
    eq('Sade Sati and Dhaiya', ok and n > 0 or d['jd'] > SAT[-1][0] - 400, True, i)

def check(d):
    i, (y, m, dd, hh, mm, tz, lat, lon, fem) = d['i'], d['b']; c = Chart(d); jd = d['jd']
    a = (14 - m) // 12; yy, mo2 = y + 4800 - a, m + 12 * a - 3; jdn = dd + (153 * mo2 + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045; near('julian day', jdn - 0.5 + (hh + mm / 60 - tz) / 24, jd, 1e-7, i, False)
    tr, T = positions(jd); tol = {SU: 0.012, MO: 0.025, MA: 0.13, ME: 0.09, JU: 0.2, VE: 0.12, SA: 0.3, RA: 0.02, KE: 0.02}
    for p in range(9): near('position ' + NAMES[p], tr[p], d['tr'][p], tol[p], i)
    near('ayanamsa', ayan(T), d['ay'], 0.0005, i); asc, mc, dpsi = ascendant(jd, lat, lon, T); near('ascendant', asc - dpsi, d['asc'], 0.002, i); near('midheaven', mc - dpsi, d['mc'], 0.001, i)
    for p in range(9): near('sidereal = tropical - ayanamsa', d['tr'][p] - d['ay'], c.sid[p], 1e-6, i)
    near('sidereal ascendant', d['asc'] - d['ay'], d['as'], 1e-6, i); eq('lagna', c.lag, d['lg'], i)
    tr2, _ = positions(jd + 0.5); tr1, _ = positions(jd - 0.5)
    for p in range(9):
        L = c.sid[p]; q = d['pl'][p]; k = int(L * 27 / 360 + 1e-12) % 27; eq('sign', c.sg[p], q[0], i); eq('house', c.h[p], q[1], i); eq('star', k, q[2], i); eq('quarter', int(L * 108 / 360 + 1e-12) % 4 + 1, q[3], i); eq('star lord', VIM[k % 9], q[4], i)
        sp = diff(tr2[p], tr1[p]); slow = {MA: 0.02, ME: 0.07, JU: 0.01, VE: 0.04, SA: 0.008}.get(p, 0)
        if abs(sp) > slow: eq('retrograde', int(sp < 0), q[5], i)
        if p in (MO, MA, ME, JU, VE, SA): lim = {MO: 12, MA: 17, ME: 12 if q[5] else 14, JU: 11, VE: 8 if q[5] else 10, SA: 15}[p]; eq('combust', int(abs(diff(L, c.sid[SU])) < lim), q[6], i)
        if p < 7: eq('dignity', 'exalted' if c.exa(p) else 'debilitated' if c.deb(p) else 'own' if c.own(p) else '', q[7], i)
    for n, row in d['vt'].items():
        for L, g in zip([d['as']] + c.sid, row): eq('divisional chart D' + n, varga(L, int(n)), g, i)
    sg8 = c.sg[:7] + [c.lag]; tot = [0] * 12
    for p in range(7):
        b = [sum((s - sg8[r]) % 12 + 1 in AV[p][r] for r in range(8)) for s in range(12)]; eq('ashtakavarga of ' + NAMES[p], b, d['bav'][p], i); tot = [x + y2 for x, y2 in zip(tot, b)]
        rb, r, g = reduce_av(b, c.sg); z = d['sh']['by'][NAMES[p]]; eq('reduced ashtakavarga', rb, z['b'], i); eq('shodhya pinda', (r, g, r + g), (z['r'], z['g'], z['t']), i)
    eq('sarvashtakavarga', tot, d['sav'], i); eq('sarvashtakavarga total', sum(tot), 337, i)
    # dashas
    f = c.sid[MO] * 27 / 360; k = int(f); f -= k; first = VIM.index(VIM[k % 9]); t = jd - f * YRS[VIM[first]] * 365.25
    for j, (l, s0, e0, ads) in enumerate(d['vim'][:9]):
        p = VIM[(first + j) % 9]; ln = YRS[p] * 365.25; eq('mahadasha lord', p, l, i); near('mahadasha start', t, s0, 1e-5, i, False); near('mahadasha end', t + ln, e0, 1e-5, i, False); u = t
        for q in range(9): z = VIM[(first + j + q) % 9]; eq('antardasha lord', z, ads[q][0], i); near('antardasha start', u, ads[q][1], 1e-5, i, False); u += ln * YRS[z] / 120
        if j == 2:
            w = t; o = (first + j) % 9
            for q in range(3): w += ln * YRS[VIM[(o + q) % 9]] / 120
            o3 = (o + 3) % 9; la = ln * YRS[VIM[o3]] / 120
            for q in range(9): z = VIM[(o3 + q) % 9]; eq('pratyantar lord', z, d['pd'][q][0], i); near('pratyantar start', w, d['pd'][q][1], 1e-5, i, False); w += la * YRS[z] / 120
        t += ln
    ygl = [MO, SU, JU, MA, ME, SA, VE, RA]; g = (k + 1 + 3) % 8; g = 8 if g == 0 else g; t = jd - f * g * 365.25
    for j, (l, s0, e0) in enumerate(d['yog']): n = (g - 1 + j) % 8; eq('yogini lord', ygl[n], l, i); near('yogini start', t, s0, 1e-5, i, False); t += (n + 1) * 365.25; near('yogini end', t, e0, 1e-5, i, False)
    # panchang
    el = n360(c.sid[MO] - c.sid[SU]); ti = int(el / 12); eq('tithi', (ti + 1, 'Shukla' if ti < 15 else 'Krishna'), tuple(d['pan'][:2]), i); eq('yoga of the day', int(n360(c.sid[MO] + c.sid[SU]) * 27 / 360) + 1, d['pan'][2] + (0 if d['pan'][2] else 27), i); eq('karana', int(el / 6) + 1, d['pan'][3] + (0 if d['pan'][3] else 60), i)
    r, s = d['sun']
    if r is not None and s is not None:
        for x, up in ((r, 1), (s, -1)) if not d['pol'] else (): near('height of the Sun at rise and set', sun_alt(x, lat, lon), -0.8333, 0.04, i, False); eq('the Sun moves the right way', (sun_alt(x + 0.003, lat, lon) - sun_alt(x - 0.003, lat, lon)) * up > 0, True, i)
        wd = int(math.floor(jd + tz / 24 + 1.5)) % 7; wd = (wd - 1) % 7 if jd < r and math.floor(r + tz / 24 + 0.5) == math.floor(jd + tz / 24 + 0.5) else wd; eq('weekday', wd, d['pan'][4], i)
    # avakahada
    v = d['avk']; ms, md = c.sg[MO], c.dg[MO]; nk = int(c.sid[MO] * 27 / 360); pd = int(c.sid[MO] * 108 / 360) % 4; eq('varna', {0: 2, 1: 1, 2: 0, 3: 3}[ms % 4], v['varna'], i); eq('vashya', VASHYA(ms, md), v['vashya'], i); eq('nadi', NADI[nk], v['nadi'], i); eq('gana', 'DMR'.index(GANA[nk]), v['gana'], i)
    yon.setdefault(v['yoni'], set()).add(YONI[nk]); eq('rashi lord', NAMES[LORD[ms]], v['rashiLord'], i); eq('tatva', ms % 4, v['tatva'], i); eq('name letter', SKEL(LET[nk][pd]), SKEL(v['letter']), i)
    # KP
    for L, z in list(zip(d['kc'], d['kl'])) + list(zip([n360(x - KP_LESS) for x in c.sid], d['kpl'])):
        lo, edge = kp_lords(L)
        if edge > 1e-6: eq('KP lords', lo, z, i)
    eq('KP cusps opposite', all(abs(diff(d['kc'][q] + 180, d['kc'][q + 6])) < 1e-6 for q in range(6)), True, i); near('KP first cusp', d['kc'][0], d['as'] - KP_LESS, 1e-6, i); near('KP tenth cusp', d['kc'][9], d['mc'] - (d['asc'] - d['as']) - KP_LESS, 0.0006, i)
    # Jaimini karakas (seven planets by degree)
    o = sorted(range(7), key=lambda p: -c.dg[p]); eq('karakas', [['AK', 'AmK', 'BK', 'MK', 'PK', 'GK', 'DK'][o.index(p)] for p in range(7)], d['kar'][:7], i)
    for p in range(9): eq('drishti', sorted({(c.h[p] + q - 2) % 12 + 1 for q in (7,) + {MA: (4, 8), JU: (5, 9), SA: (3, 10), RA: (5, 9), KE: (5, 9)}.get(p, ())}), sorted(d['asp'][p]), i)
    W = (c.h[MA], c.frm(MA, MO), c.frm(MA, VE)); eq('Mars counted from lagna, Moon, Venus', list(W), d['mg'], i)
    ds = doshas(c)
    for q, x in ds.items(): g = d['dosh'][q]; eq('dosha ' + q, x if isinstance(x, str) else x, g if isinstance(x, str) else g != 'no', i)
    Y = yogas(c, [x == 'strong' for x in d['st']], fem == 1); G = set(d['ye']); G.discard('nb')
    for q in sorted(Y ^ G): fail['yoga ' + q].append((i, q in Y, q in G))
    done['yogas'] += 41; eq('nabhasa yogas', sorted(nabhasa(c)), sorted(d['nb']), i); deb = [p for p in range(7) if c.deb(p)]; nbc.append((i, [(NAMES[p], c.nbrule[p]) for p in deb], 'nb' in d['ye']))
    EN = {'Gajakesari': 'gk', 'Budhaditya': 'bu', 'Chandra-Mangal': 'cm', 'Ruchaka': 'ru', 'Bhadra': 'bh', 'Hamsa': 'ha', 'Malavya': 'ma', 'Shasha': 'sh', 'Neecha Bhanga': 'nb', 'Raja Yoga': 'rj', 'Yogakaraka': 'yk', 'Dharma-Karmadhipati': 'dk', 'Dhana Yoga': 'dh', 'Maha Parivartana': 'mp', 'Khala Parivartana': 'kp', 'Dainya Parivartana': 'dp', 'Durudhara': 'du', 'Sunapha': 'su', 'Anapha': 'an', 'Adhi': 'ad', 'Amala': 'am', 'Shubha Kartari': 'sk', 'Papa Kartari': 'pk'}
    e = {EN.get(q.split(' (')[0], 'vr' if 'Vipareet' in q else '?' + q) for q in d['eng'] if q not in ('Kemadruma', 'Grahan', 'Guru-Chandal', 'Kaal Sarp')}; eq('engine yogas = page yogas', sorted(e), sorted(q for q in d['ye'] if q in set(EN.values()) | {'vr'}), i)
    # the year chart: the Sun is back at its birth place; Muntha moves one sign a year
    ag, vj, mu, muh, vl, vp = d['va']; tv, Tv = positions(vj); near('Sun at the year start', tv[SU] - ayan(Tv), c.sid[SU], 0.02, i); near('year start is near the birthday', vj, jd + ag * 365.25636, 1.2, i, False); eq('Muntha', (c.lag + ag) % 12, mu, i); eq('Muntha house', (mu - vl) % 12 + 1, muh, i)
    strength(c, d, i); by_star(c, d, i); saturn_times(c, d, i)
    va, _, dp = ascendant(vj, lat, lon, Tv); s = n360(va - ayan(Tv) - dp)
    if 0.05 < s % 30 < 29.95: eq('year lagna', int(s // 30), vl, i)
    for p in range(7):
        s = n360(tv[p] - ayan(Tv))
        if 0.35 < s % 30 < 29.65: eq('year chart signs', int(s // 30), vp[p], i)

yon = {}; nbc = []
n = 0
for fn in sys.argv[1:]:
    for line in open(fn, encoding='utf-8'):
        line = line.strip()
        if line.startswith('{"i"'): check(json.loads(line)); n += 1
for k, v in yon.items():
    if len(v) != 1: fail['yoni'].append((k, sorted(v)))
if len({next(iter(v)) for v in yon.values()}) != len(yon): fail['yoni'].append('two numbers for one animal')
bad = [x for x in nbc if bool([1 for _, r in x[1] if r]) != x[2]]
print(f'{n} kundlis, {sum(done.values()):,} comparisons, {len(done)} kinds')
print('largest differences:', '; '.join(f'{k} {v:.4f}' for k, v in sorted(worst.items()) if not k.startswith(('maha', 'antar', 'prat', 'yogini', 'jul', 'side'))))
print('cancelled debilitation told differently:', len(bad), bad[:4])
if fail:
    for k, v in sorted(fail.items(), key=lambda x: -len(x[1])): print(f'FAIL {k}: {len(v)} of {done.get(k, n)}  e.g. {v[:3]}')
else: print('no difference')
