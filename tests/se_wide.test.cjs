// 3.1.1: what the app works out beyond the places of the planets, against Swiss Ephemeris (tests/se-wide-reference.json, made by
// tools/audit/se_wide_ref.py): five ayanamsas, KP cusps, lords and houses, the houses after Sripati, the moment, lagna and planets of a varshphal, rising, setting,
// transit, altitude, azimuth, brightness, the ends of tithi, karana, nakshatra, yoga and Moon sign, eclipses as seen from a place, all lunar
// eclipses from 1900 to 2099, every sign change of Saturn, Jupiter, the mean and the true node from 1850 to 2149, passings over a point.
// The same comparison with 4,000 births and days is in REFERENCE.md.
const test = require('node:test'), assert = require('node:assert'), compare = require('../tools/audit/se_wide_compare.cjs');
test('29,000 values against Swiss Ephemeris, each kind within its limit', t => {
  const R = compare(); let n = 0;
  for (const s of R) { n += s.n; if (s.lim) t.diagnostic(`${s.k}: ${s.n} compared, largest ${s.max.toFixed(3)}, allowed ${s.lim}`); }
  assert.deepStrictEqual(R.filter(s => s.bad.length).map(s => [s.k, s.bad.slice(0, 3)]), []);
  assert.ok(R.length >= 39 && n > 29000, `${R.length} kinds, ${n} values`);
});
