// Checks the calculation engine inside index.html against Swiss Ephemeris and classical worked examples.
// Run with: node --test tests/
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const cut = (a, b) => { const i = html.indexOf(a); assert.ok(i >= 0, 'missing ' + a); const j = html.indexOf(b, i); assert.ok(j > i, 'missing end ' + b); return html.slice(i, j); };
const A = new Function(cut('const Astro = (() => {', "if (typeof module !== 'undefined') module.exports = Astro;") + '; return Astro;')();
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'se-reference.json'), 'utf8'));
const arcsec = (a, b) => Math.abs(((a - b + 540) % 360) - 180) * 3600;

test('planets, mean and true node agree with Swiss Ephemeris (Lahiri)', () => {
  const lim = { Sun: 3, Moon: 3, Mercury: 3, Venus: 3, Mars: 3, Jupiter: 3, Saturn: 3, MeanRahu: 3, TrueRahu: 5 };
  for (const c of ref.cases) {
    const pm = A.positions(c.jdUT, 'mean'), pt = A.positions(c.jdUT, 'true');
    for (const p of ['Sun', 'Moon', 'Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn']) assert.ok(arcsec(pm.sid[p], c.sid[p]) < lim[p], `${p} at JD ${c.jdUT}: ${arcsec(pm.sid[p], c.sid[p]).toFixed(1)}"`);
    assert.ok(arcsec(pm.sid.Rahu, c.sid.MeanRahu) < lim.MeanRahu, `mean node ${arcsec(pm.sid.Rahu, c.sid.MeanRahu).toFixed(1)}"`);
    assert.ok(arcsec(pt.sid.Rahu, c.sid.TrueRahu) < lim.TrueRahu, `true node ${arcsec(pt.sid.Rahu, c.sid.TrueRahu).toFixed(1)}"`);
  }
});

test('KP ruling day lord follows local sunrise in the place of judgement', () => {
  const day = (y, m, d, hh, mm, tz, lat, lon) => A.kpHorary(1, A.localToJd(y, m, d, hh, mm, 0, tz), lat, lon, 'mean', tz).ruling.day;
  assert.equal(day(2026, 12, 3, 6, 30, 5.5, 28.61, 77.21), 'Mercury'); // Thursday before sunrise in Delhi is still Wednesday
  assert.equal(day(2026, 12, 3, 7, 30, 5.5, 28.61, 77.21), 'Jupiter');
  assert.equal(day(2026, 12, 3, 21, 0, -5, 40.71, -74.0), 'Jupiter'); // New York evening: UT is already Friday
  assert.equal(day(2026, 12, 4, 5, 0, -5, 40.71, -74.0), 'Jupiter');
});

test('Tara koota keeps the classical rule: only 3rd, 5th and 7th taras lose points', () => {
  const src = cut('const tara = (from, to) =>', ';\n');
  const tara = new Function('return ' + src.replace('const tara = ', ''))();
  assert.equal(tara(4, 4), 1.5);  // same nakshatra: Janma tara, full points in this direction
  assert.equal(tara(0, 2), 0);    // Vipat
  assert.equal(tara(0, 1), 1.5);  // Sampat
});

test('Shadbala Hora uses 60-minute horas from sunrise and stays finite where the Sun does not rise', () => {
  const c = A.makeChart({ y: 2000, m: 1, d: 1, hh: 10, mm: 30, ss: 0, tz: 5.5, lat: 28.61, lon: 77.21, name: 't' });  // Saturday, Delhi, sunrise 07:13
  const s = A.shadbala(c);
  assert.equal(s.weekLord, 'Saturn'); assert.equal(s.horaLord, 'Sun');  // 4th hora after sunrise
  const polar = A.shadbala(A.makeChart({ y: 2026, m: 12, d: 15, hh: 12, mm: 0, ss: 0, tz: 1, lat: 69.65, lon: 18.96, name: 'p' }));
  assert.ok(Object.values(polar.planets).every(x => Number.isFinite(x.total)));
});

