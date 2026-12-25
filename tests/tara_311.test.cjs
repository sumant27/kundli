// 3.1.1: Jupiter and Venus hidden near the Sun ("tara asta"), as the days for a wedding or a new house count it: from the last evening or morning on which
// the planet can be seen to the first one, at the place asked for. The published dates are those that Drik Panchang gives for these cities.
// Run: node --test tests/tara_311.test.cjs
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const cut = (a, b) => { const i = html.indexOf(a), j = html.indexOf(b, i); assert.ok(i >= 0 && j > i, 'missing ' + a); return html.slice(i, j); };
const A = new Function(cut('const Astro = (() => {', "if (typeof module !== 'undefined') module.exports = Astro;") + '; return Astro;')();
const taraAst31 = new Function('A', 'instantOff', cut('const TARA31 = {', 'const mhHid31 =') + '; return taraAst31;')(A, inp => inp.tz);
A.setAyanamsa('lahiri');
const C = { Delhi: [28.6358, 77.2245, 5.5], London: [51.5085, -0.1257, 0], Dubai: [25.0772, 55.3093, 4], Jeddah: [21.4901, 39.1862, 3], Auckland: [-36.8485, 174.7635, 13], Sydney: [-33.8688, 151.2093, 10] };
const PUB = [ // planet, place, beginning, end (local clock; London in winter time)
  ['Venus', 'Delhi', '2025-12-11 06:35', '2026-02-01 18:27'], ['Venus', 'Delhi', '2026-10-12 18:19', '2026-10-29 06:00'], ['Venus', 'Delhi', '2027-07-21 05:08', '2027-09-09 19:00'],
  ['Venus', 'London', '2025-12-05 07:07', '2026-02-08 17:41'], ['Venus', 'London', '2026-09-16 18:44', '2026-10-31 06:08'], ['Venus', 'Dubai', '2025-12-12 06:28', '2026-02-01 18:30'], ['Venus', 'Dubai', '2026-10-13 18:18', '2026-10-28 05:59'],
  ['Venus', 'Jeddah', '2025-12-12 06:25', '2026-01-31 18:37'], ['Venus', 'Jeddah', '2026-10-14 18:23', '2026-10-28 05:58'], ['Venus', 'Auckland', '2025-11-19 05:29', '2026-02-12 20:51'], ['Venus', 'Auckland', '2026-10-22 20:08', '2026-10-25 05:54'],
  ['Jupiter', 'Delhi', '2026-07-15 19:59', '2026-08-12 05:03'], ['Jupiter', 'Sydney', '2026-07-18 17:43', '2026-08-20 05:45'], ['Jupiter', 'London', '2026-07-01 21:28', '2026-08-14 03:38'], ['Jupiter', 'Delhi', '2027-08-17', '2027-09-13']];
const jd = (s, tz) => { const [d, h] = s.split(' '), [y, m, e] = d.split('-').map(Number), [a, b] = (h || '12:00').split(':').map(Number); return A.localToJd(y, m, e, a, b, 0, tz); };

test('thirty published dates in six cities are met, to the day and to two minutes', () => {
  let worst = 0;
  for (const [p, n, s, e] of PUB) {
    const [lat, lon, tz] = C[n], a = jd(s, tz), b = jd(e, tz), L = taraAst31(p, a + 2, b - 2 > a + 2 ? b - 2 : a + 2.5, { lat, lon, tz }); assert.equal(L.length, 1, `${p} ${n} ${s}: ${L.length} stretches`);
    const day = j => { const l = A.jdToLocal(j, tz); return `${l.y}-${String(l.m).padStart(2, '0')}-${String(l.d).padStart(2, '0')}`; };
    assert.equal(day(L[0].a), s.slice(0, 10), `${p} ${n}: begins`); assert.equal(day(L[0].b), e.slice(0, 10), `${p} ${n}: ends`);
    if (s.length > 10) worst = Math.max(worst, Math.abs(L[0].a - a) * 1440, Math.abs(L[0].b - b) * 1440);
  }
  assert.ok(worst < 2.1, `${worst.toFixed(1)} minutes`);
});
test('every year from 1990 to 2050 has its stretches, none of them endless, at places from the equator to 60 degrees', () => {
  for (const lat of [0.5, 28.6, -35, 60]) for (const p of ['Jupiter', 'Venus']) {
    const j0 = A.localToJd(1990, 1, 1, 0, 0, 0, 0), j1 = A.localToJd(2050, 1, 1, 0, 0, 0, 0), L = taraAst31(p, j0, j1, { lat, lon: 77, tz: 5.5 }).sort((x, y) => x.a - y.a), len = L.map(w => w.b - w.a), n = p === 'Jupiter' ? 54 : lat === 60 ? 32 : 64;
    assert.ok(L.length >= n && L.length <= (p === 'Jupiter' ? 56 : 76), `${p} at ${lat}: ${L.length} stretches`); assert.ok(Math.max(...len) < 130 && Math.min(...len) > 0, `${p} at ${lat}: ${Math.min(...len).toFixed(1)} to ${Math.max(...len).toFixed(1)} days`);
    for (let i = 1; i < L.length; i++) assert.ok(L[i].a > L[i - 1].b, `${p} at ${lat}: two stretches run into each other`);
  }
});
