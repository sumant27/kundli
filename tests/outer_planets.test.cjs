// Uranus, Neptune and Pluto (2.2.0) against a Swiss Ephemeris run (tools/audit/se_outer.py, swetest with sepl_18.se1):
// 400 moments 1900-2100 and 100 in 1800-1900. Run: node --test tests/outer_planets.test.cjs
const test = require('node:test'), assert = require('node:assert');
const fs = require('fs'), path = require('path');
// the engine: astro.js when it is given (ASTRO) or next to the repo, otherwise the one inside the released index.html
const A = (() => {
  const f = process.env.ASTRO || path.join(__dirname, '..', 'astro.js');
  if (fs.existsSync(f)) return require(f);
  const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8'), a = html.indexOf('const Astro = (() => {'), b = html.indexOf("if (typeof module !== 'undefined') module.exports = Astro;", a);
  assert.ok(a >= 0 && b > a, 'engine not found in index.html');
  return new Function(html.slice(a, b) + '; return Astro;')();
})();
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'se-outer-reference.json'), 'utf8'));
const arc = (a, b) => Math.abs(((a - b + 540) % 360) - 180) * 3600;
function worst(sel, key) {
  const w = { Uranus: 0, Neptune: 0, Pluto: 0 }, sp = { Uranus: 0, Neptune: 0, Pluto: 0 };
  for (const c of ref.cases.filter(sel)) {
    A.makeChart({ y: 2000, m: 1, d: 1, hh: 12, mm: 0, tz: 0, lat: 0, lon: 0 }); // Lahiri, the default
    const o = A.outerPlanets(c.jdUT, 0);
    for (const p of A.OUTER) {
      if (!o[p]) continue;
      // the Swiss Ephemeris tropical value is apparent (true equinox): the app adds nutation for its Western chart the same way
      w[p] = Math.max(w[p], arc(key === 'trop' ? o[p].trop + A.nutLon(A.tt(c.jdUT)) : o[p].lon, c[key][p]));
      sp[p] = Math.max(sp[p], Math.abs(o[p].speed - c.speed[p]) * 3600);
    }
  }
  return { w, sp };
}
const modern = c => c.jdUT >= 2415020.5, older = c => c.jdUT < 2415020.5;
test('1900-2100: sidereal (Lahiri) longitude within 3" (Pluto 4") of the Swiss Ephemeris, speed within 5"/day', () => {
  const { w, sp } = worst(modern, 'sid');
  console.log('sidereal 1900-2100, worst arcsec:', JSON.stringify(Object.fromEntries(Object.entries(w).map(([k, v]) => [k, +v.toFixed(2)]))), 'speed "/day:', JSON.stringify(Object.fromEntries(Object.entries(sp).map(([k, v]) => [k, +v.toFixed(2)]))));
  // VSOP87 and Meeus's Pluto were fitted to DE200; the Swiss Ephemeris files follow a later JPL ephemeris, hence 2-4".
  // Near a conjunction with the Sun the Swiss Ephemeris speed also carries the Sun's light bending (up to 4.4"/day here)
  for (const p of A.OUTER) { assert.ok(w[p] < (p === 'Pluto' ? 4 : 3), `${p} ${w[p].toFixed(2)}"`); assert.ok(sp[p] < 5, `${p} speed ${sp[p].toFixed(2)}"/day`); }
});
test('1900-2100: tropical (apparent) longitude within 3" (Pluto 4")', () => {
  const { w } = worst(modern, 'trop');
  console.log('tropical 1900-2100, worst arcsec:', JSON.stringify(Object.fromEntries(Object.entries(w).map(([k, v]) => [k, +v.toFixed(2)]))));
  for (const p of A.OUTER) assert.ok(w[p] < (p === 'Pluto' ? 4 : 3), `${p} ${w[p].toFixed(2)}"`);
});
test('1800-1900: Uranus and Neptune within 3"; Pluto left out before 1885', () => {
  const { w } = worst(older, 'sid');
  assert.strictEqual(A.outerPlanets(2400000.5, 0).Pluto, null);
  console.log('sidereal 1800-1900, worst arcsec:', JSON.stringify(Object.fromEntries(Object.entries(w).map(([k, v]) => [k, +v.toFixed(2)]))));
  for (const p of ['Uranus', 'Neptune']) assert.ok(w[p] < 3, `${p} ${w[p].toFixed(2)}"`);
});
test('retrograde flags agree with the Swiss Ephemeris speed sign (stations aside)', () => {
  let bad = 0, n = 0;
  for (const c of ref.cases.filter(modern)) {
    const o = A.outerPlanets(c.jdUT, 0);
    for (const p of A.OUTER) { if (!o[p] || Math.abs(c.speed[p]) < 2e-4) continue; n++; if (o[p].retro !== (c.speed[p] < 0)) bad++; }
  }
  console.log(`retrograde: ${bad} of ${n} differ`);
  assert.strictEqual(bad, 0);
});
