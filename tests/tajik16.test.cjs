// 2.2.0: the sixteen Tajik yogas. Each is checked on a year chart built to have it (and against cases that must not),
// then 3,000 real year charts are checked for the rules that tie them together. Run: node tests/tajik16.test.cjs
const fs = require('fs'), path = require('path'), assert = require('assert');
const ROOT = process.env.KUNDLI_SRC || path.join(__dirname, '..', 'app-src');
// the engine: astro.js when it is given (ASTRO) or next to the repo, otherwise the one inside the released index.html
const A = (() => {
  const f = process.env.ASTRO || path.join(__dirname, '..', 'astro.js');
  if (fs.existsSync(f)) return require(f);
  const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8'), a = html.indexOf('const Astro = (() => {'), b = html.indexOf("if (typeof module !== 'undefined') module.exports = Astro;", a);
  assert.ok(a >= 0 && b > a, 'engine not found in index.html');
  return new Function(html.slice(a, b) + '; return Astro;')();
})();
const src = (() => {
  if (fs.existsSync(path.join(ROOT, 'varsha.js'))) return ['varsha.js', 'tajik22.js'].map(f => fs.readFileSync(path.join(ROOT, f), 'utf8')).join('\n');
  const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
  const part = (from, to) => { const a = html.indexOf(from), b = html.indexOf(to, a); assert.ok(a >= 0 && b > a, 'module not found in index.html: ' + from.slice(0, 40)); return html.slice(a, b); };
  return part('// ---------- Varshphal reading:', '// ---------- Dasha phal engine:') + '\n' + part('// ---------- 2.2.0: all sixteen Tajik yogas', '// ---------- 2.2.0: the new parts in the Word and HTML reports');
})();
const UI = { en: {}, hn: {}, hi: {} };
const mod = new Function('A', 'UI', 'FB', 'ui', 'esc', '$', 't', 'chart', 'varsha', src + '\nreturn { tajik16, TJ16_KEYS, TJ16 };')(A, UI, {}, 'en', s => s, () => null, k => k, null, null);
const { tajik16, TJ16_KEYS, TJ16 } = mod;
const SPD = { Sun: 0.98, Moon: 13.2, Mars: 0.6, Mercury: 1.4, Jupiter: 0.12, Venus: 1.2, Saturn: 0.05, Rahu: -0.05, Ketu: -0.05 };
function V(lagna, pos, motion = {}) {
  const positions = {}, m = { ...SPD, ...motion };
  const all = { Sun: [7, 1], Moon: [9, 2], Mars: [11, 3], Mercury: [1, 26], Jupiter: [3, 27], Venus: [5, 28], Saturn: [8, 29], Rahu: [0, 8], Ketu: [6, 8], ...pos };
  for (const [p, [s, d]] of Object.entries(all)) positions[p] = { sign: s, deg: d, lon: s * 30 + d, house: (s - lagna + 12) % 12 + 1 };
  return { varshaLagna: lagna, positions, motion: m, officeBearers: {}, munthaLord: 'Sun' };
}
const has = (v, key, ps) => tajik16(v).some(y => y.key === key && (!ps || ps.every(p => y.ps.includes(p) || y.via === p)));
let n = 0; const ok = (c, msg) => { assert.ok(c, msg); n++; };
// 1, 2: house groups
ok(has(V(0, { Sun: [0, 1], Moon: [1, 2], Mars: [3, 3], Mercury: [4, 4], Jupiter: [6, 5], Venus: [7, 6], Saturn: [9, 7] }), 'ikkavala'), 'Ikkavala: all seven in 1, 2, 4, 5, 7, 8, 10, 11');
ok(!has(V(0, { Sun: [0, 1], Moon: [2, 2], Mars: [3, 3], Mercury: [4, 4], Jupiter: [6, 5], Venus: [7, 6], Saturn: [9, 7] }), 'ikkavala'), 'Ikkavala: one planet in the 3rd breaks it');
ok(has(V(0, { Sun: [2, 1], Moon: [5, 2], Mars: [8, 3], Mercury: [11, 4], Jupiter: [2, 5], Venus: [5, 6], Saturn: [8, 7] }), 'induvara'), 'Induvara: all seven in 3, 6, 9, 12');
// 3, 4
ok(has(V(0, { Moon: [0, 10], Saturn: [4, 15] }), 'itthasala', ['Moon', 'Saturn']), 'Itthasala: Moon 10 Aries closing on Saturn 15 Leo (trine, 5 within 10.5)');
ok(has(V(0, { Moon: [0, 20], Saturn: [4, 15] }), 'ishrafa', ['Moon', 'Saturn']), 'Ishrafa: Moon 20 Aries past Saturn 15 Leo');
ok(!has(V(0, { Moon: [0, 10], Saturn: [5, 15] }), 'itthasala', ['Moon', 'Saturn']), 'no Itthasala six signs apart (no Tajik aspect)');
// 5, 6
ok(has(V(0, { Jupiter: [1, 20], Saturn: [2, 22], Moon: [5, 15] }), 'nakta', ['Jupiter', 'Saturn', 'Moon']), 'Nakta: Jupiter and Saturn not in aspect; the faster Moon with fewer degrees aspects both');
ok(!has(V(0, { Jupiter: [1, 20], Saturn: [2, 22], Moon: [5, 25] }), 'nakta', ['Jupiter', 'Saturn']), 'no Nakta when the carrier has more degrees');
ok(has(V(0, { Moon: [0, 10], Mercury: [1, 12], Saturn: [4, 18] }), 'yamaya', ['Moon', 'Mercury', 'Saturn']), 'Yamaya: Moon and Mercury not in aspect; the slower Saturn with more degrees aspects both');
// 7
ok(has(V(0, { Moon: [0, 10], Jupiter: [4, 15], Mars: [0, 14] }), 'manau', ['Moon', 'Jupiter', 'Mars']), 'Manau: Mars in the faster Moon\'s sign within its orb');
ok(!has(V(0, { Moon: [0, 10], Jupiter: [4, 15], Mars: [3, 12] }), 'manau', ['Moon', 'Jupiter']), 'no Manau from an aspect alone (Mars square the Moon)');
ok(!has(V(0, { Moon: [0, 10], Jupiter: [4, 15], Mars: [4, 25] }), 'manau', ['Moon', 'Jupiter']), 'no Manau on Moon-Jupiter when Mars is far from the Moon');
// 8 to 10
const pair = { Mercury: [2, 10], Jupiter: [6, 14] };
ok(has(V(0, { ...pair, Moon: [10, 8] }), 'kamboola', ['Mercury', 'Jupiter']), 'Kamboola: a Mercury-Jupiter Itthasala and the Moon closing on Jupiter');
ok(!has(V(0, { ...pair, Moon: [10, 8] }), 'khallasara', ['Mercury', 'Jupiter']), 'Kamboola excludes Khallasara');
ok(has(V(0, { ...pair, Moon: [7, 28.9] }), 'khallasara', ['Mercury', 'Jupiter']), 'Khallasara: the Moon makes no Itthasala');
ok(has(V(0, { ...pair, Moon: [8, 29.5], Saturn: [9, 3] }), 'gairikamboola', ['Mercury', 'Jupiter']), 'Gairi-kamboola: the Moon in the last degree; the next sign brings her to Saturn in its own sign');
ok(!has(V(0, { ...pair, Moon: [8, 29.5], Saturn: [9, 3] }), 'khallasara', ['Mercury', 'Jupiter']), 'Gairi-kamboola excludes Khallasara');
// 11, 12
ok(has(V(0, { Moon: [0, 10], Saturn: [4, 15] }, { Saturn: -0.03 }), 'radda', ['Moon', 'Saturn']), 'Radda: retrograde Saturn in the Itthasala');
ok(!has(V(0, { Moon: [0, 10], Saturn: [4, 15] }), 'radda', ['Moon', 'Saturn']), 'no Radda with both direct, not combust, not debilitated');
ok(has(V(0, { ...pair, Moon: [7, 28.9] }), 'duhphali', ['Mercury', 'Jupiter']), 'Duhphali-kuttha: the faster Mercury in its own Gemini, Jupiter in Libra not');
// 13
ok(has(V(0, { Mercury: [11, 10], Venus: [5, 14], Jupiter: [3, 16] }), 'dutthottha', ['Mercury', 'Venus', 'Jupiter']), 'Dutthottha-davira: Mercury and Venus both debilitated, Venus closing on exalted Jupiter');
ok(!has(V(0, { Mercury: [11, 10], Venus: [5, 14], Jupiter: [3, 27] }), 'dutthottha', ['Mercury', 'Venus']), 'no Dutthottha-davira without the strong helper');
// 14
ok(has(V(0, { Mars: [0, 29.4], Saturn: [9, 2] }), 'tambira', ['Mars', 'Saturn']), 'Tambira: Mars in the last degree of Aries; from Taurus it closes on Saturn in its own Capricorn');
ok(!has(V(0, { Mars: [0, 27], Saturn: [9, 2] }), 'tambira', ['Mars', 'Saturn']), 'no Tambira before the last degree');
// 15
ok(has(V(0, { Venus: [0, 5], Jupiter: [3, 16] }), 'kuttha', ['Venus', 'Jupiter']), 'Kuttha: Venus in the Lagna seen by exalted Jupiter from the 4th');
ok(!has(V(0, { Venus: [1, 5], Jupiter: [3, 16] }), 'kuttha', ['Venus', 'Jupiter']), 'no Kuttha with Venus out of the Lagna');
// 16
ok(has(V(4, { Mercury: [11, 10], Mars: [3, 13] }), 'durapha', ['Mercury', 'Mars']), 'Durapha: debilitated Mercury in the 8th closing on debilitated Mars in the 12th');
ok(!has(V(0, { Mercury: [11, 10], Mars: [3, 13] }), 'durapha', ['Mercury', 'Mars']), 'no Durapha when one of them is not in 6, 8 or 12');
ok(!has(V(0, { Mercury: [5, 10], Saturn: [11, 13] }), 'durapha', ['Mercury', 'Saturn']), 'no Durapha when the pair is not afflicted');
console.log(`ok   ${n} built charts: each yoga forms where it should and not where it should not`);

// real year charts
const rnd = (s => () => (s = (s * 1103515245 + 12345) % 2147483648) / 2147483648)(20261220);
const count = Object.fromEntries(TJ16_KEYS.map(k => [k, 0])); let charts = 0;
for (let i = 0; i < 300; i++) {
  const y = 1920 + Math.floor(rnd() * 90), m = 1 + Math.floor(rnd() * 12), d = 1 + Math.floor(rnd() * 28), hh = Math.floor(rnd() * 24), mm = Math.floor(rnd() * 60);
  const c = A.makeChart({ y, m, d, hh, mm, ss: 0, tz: 5.5, lat: 8 + rnd() * 26, lon: 69 + rnd() * 20, nodeMode: 'mean' });
  for (let k = 0; k < 10; k++) {
    const age = 1 + Math.floor(rnd() * 80), v = A.varshphal(c, age), ys = tajik16(v); charts++;
    const it = new Set(ys.filter(x => x.key === 'itthasala').map(x => x.ps.join('-')));
    for (const x of ys) {
      count[x.key]++;
      assert.ok(TJ16_KEYS.includes(x.key), 'known yoga');
      assert.ok(new Set([...x.ps, x.via].filter(Boolean)).size === [...x.ps, x.via].filter(Boolean).length, 'distinct planets');
      if (['radda', 'duhphali', 'dutthottha', 'durapha', 'manau', 'kamboola', 'gairikamboola', 'khallasara'].includes(x.key)) assert.ok(it.has(x.ps.join('-')), x.key + ' only on an Itthasala pair');
    }
    for (const p of it) assert.ok(ys.filter(x => ['kamboola', 'gairikamboola', 'khallasara'].includes(x.key) && x.ps.join('-') === p).length <= 1, 'at most one Moon yoga per pair');
    assert.ok(!(ys.some(x => x.key === 'ikkavala') && ys.some(x => x.key === 'induvara')), 'never both Ikkavala and Induvara');
  }
}
console.log(`ok   ${charts} real year charts: rules hold; how often each formed: ${TJ16_KEYS.map(k => k + ' ' + count[k]).join(', ')}`);
for (const l of ['en', 'hn', 'hi']) for (const part of ['n', 'r', 'm']) assert.deepStrictEqual(Object.keys(TJ16[l][part]).sort(), [...TJ16_KEYS].sort(), `${l}.${part} has every yoga`);
console.log('ok   names, rules and meanings in English, Hinglish and Hindi for all sixteen');