test('Ashtottari gives Abhijit its own share in the Saturn group', () => {
  const ctx = { A };
  const fn = new Function('A', cut('const AO = [', '// when Ashtottari is used') + '; return { aoPart, ashtottari };')(A);
  const ab = fn.aoPart(278); assert.equal(ab.g, 4); assert.equal(ab.part, 2);          // Abhijit
  const sr = fn.aoPart(285); assert.equal(sr.part, 3);                                  // rest of Shravana
  const ua = fn.aoPart(270); assert.equal(ua.part, 1); assert.ok(Math.abs(ua.f - (270 - 800 / 3) / 10) < 1e-9);
  const c = A.makeChart({ y: 2000, m: 1, d: 1, hh: 10, mm: 30, ss: 0, tz: 5.5, lat: 28.61, lon: 77.21, name: 't' });
  const ao = fn.ashtottari(c); assert.ok(ao.length >= 8 && ao.every(m => m.end > m.start));
});

test('Tajik Panchavargiya Bala reproduces the worked example of K.S. Charak (Varshaphala, ch. VI)', () => {
  const code = cut('const V_EX = ', 'function muddaDasha(c, v)');
  const V = new Function('A', code + '; return { pvBala, varsheshwar, tajikYogas };')(A);
  const ex = { Sun: [4, 3 + 50 / 60, 10], Moon: [1, 9 + 40 / 60, 7], Mars: [7, 7 + 42 / 60, 1], Mercury: [4, 18 + 20 / 60, 10], Jupiter: [8, 9 + 38 / 60, 2], Venus: [4, 21 + 45 / 60, 10], Saturn: [6, 17 + 13 / 60, 12] };
  const positions = {}; for (const [p, [s, d, h]] of Object.entries(ex)) positions[p] = { sign: s, deg: d, lon: s * 30 + d, house: h };
  const v = { positions, varshaLagna: 7, isDay: true, munthaLord: 'Jupiter', officeBearers: { munthaLord: 'Jupiter', janmaLagnaLord: 'Mars', varshaLagnaLord: 'Mars', triRashiPati: 'Sun', dinRatriPati: 'Sun' }, motion: { Sun: 0.98, Moon: 13.2, Mars: 0.5, Mercury: 1.1, Jupiter: 0.15, Venus: 1.2, Saturn: 0.08 } };
  const book = { Sun: 14.337, Moon: 8.875, Mars: 14.016, Mercury: 13.008, Jupiter: 14.766, Venus: 5.666, Saturn: 16.796 };
  for (const p in book) assert.ok(Math.abs(V.pvBala(p, v).vishwa - book[p]) < 0.005, `${p} ${V.pvBala(p, v).vishwa.toFixed(3)} vs ${book[p]}`);
  assert.equal(V.varsheshwar(v), 'Sun'); // Jupiter is strongest but does not see the year lagna
});

test('Delta-T joins smoothly at the 1860 boundary', () => {
  const c1 = A.positions(A.localToJd(1859, 12, 31, 12, 0, 0, 0), 'mean'), c2 = A.positions(A.localToJd(1860, 1, 1, 12, 0, 0, 0), 'mean');
  assert.ok(Math.abs(((c2.sid.Moon - c1.sid.Moon + 540) % 360) - 180 - 13.2) < 2.5);
});

