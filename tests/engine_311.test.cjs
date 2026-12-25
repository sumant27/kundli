// 3.1.1: the search for the sign changes of Jupiter and Saturn (transits, Sade Sati, the good and hard times of a life) takes a short way: far from the
// edge of a sign only the largest terms of the planet's series are added up, and days on which the planet cannot have reached the edge are not worked
// out at all. That made the start of the app some 40 percent quicker on a phone. The answers must stay the same, to the last bit:
//  - the long way (every sample with the full test, every moment by halving) is written out here and gives the same list for random lives
//  - what the short sum leaves out never comes near the 0.3 degrees that the search allows for
//  - no day is faster than the speed that the search counts on
// Run with: node --test tests/engine_311.test.cjs   (N=100 for more lives)
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const cut = (a, b) => { const i = html.indexOf(a), j = html.indexOf(b, i); assert.ok(i >= 0 && j > i, 'not found in index.html: ' + a.slice(0, 50)); return html.slice(i, j); };
const A = new Function(cut('const Astro = (() => {', "if (typeof module !== 'undefined') module.exports = Astro;") + '; return Astro;')();
let s = 311; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, dif = (a, b) => Math.abs((a - b + 540) % 360 - 180);
const longWay = (body, jd0, jd1, step, node) => {
  const f = jd => A.sgn(A.bodySid(body, jd, node, true)), full = jd => A.sgn(A.bodySid(body, jd, node)), out = []; let prev = f(jd0), last = jd0;
  for (let jd = (Math.floor(jd0 / step) + 1) * step; jd <= jd1; jd += step) {
    const cur = f(jd), from = last; last = jd; if (cur === prev) continue;
    let a = from, b = jd; while (b - a > 0.5) { const m = (a + b) / 2; if (f(m) === prev) a = m; else b = m; }
    if (full(a - 1.5) === prev && full(b + 1.5) === cur) { a -= 1.5; b += 1.5; }
    if (full(a) === prev && full(b) === cur) while (b - a > 0.0007) { const m = (a + b) / 2; if (full(m) === prev) a = m; else b = m; }
    out.push({ jd: b, from: prev, to: cur }); prev = cur;
  }
  return out;
};

test('the sign changes of whole lives: the short way and the long way give the same list', () => {
  let n = 0; const N = +process.env.N || 14;
  for (let i = 0; i < N; i++) for (const [body, step] of [['Saturn', 6], ['Jupiter', 3], ['Jupiter', 4]]) {
    A.setAyanamsa(['lahiri', 'raman', 'kp'][i % 3]); const jd0 = 2415021 + rnd() * 73049, jd1 = jd0 + 121 * 365.2422;
    const x = A.ingresses(body, jd0, jd1, step, 'mean'), y = longWay(body, jd0, jd1, step, 'mean'); n += y.length; assert.deepStrictEqual(x, y, `${body} from ${jd0}`);
  }
  A.setAyanamsa('lahiri'); assert.ok(n > 100 * N, String(n));
});

test('the short sum is never 0.3 degrees off, and no day is faster than the search counts on', () => {
  for (const [body, vmax] of [['Jupiter', 0.25], ['Saturn', 0.14]]) { let e = 0, v = 0; for (let jd = 2371190; jd < 2531900; jd += 41.7) { const q = A.bodySid(body, jd, 'mean', true); e = Math.max(e, dif(A.bodySid(body, jd, 'mean', 3e-4), q)); v = Math.max(v, dif(A.bodySid(body, jd + 1, 'mean', true), q)); } assert.ok(e < 0.1 && v < vmax - 0.005, `${body}: ${e.toFixed(3)} degrees, ${v.toFixed(4)} a day`); }
});
