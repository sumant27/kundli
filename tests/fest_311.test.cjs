// 3.1.1: vrat and tyohar dates against published lists. The rules are the ones of the panchang texts:
//   Holika Dahan and Raksha Bandhan keep away from Bhadra; Akshaya Tritiya needs three muhurtas after sunrise; Karwa Chauth has a day even
//   when Chaturthi meets no moonrise; Dussehra looks at Shravana nakshatra; an Ekadashi fast is broken in Dwadashi.
// New Delhi 2026: 79 dates of the list of drikpanchang.com, every Ekadashi among them. 2027: lists for New Delhi / India, and for Lancaster, California (another
// latitude, another time zone, summer time). 2018 to 2025: the days these festivals were kept in India.
// Run: node --test tests/fest_311.test.cjs
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const cut = (a, b) => { const i = html.indexOf(a), j = html.indexOf(b, i); assert.ok(i >= 0 && j > i, 'not found in index.html: ' + a.slice(0, 50)); return html.slice(i, j); };
const A = new Function(cut('const Astro = (() => {', "if (typeof module !== 'undefined') module.exports = Astro;") + '; return Astro;')();
const pad = n => String(n).padStart(2, '0');
const { festivalsIn } = new Function('A', 'UI', 'FB', 'ui', 'pad', cut('// ---------- 2.2.0: vrat and tyohar', '// ---------- 2.2.0: password-protected backup files') + '\nreturn { festivalsIn };')(A, { en: {}, hn: {}, hi: {} }, {}, 'en', pad);
const byKey = all => { const o = {}; for (const [d, xs] of Object.entries(all)) for (const x of xs) { const k = x[0] === 'eka' ? 'eka:' + x[1] : x[0]; (o[k] = o[k] || []).push(d); } return o; };
const DELHI = { lat: 28.61, lon: 77.21, tz: 5.5 }, days = y => (y % 4 === 0 ? 366 : 365);
const delhi = y => byKey(festivalsIn(y, 1, 1, days(y), DELHI, () => 5.5));
const check = (got, y, want) => { const bad = want.trim().split(/\s*,\s*/).map(z => z.match(/^(.+) (\d\d-\d\d)$/).slice(1)).filter(([k, d]) => !(got[k] || []).includes(`${y}-${d}`)).map(([k, d]) => `${k}: published ${y}-${d}, here ${(got[k] || ['no day']).join(' ')}`); assert.deepStrictEqual(bad, [], bad.join('; ')); };

test('New Delhi 2026: the published list, every Ekadashi too', () => check(delhi(2026), 2026, `
  lohri 01-13, makar 01-14, eka:Shattila 01-14, vasant 01-23, eka:Jaya 01-29, eka:Vijaya 02-13, shivratri 02-15, eka:Amalaki 02-27, holika 03-03, holi 03-04, sheetala 03-11, eka:Papmochani 03-15,
  chaitraNav 03-19, ramNavami 03-26, eka:Kamada 03-29, hanuman 04-02, eka:Varuthini 04-13, mesha 04-14, akshaya 04-19, parashuram 04-19, eka:Mohini 04-27, narasimha 04-30, buddha 05-01, eka:Apara 05-13,
  vatSavitri 05-16, shaniJ 05-16, gangaD 05-25, eka:Padmini 05-27, eka:Parama 06-11, eka:Nirjala 06-25, vatPurnima 06-29, eka:Yogini 07-10, rathYatra 07-16, eka:Devshayani 07-25, guruPurnima 07-29,
  eka:Kamika 08-09, hariyali 08-15, nagPanchami 08-17, eka:Shravana Putrada 08-23, onam 08-26, varalakshmi 08-28, rakhi 08-28, kajari 08-31, janmashtami 09-04, eka:Aja 09-07, hartalika 09-14, ganesh 09-14,
  rishi 09-15, radha 09-19, eka:Parivartini 09-22, anant 09-25, pitru 09-27, eka:Indira 10-06, sarvaPitru 10-10, sharadNav 10-11, durgaAshtami 10-19, mahaNavami 10-19, dussehra 10-20, eka:Papankusha 10-22,
  sharadPurnima 10-25, karwa 10-29, ahoi 11-01, eka:Rama 11-05, dhanteras 11-06, narak 11-08, diwali 11-08, govardhan 11-10, bhaiDooj 11-11, chhath 11-15, devUthani 11-20, eka:Devutthana 11-20, tulsi 11-21,
  kartikPurnima 11-24, bhairav 12-01, eka:Utpanna 12-04, vivahP 12-14, gita 12-20, eka:Mokshada 12-20, datta 12-23`));

test('India 2027', () => check(delhi(2027), 2027, `
  lohri 01-14, makar 01-15, holi 03-22, chaitraNav 04-07, ramNavami 04-15, hanuman 04-20, akshaya 05-09, narasimha 05-18, buddha 05-20, vatSavitri 06-04, shaniJ 06-04, gangaD 06-13, vatPurnima 06-18, rathYatra 07-05,
  guruPurnima 07-18, hariyali 08-04, nagPanchami 08-06, varalakshmi 08-13, rakhi 08-17, hartalika 09-03, ganesh 09-04, rishi 09-04, radha 09-08, onam 09-12, sharadNav 09-30, durgaAshtami 10-07, mahaNavami 10-08,
  dussehra 10-09, sharadPurnima 10-15, karwa 10-18, narak 10-28, diwali 10-29, govardhan 10-30, bhaiDooj 10-31, chhath 11-04, devUthani 11-10, tulsi 11-11, bhairav 11-20, vivahP 12-03`));