// B.V. Raman, Graha and Bhava Balas: worked example for 16 Oct 1918, 14:22:16 IST, 13°N 77°35'E (Raman ayanamsa).
// The book's figures below are those PyJHora's own test (tests/pvr_tests.py, shadbala_BVRamanBook_tests) checks against.
const RAMAN_1918 = {
  uchcha: [3.03, 32.75, 37.06, 54.5, 56.33, 1.95, 34.79], sapta: [90, 48.75, 90, 135, 71.25, 116.25, 97.5], oja: [30, 15, 15, 30, 15, 30, 15],
  kendradi: [60, 30, 30, 60, 15, 15, 30], drekkana: [15, 0, 0, 0, 0, 15, 0], sthana: [198, 126.5, 172.06, 279.5, 157.58, 178.2, 177.3],
  dig: [48.10, 31.56, null, 21.09, 11.50, 15.15, 58.02], natho: [48.32, 11.68, 11.68, 60, 48.32, 48.32, 11.68],
  paksha: [16.54, 86.92, 16.54, 16.54, 43.46, 43.46, 16.54], tribhaga: [0, 0, 0, 0, 60, 0, 60], abda: [0, 0, 0, 0, 0, 0, 15], masa: [0, 0, 0, 30, 0, 0, 0],
  vara: [0, 0, 0, 45, 0, 0, 0], hora: [0, 60, 0, 0, 0, 0, 0], ayana: [38.12, 43.44, 1.84, 41.25, 59.4, 23.75, 13.75],
  kala: [102.98, 202.04, 30.06, 192.79, 211.18, 115.53, 116.97], chesta: [0, 0, 22.23, null, 35.26, 5.95, 21.14], drik: [15.86, -21.73, 0.95, 15.64, -16.04, 18.47, 7.21]
};
test('Shadbala reproduces B.V. Raman\'s worked example (16 Oct 1918)', () => {
  const c = A.makeChart({ y: 1918, m: 10, d: 16, hh: 14, mm: 22, ss: 16, tz: 5.5, lat: 13, lon: 77 + 35 / 60, name: 'raman', ayan: 'raman' });
  const s = A.shadbala(c), P = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'];
  A.setAyanamsa('lahiri');
  for (const [k, row] of Object.entries(RAMAN_1918)) P.forEach((p, i) => {
    if (row[i] == null) return;
    const tol = k === 'chesta' && p === 'Venus' ? 1 : ({ uchcha: 0.15, ayana: 1.3, kala: 1.3 }[k] ?? 0.5);
    assert.ok(Math.abs(s.planets[p][k] - row[i]) <= tol, `${k} ${p}: ${s.planets[p][k].toFixed(2)} vs book ${row[i]}`);
  });
  // known differences: the book prints Mars's Dig bala as 64.30, above the 60-virupa maximum (an arc of more than 180° was not
  // taken from 360°); and the app takes mean longitudes from modern elements, while Raman's tables (from Kedarnath Dutt's
  // Book of Fate) put Mercury's seeghrocha about 12° and Venus's about 2° away in 1918, so their Chesta differs a little
  assert.ok(Math.abs(s.planets.Mars.dig - 55.42) < 0.5, `Mars dig ${s.planets.Mars.dig}`);
  assert.ok(Math.abs(s.planets.Mercury.chesta - 2.3) < 5, `Mercury chesta ${s.planets.Mercury.chesta}`);
  assert.equal(s.yearLord, 'Saturn'); assert.equal(s.monthLord, 'Mercury'); assert.equal(s.weekLord, 'Mercury'); assert.equal(s.horaLord, 'Moon');
  assert.equal(s.mercuryBenefic, false);   // Mercury in Libra with the Sun counts as a malefic
  assert.deepEqual(s.war, []);
  const tot = { Sun: 424.24, Moon: 389.80, Jupiter: 433.71, Venus: 376.15, Saturn: 389.21 };
  for (const [p, v] of Object.entries(tot)) assert.ok(Math.abs(s.planets[p].total - v) < 2, `total ${p}: ${s.planets[p].total.toFixed(2)} vs ${v}`);
});

