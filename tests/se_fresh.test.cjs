// The engine inside index.html against a fresh Swiss Ephemeris reference (tests/se-fresh-reference.json, made with the swetest
// program of the Swiss Ephemeris C library and its JPL-based files by tools/audit/se_fresh.py): 600 random moments 1900-2100,
// 200 of them beyond the polar circles. Sidereal (Lahiri) longitudes, nodes, ascendant, MC, the Sun's and Moon's right
// ascension and declination of date, and the direction of motion.
// Run with: node --test tests/
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const cut = (a, b) => { const i = html.indexOf(a); assert.ok(i >= 0, 'missing ' + a); const j = html.indexOf(b, i); assert.ok(j > i, 'missing end ' + b); return html.slice(i, j); };
const A = new Function(cut('const Astro = (() => {', "if (typeof module !== 'undefined') module.exports = Astro;") + '; return Astro;')();
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'se-fresh-reference.json'), 'utf8'));
const arc = (a, b) => Math.abs(((a - b + 540) % 360) - 180) * 3600;
A.setAyanamsa('lahiri');

test(`planets and nodes agree with a fresh Swiss Ephemeris run (${ref.swetest}, ${ref.cases.length} moments)`, () => {
  const lim = { Sun: 3, Moon: 3, Mercury: 3, Venus: 3, Mars: 3, Jupiter: 3, Saturn: 3 };
  for (const c of ref.cases) {
    const pm = A.positions(c.jdUT, 'mean'), pt = A.positions(c.jdUT, 'true');
    for (const p in lim) assert.ok(arc(pm.sid[p], c.sid[p]) < lim[p], `${p} at JD ${c.jdUT}: ${arc(pm.sid[p], c.sid[p]).toFixed(2)}"`);
    assert.ok(arc(pm.sid.Rahu, c.sid.MeanRahu) < 1, `mean node at JD ${c.jdUT}`);
    assert.ok(arc(pt.sid.Rahu, c.sid.TrueRahu) < 5, `true node at JD ${c.jdUT}`);
  }
});

test('ascendant and MC agree with Swiss Ephemeris at every latitude, the polar regions included (no lagna on the setting side)', () => {
  let polar = 0;
  for (const c of ref.cases) {
    const a = A.ascendant(c.jdUT, c.lat, c.lon), ay = A.lahiri(c.jdUT), asc = A.rev(a.asc - ay), mc = A.rev(a.mc - ay);
    const lim = Math.abs(c.lat) <= 60 ? 10 : Math.abs(c.lat) <= 66.6 ? 30 : 60;
    if (Math.abs(c.lat) > 66.6) polar++;
    assert.ok(arc(asc, c.asc) < lim, `ascendant at JD ${c.jdUT}, lat ${c.lat}: ${arc(asc, c.asc).toFixed(1)}" (Swiss Ephemeris ${c.asc.toFixed(4)}, app ${asc.toFixed(4)})`);
    assert.ok(arc(mc, c.mc) < 10, `MC at JD ${c.jdUT}, lat ${c.lat}: ${arc(mc, c.mc).toFixed(1)}"`);
  }
  assert.ok(polar >= 150, `only ${polar} polar cases`);
});

test('the Sun\'s and Moon\'s right ascension and declination of date agree with Swiss Ephemeris within 3"', () => {
  for (const c of ref.cases) for (const b of ['Sun', 'Moon']) {
    const g = A.geoPlace(b, c.jdUT), dRa = arc(g.ra, c.ra[b]) * Math.cos(c.dec[b] * Math.PI / 180), dDec = arc(g.dec, c.dec[b]);
    assert.ok(dRa < 3 && dDec < 3, `${b} at JD ${c.jdUT}: RA ${dRa.toFixed(2)}", Dec ${dDec.toFixed(2)}"`);
  }
});

test('direct or retrograde: the same as Swiss Ephemeris whenever a planet moves more than 0.02° a day', () => {
  let n = 0;
  for (const c of ref.cases) {
    const p0 = A.positions(c.jdUT - 0.5, 'mean').sid, p1 = A.positions(c.jdUT + 0.5, 'mean').sid;
    for (const p of ['Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn']) {
      if (Math.abs(c.speed[p]) <= 0.02) continue; n++;
      const sp = ((p1[p] - p0[p] + 540) % 360) - 180;
      assert.strictEqual(Math.sign(sp), Math.sign(c.speed[p]), `${p} at JD ${c.jdUT}: app ${sp.toFixed(4)}°/day, Swiss Ephemeris ${c.speed[p]}`);
    }
  }
  assert.ok(n > 2500);
});

// The US Naval Observatory's celestial navigation service gives the Moon's Greenwich hour angle on 2021-08-30 at 16:11 UT1 as
// 151.871882°. Its API changelog (v4.0.1, 30 Sep 2022) says the extra digits are not guaranteed: "Accuracy is only guaranteed to
// values displayed on webpage" (0.1 arc minute). Swiss Ephemeris (ARMC 221°49'14.0747", Moon RA 69.94770458°) gives 151.8728717°,
// 3.56" from the USNO figure; the app is checked against Swiss Ephemeris, and is within the USNO page's 0.1'.
test('the Moon\'s Greenwich hour angle on 2021-08-30 16:11 UT1 agrees with Swiss Ephemeris within 1" (and USNO within its 0.1\')', () => {
  const jd = A.julianDay(2021, 8, 30, 0) + (16 + 11 / 60) / 24, gha = A.rev(A.gast(jd) - A.geoPlace('Moon', jd).ra);
  const se = A.rev(221 + 49 / 60 + 14.07465650 / 3600 - 69.94770458299);
  assert.ok(arc(gha, se) < 1, `app ${gha.toFixed(7)}, Swiss Ephemeris ${se.toFixed(7)}: ${arc(gha, se).toFixed(3)}"`);
  assert.ok(arc(gha, 151.871882) < 6, `USNO 151.871882: ${arc(gha, 151.871882).toFixed(3)}"`);
});
