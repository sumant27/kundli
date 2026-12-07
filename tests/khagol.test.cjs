// Checks the sky engine (Khagol-Bhugol) inside index.html: eclipses against NASA's canon and the Government of India
// tables, rising and setting of the Moon against published times, and worked examples from Meeus.
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const i = html.indexOf('const Astro = (() => {'), j = html.indexOf("if (typeof module !== 'undefined') module.exports = Astro;", i);
const A = new Function(html.slice(i, j) + '; return Astro;')();
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'khagol-reference.json'), 'utf8'));
const MON = { Jan: 1, Feb: 2, Mar: 3, Apr: 4, May: 5, Jun: 6, Jul: 7, Aug: 8, Sep: 9, Oct: 10, Nov: 11, Dec: 12 };
const tdOf = (date, tm) => { const [y, mo, d] = date.split(' '), [h, m, s] = tm.split(':').map(Number); return A.julianDay(+y, MON[mo], +d, h + m / 60 + s / 3600); };
const minIST = jd => ((jd + 5.5 / 24 + 0.5) % 1) * 1440, mins = s => { const [h, m] = s.split(':'); return +h * 60 + +m; };

test('Meeus worked examples: nutation, Moon distance, Sun and Venus places, sidereal time', () => {
  const n = A.nutation(A.julianDay(1987, 4, 10, 0));
  assert.ok(Math.abs(n.dpsi * 3600 + 3.788) < 0.01 && Math.abs(n.deps * 3600 - 9.443) < 0.01, 'nutation');
  assert.ok(Math.abs(A.moonDist(A.julianDay(1992, 4, 12, 0)) - 368409.7) < 1, 'Moon distance');
  const ut = j => j - A.deltaT(j) / 86400, s = A.geoPlace('Sun', ut(A.julianDay(1992, 10, 13, 0)));
  assert.ok(Math.abs(s.ra - (13 + 13 / 60 + 30.749 / 3600) * 15) * 3600 < 0.5 && Math.abs(s.dec + (7 + 47 / 60 + 1.74 / 3600)) * 3600 < 0.5, 'Sun');
  const v = A.geoPlace('Venus', ut(A.julianDay(1992, 12, 20, 0)));
  assert.ok(Math.abs(v.ra - (21 + 4 / 60 + 41.454 / 3600) * 15) * 3600 < 1 && Math.abs(v.dec + (18 + 53 / 60 + 16.84 / 3600)) * 3600 < 1, 'Venus');
  assert.ok(Math.abs(A.gast(A.julianDay(1987, 4, 10, 0)) - 197.69223) * 3600 < 0.1, 'apparent sidereal time');
});

test('lunar eclipses 2018-2029 agree with NASA: greatest eclipse, gamma, magnitudes and durations', () => {
  for (const r of ref.lunar) {
    const tdRef = tdOf(r.date, r.td), e = A.lunarEclipse(tdRef), td = e.greatest + A.deltaT(e.greatest) / 86400;
    assert.ok(Math.abs(td - tdRef) * 86400 < 3, `${r.date} greatest ${((td - tdRef) * 86400).toFixed(1)} s`);
    assert.equal(e.type, { T: 'total', 'T+': 'total', 'T-': 'total', P: 'partial', N: 'penumbral', Ne: 'penumbral' }[r.type], r.date);
    assert.ok(Math.abs(e.gamma - r.gamma) < 3e-4 && Math.abs(e.pmag - r.pmag) < 6e-4 && Math.abs(e.umag - r.umag) < 6e-4, `${r.date} gamma/magnitude`);
    const got = [[e.P1, e.P4], [e.U1, e.U4], [e.U2, e.U3]].map(([a, b]) => a && b ? (b - a) * 1440 : null);
    r.dur.forEach((d, k) => { if (d == null) assert.equal(got[k], null, `${r.date} phase ${k}`); else assert.ok(Math.abs(got[k] - d) < 0.5, `${r.date} duration ${k}: ${got[k]} vs ${d}`); });
  }
});