test('Shadbala: Sun and Moon carry no separate Chesta, Chesta uses the shorter arc, Yuddha bala in planetary war', () => {
  const s = A.shadbala(A.makeChart({ y: 1968, m: 1, d: 23, hh: 16, mm: 56, ss: 0, tz: 5, lat: 22.11, lon: 77.8, name: 'w' }));
  assert.equal(s.planets.Sun.chesta, 0); assert.equal(s.planets.Moon.chesta, 0);
  // Mars's mean (about 338°) and true (about 318°) longitudes lie on one side of 0° here, its seeghrocha (the mean Sun) near 278°:
  // the average must be about 328°, not 148°, giving a Chesta bala of about 16 (PyJHora 16.23)
  assert.ok(Math.abs(s.planets.Mars.chesta - 16.4) < 1.5, `Mars chesta ${s.planets.Mars.chesta}`);
  for (const p of A.PLANETS) { const x = s.planets[p]; assert.ok(Math.abs(x.total - (x.sthana + x.dig + x.kala + x.chesta + x.naisargika + x.drik)) < 1e-9); }
  // Jupiter and Saturn 0.02° apart on 21 Dec 2020: Saturn was to the north and wins
  const g = A.shadbala(A.makeChart({ y: 2020, m: 12, d: 21, hh: 19, mm: 0, ss: 0, tz: 5.5, lat: 28.61, lon: 77.21, name: 'gc' }));
  assert.equal(g.war.length, 1); assert.equal(g.war[0].victor, 'Saturn'); assert.equal(g.war[0].other, 'Jupiter');
  assert.ok(g.planets.Saturn.yuddha > 0 && Math.abs(g.planets.Saturn.yuddha + g.planets.Jupiter.yuddha) < 1e-9);
  const k = g.planets.Saturn; assert.ok(Math.abs(k.kala - (k.natho + k.paksha + k.tribhaga + k.abda + k.masa + k.vara + k.hora + k.ayana + k.yuddha)) < 1e-9);
});

test('Shadbala year and month lords follow Raman\'s Ahargana (PyJHora agrees on dates after 1951)', () => {
  // [date, time, year lord, month lord] from PyJHora's _abdadhipathi and _masadhipathi (git 6fca1477), Delhi
  const cases = [[[1982, 3, 13], [20, 3], 'Venus', 'Sun'], [[2011, 7, 3], [7, 5], 'Moon', 'Sun'], [[2041, 7, 2], [18, 7], 'Mercury', 'Mars'], [[1957, 11, 21], [18, 3], 'Sun', 'Mercury']];
  for (const [[y, m, d], [hh, mm], yl, ml] of cases) {
    const s = A.shadbala(A.makeChart({ y, m, d, hh, mm, ss: 0, tz: 5.5, lat: 28.6, lon: 77.2, name: 'a' }));
    assert.equal(s.yearLord, yl, `${y}-${m}-${d} year`); assert.equal(s.monthLord, ml, `${y}-${m}-${d} month`);
  }
});

test('Mercury counts as a malefic only when it shares its sign with more malefics', () => {
  // 1918 example: with the Sun alone -> malefic (above). 2026-12-11 Delhi noon: check against the rule directly
  for (const [y, m, d] of [[1991, 8, 27], [2000, 1, 1], [2014, 11, 11], [2026, 12, 11]]) {
    const c = A.makeChart({ y, m, d, hh: 12, mm: 0, ss: 0, tz: 5.5, lat: 28.6, lon: 77.2, name: 'm' }), s = A.shadbala(c), sg = p => Math.floor(c.sid[p] / 30);
    const wax = ((c.sid.Moon - c.sid.Sun) % 360 + 360) % 360 < 180, ben = q => q === 'Jupiter' || q === 'Venus' || (q === 'Moon' && wax);
    const w = A.ALL.filter(q => q !== 'Mercury' && sg(q) === sg('Mercury')), nb = w.filter(ben).length, nm = w.length - nb;
    if (nm !== nb) assert.equal(s.mercuryBenefic, nm < nb, `${y}-${m}-${d}`);
    assert.equal(s.planets.Mercury.paksha, s.mercuryBenefic ? s.planets.Jupiter.paksha : s.planets.Sun.paksha);
  }
});