test('Lancaster, California 2027: another place, another zone, summer time', () => {
  const sun = (m, n) => { let c = 0; for (let d = 1; ; d++) if (new Date(Date.UTC(2027, m - 1, d)).getUTCDay() === 0 && ++c === n) return d; };
  const a = 300 + sun(3, 2), b = 1100 + sun(11, 1), off = (y, m, d) => (m * 100 + d >= a && m * 100 + d < b ? -7 : -8);
  check(byKey(festivalsIn(2027, 1, 1, 365, { lat: 34.6981, lon: -118.1366, tz: -8 }, off)), 2027, `
  makar 01-14, vasant 02-11, shivratri 03-05, holika 03-21, sheetala 03-29, mesha 04-14, ramNavami 04-14, hanuman 04-20, parashuram 05-08, akshaya 05-08, narasimha 05-18, vatSavitri 06-04, gangaD 06-13, vatPurnima 06-17,
  rathYatra 07-05, guruPurnima 07-18, hariyali 08-04, nagPanchami 08-06, rakhi 08-16, kajari 08-19, janmashtami 08-24, hartalika 09-02, ganesh 09-03, radha 09-07, pitru 09-16, sarvaPitru 09-29, dussehra 10-09,
  sharadPurnima 10-14, karwa 10-18, dhanteras 10-26, diwali 10-28, bhaiDooj 10-30, chhath 11-03, devUthani 11-09, tulsi 11-10, kartikPurnima 11-13, bhairav 11-20, vivahP 12-02, gita 12-09, datta 12-12`);
});

test('the years where the simple rule of a tithi gives the wrong day', () => {
  check(delhi(2012), 2012, 'onam 08-29');                                                               // Shravana between two sunrises
  check(delhi(2013), 2013, 'onam 09-16');                                                               // Shravana twice in Simha: the later one
  check(delhi(2018), 2018, 'gangaD 05-24, onam 08-25');                                                 // Jyeshtha twice: the adhik month
  check(delhi(2019), 2019, 'holi 03-21, akshaya 05-07, rakhi 08-15, ganesh 09-02, dussehra 10-08, karwa 10-17, diwali 10-27, chhath 11-02');      // Shravana on the second day
  check(delhi(2020), 2020, 'holi 03-10, ramNavami 04-02, akshaya 04-26, rakhi 08-03, janmashtami 08-11, ganesh 08-22, dussehra 10-25, karwa 11-04, diwali 11-14, chhath 11-20');
  check(delhi(2021), 2021, 'holika 03-28, holi 03-29, ramNavami 04-21, akshaya 05-14, rakhi 08-22, janmashtami 08-30, ganesh 09-10, dussehra 10-15, karwa 10-24, diwali 11-04, chhath 11-10');
  check(delhi(2022), 2022, 'vasant 02-05, shivratri 03-01, holika 03-17, holi 03-18, akshaya 05-03, nagPanchami 08-02, rakhi 08-11, hartalika 08-30, dussehra 10-05, sharadPurnima 10-09, karwa 10-13, diwali 10-24, govardhan 10-26, chhath 10-30');
  check(delhi(2023), 2023, 'eka:Amalaki 03-03, holika 03-07, holi 03-08, akshaya 04-22, nagPanchami 08-21, varalakshmi 08-25, onam 08-29, rakhi 08-30, ganesh 09-19, dussehra 10-24, karwa 11-01, diwali 11-12, chhath 11-19, eka:Utpanna 12-08, eka:Mokshada 12-22');
  check(delhi(2024), 2024, 'shivratri 03-08, holika 03-24, holi 03-25, sheetala 04-02, akshaya 05-10, vatSavitri 06-06, rakhi 08-19, janmashtami 08-26, onam 09-15, eka:Indira 09-28, dussehra 10-12, eka:Papankusha 10-13, karwa 10-20, eka:Rama 10-28, chhath 11-07, tulsi 11-13, bhairav 11-22');
  check(delhi(2025), 2025, 'holika 03-13, holi 03-14, akshaya 04-30, narasimha 05-11, vatSavitri 05-26, shaniJ 05-27, rakhi 08-09, radha 08-31, onam 09-05, dussehra 10-02, karwa 10-10, diwali 10-20, chhath 10-27, eka:Devutthana 11-01, devUthani 11-01, tulsi 11-02, bhairav 11-12, datta 12-04');
});

test('Janmashtami of the Vaishnavas, the public holiday in India: the next day when Ashtami begins after sunrise, else no second day', () => {
  for (const [y, d] of [[2020, '08-12'], [2022, '08-19'], [2023, '09-07'], [2025, '08-16'], [2027, '08-25']]) assert.deepStrictEqual(delhi(y).janmV, [`${y}-${d}`]);
  for (const y of [2021, 2024, 2026]) assert.strictEqual(delhi(y).janmV, undefined, String(y));
});

test('three hundred years without a hole: each festival once a lunar year, Holi the day after the fire', () => {
  const once = ['holika', 'holi', 'akshaya', 'rakhi', 'janmashtami', 'dussehra', 'karwa', 'diwali', 'chhath', 'devUthani', 'radha', 'onam', 'varalakshmi', 'gangaD', 'vatSavitri'], bad = [];
  for (let y = 1900; y < 2200; y += +(process.env.STEP || 7)) {
    const g = delhi(y); for (const k of once) { const n = (g[k] || []).length; if (n !== 1) bad.push(`${y} ${k}: ${n}`); }
    const f = Date.parse(g.holika[0]), h = Date.parse(g.holi[0]); if (h - f !== 864e5) bad.push(`${y}: fire ${g.holika[0]}, Holi ${g.holi[0]}`);
  }
  assert.deepStrictEqual(bad, [], bad.slice(0, 40).join('; '));
});
