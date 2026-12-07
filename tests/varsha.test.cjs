// Varshphal for every year of life (0 to 119): the year starts at the exact solar return, and the Muntha
// moves one sign a year from the birth lagna. Run with: node --test tests/
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const cut = (a, b) => { const i = html.indexOf(a); assert.ok(i >= 0, 'missing ' + a); const j = html.indexOf(b, i); assert.ok(j > i, 'missing end ' + b); return html.slice(i, j); };
const A = new Function(cut('const Astro = (() => {', "if (typeof module !== 'undefined') module.exports = Astro;") + '; return Astro;')();
const births = [[1985, 3, 14, 6, 20, 26.91, 75.79, 5.5], [1947, 8, 15, 0, 5, 28.61, 77.21, 5.5], [2000, 1, 1, 6, 0, -33.87, 151.21, 11], [1962, 6, 21, 12, 0, 51.51, -0.13, 1]];
test('solar return: the Sun is back at its birth longitude within 0.1 arc-second, for ages 0 to 119', () => {
  for (const [y, m, d, hh, mm, lat, lon, tz] of births) {
    const c = A.makeChart({ y, m, d, hh, mm, ss: 0, tz, lat, lon, nodeMode: 'mean', ayan: 'lahiri', rise: 'visible' });
    let last = c.jd - 1;
    for (let age = 0; age < 120; age++) {
      const v = A.varshphal(c, age), p = A.positions(v.jd, 'mean'), diff = Math.abs(((p.sid.Sun - c.sid.Sun + 540) % 360) - 180) * 3600;
      assert.ok(diff < 0.1, `${y} age ${age}: ${diff.toFixed(3)}"`);
      assert.ok(v.jd > last && Math.abs(v.jd - c.jd - age * 365.2564) < 2, `${y} age ${age}: one sidereal year apart`);
      assert.equal(v.muntha, (c.lagna + age) % 12, `${y} age ${age}: muntha`);
      assert.ok(v.varshaLagna >= 0 && v.varshaLagna < 12 && v.officeBearers.munthaLord === A.SIGN_LORD[v.muntha]);
      last = v.jd;
    }
  }
});
