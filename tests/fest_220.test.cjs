// 2.2.0: vrat and tyohar dates in the month calendar. Each festival is placed by the tithi at its own time of day
// (sunrise, midday, evening, midnight or moonrise) at the kundli's place, the way panchangs do it.
// Checked against the dates published for New Delhi in 2026 (20 festivals), plus the 2025 Navratri end, where Ashtami
// and Navami fall on different days. Run: node --test tests/fest_220.test.cjs
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const cut = (a, b) => { const i = html.indexOf(a), j = html.indexOf(b, i); assert.ok(i >= 0 && j > i, 'not found in index.html: ' + a.slice(0, 50)); return html.slice(i, j); };
const A = new Function(cut('const Astro = (() => {', "if (typeof module !== 'undefined') module.exports = Astro;") + '; return Astro;')();
const src = cut('// ---------- 2.2.0: vrat and tyohar', '// ---------- 2.2.0: password-protected backup files');
const pad = n => String(n).padStart(2, '0');
const { festivalsIn, festName, f22 } = new Function('A', 'UI', 'FB', 'ui', 'pad', src + '\nreturn { festivalsIn, festName, f22 };')(A, { en: {}, hn: {}, hi: {} }, {}, 'en', pad);
const DELHI = { lat: 28.61, lon: 77.21, tz: 5.5 };
const byKey = (all) => { const o = {}; for (const [d, xs] of Object.entries(all)) for (const x of xs) (o[x[0] === 'eka' ? 'eka:' + x[1] : x[0]] = o[x[0] === 'eka' ? 'eka:' + x[1] : x[0]] || []).push(d); return o; };

test('2026 festival dates for New Delhi agree with the published dates', () => {
  const got = byKey(festivalsIn(2026, 1, 1, 365, DELHI, () => 5.5));
  const want = { makar: '2026-01-14', shivratri: '2026-02-15', holika: '2026-03-03', holi: '2026-03-04', chaitraNav: '2026-03-19', ramNavami: '2026-03-26', hanuman: '2026-04-02', guruPurnima: '2026-07-29', ganesh: '2026-09-14', hartalika: '2026-09-14', 'eka:Aja': '2026-09-07', sharadNav: '2026-10-11', durgaAshtami: '2026-10-19', mahaNavami: '2026-10-19', dussehra: '2026-10-20', 'eka:Papankusha': '2026-10-22', sharadPurnima: '2026-10-25', karwa: '2026-10-29', narak: '2026-11-08', diwali: '2026-11-08' };
  const diff = Object.entries(want).filter(([k, d]) => !(got[k] || []).includes(d)).map(([k, d]) => `${k}: want ${d}, got ${(got[k] || []).join(',')}`);
  assert.deepStrictEqual(diff, [], diff.join('; '));
});

test('2025 Navratri end: Durga Ashtami, Maha Navami (midday tithi) and Dussehra on their own days', () => {
  const got = byKey(festivalsIn(2025, 9, 15, 40, DELHI, () => 5.5));
  assert.ok((got.durgaAshtami || []).includes('2025-09-30'), 'Ashtami ' + got.durgaAshtami);
  assert.ok((got.mahaNavami || []).includes('2025-10-01'), 'Navami ' + got.mahaNavami);
  assert.ok((got.dussehra || []).includes('2025-10-02'), 'Dussehra ' + got.dussehra);
});

test('every month has its Ekadashis, Pradosh and Sankashti, and names come out in each language', () => {
  const got = festivalsIn(2026, 1, 1, 365, DELHI, () => 5.5), all = Object.values(got).flat();
  const eka = all.filter(x => x[0] === 'eka').length, pr = all.filter(x => x[0] === 'pradosh').length, sk = all.filter(x => x[0] === 'sankashti').length;
  assert.ok(eka >= 24 && eka <= 26, 'Ekadashis in a year: ' + eka);
  assert.ok(pr >= 23 && pr <= 26, 'Pradosh in a year: ' + pr);
  assert.ok(sk >= 12 && sk <= 13, 'Sankashti in a year: ' + sk);
  const adhik = festivalsIn(2026, 5, 17, 30, DELHI, () => 5.5), inAdhik = Object.values(adhik).flat().map(x => x[0]);
  assert.ok(inAdhik.includes('sankashti') && inAdhik.filter(x => x === 'pradosh').length === 2 && inAdhik.includes('masikShiv'), 'monthly vrats in Adhik Jyeshtha 2026: ' + inAdhik.join(','));
  assert.strictEqual(festName(['eka', 'Mokshada'], { ekadashi: 'एकादशी', fest: {} }, 'hi'), 'मोक्षदा एकादशी');
  assert.strictEqual(festName(['eka', 'Mokshada'], { ekadashi: 'ایکادشی', fest: {} }, 'ur'), 'موکشدا ایکادشی');
  assert.strictEqual(festName(['eka', 'Mokshada'], { ekadashi: 'Ekadashi', fest: {} }, 'en'), 'Mokshada Ekadashi');
});