test('solar eclipses 2018-2030 agree with NASA: type (hybrid included), greatest eclipse, gamma, magnitude', () => {
  const TY = { P: 'partial', T: 'total', A: 'annular', H: 'hybrid' };
  for (const r of ref.solar) {
    const tdRef = tdOf(r.date, r.td), e = A.solarEclipse(tdRef), td = e.greatest + A.deltaT(e.greatest) / 86400;
    assert.equal(e.type, TY[r.type], r.date);
    assert.ok(Math.abs(td - tdRef) * 86400 < 4, `${r.date} greatest ${((td - tdRef) * 86400).toFixed(1)} s`);
    assert.ok(Math.abs(e.gamma - r.gamma) < 3e-4 && Math.abs(e.mag - r.mag) < 6e-4, `${r.date} gamma ${e.gamma} magnitude ${e.mag}`);
  }
  // nothing missing and nothing extra over the 13 years
  assert.equal(A.eclipsesBetween(A.julianDay(2018, 1, 1, 0), A.julianDay(2031, 1, 1, 0)).filter(e => e.kind === 'solar').length, ref.solar.length);
});

test('annular eclipse of 21 June 2020 seen from Indian cities agrees with the Government of India table', () => {
  const e = A.solarEclipse(A.julianDay(2020, 6, 21, 6));
  for (const r of ref.india2020) {
    const L = A.solarLocal(e.greatest, { lat: r.lat, lon: r.lon, h: 0 });
    for (const [k, v] of [['C1', r.c1], ['max', r.max], ['C4', r.c4], ['C2', r.c2], ['C3', r.c3]]) {
      if (!v) { if (k === 'C2' || k === 'C3') assert.equal(L[k], undefined, `${r.place} has no annular phase`); continue; }
      assert.ok(Math.abs(minIST(L[k]) - mins(v)) < (k === 'C2' || k === 'C3' ? 0.4 : 1), `${r.place} ${k} ${minIST(L[k]).toFixed(1)} vs ${v}`);
    }
    assert.ok(Math.abs(L.mag - r.mag) < 0.01 && Math.abs(L.obsc * 100 - r.obs) < 1, `${r.place} magnitude ${L.mag} obscuration ${L.obsc}`);
  }
});

test('moonrise and moonset in New Delhi agree with published times to the minute', () => {
  const pl = { lat: 28.6139, lon: 77.209, h: 0 };
  for (const [d, rise, set] of ref.moonrise) {
    const [y, m, dd] = d.split('-').map(Number), o = A.riseTransitSet('Moon', y, m, dd, pl, 5.5);
    assert.ok(Math.floor(minIST(o.rise)) === mins(rise) || Math.abs(minIST(o.rise) - mins(rise) - 0.5) < 1, `${d} rise ${minIST(o.rise).toFixed(1)} vs ${rise}`);
    assert.ok(Math.floor(minIST(o.set)) === mins(set) || Math.abs(minIST(o.set) - mins(set) - 0.5) < 1, `${d} set ${minIST(o.set).toFixed(1)} vs ${set}`);
  }
});

test('equinoxes and solstices of 2026 fall at the published minute (UTC)', () => {
  const want = [[2026, 3, 20, 14, 46, 0], [2026, 6, 21, 8, 24, 90], [2026, 9, 23, 0, 5, 180], [2026, 12, 21, 20, 50, 270]];
  for (const [y, m, d, h, mi, lam] of want) {
    const j0 = A.julianDay(y, m, d, h + mi / 60), f = j => ((A.sunTrue(j) - lam + 540) % 360) - 180, j = A.rootIn(f, j0 - 0.2, j0 + 0.2);
    assert.ok(Math.abs(j - j0) * 1440 < 1.5, `${y}-${m}-${d}: ${((j - j0) * 1440).toFixed(1)} min`);
  }
});
