// 3.1.1: the page of a day (tithi, nakshatra, yoga and karana with the time each ends, Moon, month, good and avoided times) against published days.
// P: New Delhi as printed by drikpanchang.com (its pages of these dates); K: the same limbs for New Delhi as printed by kundligpt.com, which cuts the seconds off.
// Drik's tithis end about a minute before those of Swiss Ephemeris and of this app; its moonrise and moonset are for the middle of the Moon without the bending
// of light by the air, 4 to 5 minutes later and earlier than the upper edge that the eye sees.
// Run: node --test tests/day_311.test.cjs
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const cut = (a, b) => { const i = html.indexOf(a), j = html.indexOf(b, i); assert.ok(i >= 0 && j > i, 'not found in index.html: ' + a.slice(0, 50)); return html.slice(i, j); };
const A = new Function(cut('const Astro = (() => {', "if (typeof module !== 'undefined') module.exports = Astro;") + '; return Astro;')();
const DELHI = [28.6358, 77.2245, 5.5], pad = n => String(n).padStart(2, '0');
const show = (j, tz) => { if (j == null) return 'none'; const l = A.jdToLocal(j + 1 / 2880, tz); return `${pad(l.d)} ${pad(l.hh)}:${pad(l.mm)}`; };
const jd = (y, m, d, s, tz, from) => { const [, dd, hh, mm] = s.match(/^(?:(\d\d) )?(\d\d):(\d\d)$/); let j = A.localToJd(y, m, d, +hh, +mm, 0, tz); if (dd && +dd !== d) j += 1; else if (!dd && from != null && j < from) j += 1; return j; };

const P = `
2026-12-24 | rise 07:11 | set 17:30 | moonrise 17:52 | moonset 07:22 | tithi 16 25 03:07 | nak 6 25 01:47 | vijaya 14:04-14:45 | nishita 23:54-25 00:48 | amrit 17:04-18:28 | rahu 13:38-14:56 | yama 07:11-08:28 | gulika 09:46-11:03 | dur 10:37-11:19 | month 10 2083
2026-12-29 | brahma 05:24-06:18 | abhijit 12:02-12:44 | vijaya 14:07-14:48 | amrit 09:32-11:05 | gulika 12:23-13:41 | dur 09:17-09:58 | dur 23:01-23:56 | varjya 22:53-30 00:28 | nak 11 15:43 | tithi 21 13:24 | karana 43 30 00:54 | bhadra 13:24-30 00:54
2026-12-30 | brahma 05:24-06:19 | abhijit none | vijaya 14:07-14:48 | rahu 12:24-13:41 | yama 08:31-09:48 | gulika 11:06-12:24 | dur 12:03-12:44 | varjya 31 00:13-31 01:52 | nak 12 15:36
2027-01-01 | rise 07:14 | set 17:35 | moonrise 02 02:28 | moonset 12:38 | tithi 24 13:09 | nak 14 17:29 | amrit 10:45-12:26 | nishita 23:57-02 00:52 | rahu 11:07-12:25 | yama 15:00-16:18 | gulika 08:32-09:49 | dur 09:18-10:00 | dur 12:45-13:27 | varjya 23:31-02 01:14 | month 10 2083
2027-01-02 | brahma 05:25-06:20 | abhijit 12:04-12:46 | vijaya 14:09-14:50 | amrit 09:51-11:34 | nishita 23:58-03 00:52 | rahu 09:50-11:07 | yama 13:43-15:01 | gulika 07:14-08:32 | nak 15 19:19
2027-01-03 | brahma 05:25-06:20 | abhijit 12:05-12:46 | rahu 16:19-17:37 | yama 12:26-13:43 | gulika 15:01-16:19 | dur 16:14-16:55 | varjya 04 02:03-04 03:49 | sign 7 15:00
2027-01-06 | rise 07:15 | set 17:39 | moonrise 07 07:00 | moonset 16:10 | brahma 05:26-06:20 | abhijit none | vijaya 14:11-14:52 | gulika 11:09-12:27 | dur 12:06-12:48 | varjya 12:07-13:55 | varjya 07 04:20-07 06:08 | karana 57 09:55 | bhadra 07:15-09:55 | nak 19 07 06:08 | month 10 2083
2027-01-07 | rise 07:15 | set 17:40 | moonrise none | moonset 17:05 | tithi 30 08 01:53 | amrit 08 03:47-08 05:36 | nishita 08 00:00-08 00:55 | rahu 13:45-15:03 | yama 07:15-08:33 | gulika 09:51-11:09 | dur 10:43-11:25 | dur 14:53-15:35 | varjya 16:57-18:46 | month 10 2083
2027-12-24 | rise 07:11 | set 17:30 | moonrise 25 04:57 | moonset 14:25 | rahu 11:03-12:21 | yama 14:55-16:13 | gulika 08:28-09:46 | dur 09:15-09:56 | varjya 25 05:00-25 06:39 | nak 16 25 00:50 | month 10 2084
2027-12-27 | rise 07:12 | set 17:32 | moonrise none | moonset 16:57 | brahma 05:23-06:17 | abhijit 12:01-12:43 | vijaya 14:05-14:47 | amrit 22:12-23:56 | nishita 23:55-28 00:50 | rahu 08:30-09:47 | yama 11:05-12:22 | gulika 13:40-14:57 | dur 12:43-13:24 | dur 14:47-15:28 | varjya 11:52-13:35 | varjya 28 03:23-28 05:06 | month 10 2084
2028-12-25 | rise 07:12 | set 17:31 | moonrise 12:43 | moonset 26 01:58 | tithi 9 18:53 | nak 27 22:51 | month 10 2085
2028-12-27 | rise 07:12 | set 17:32 | moonrise 13:54 | moonset 28 03:51 | dur 12:02-12:43 | gulika 11:05-12:22 | varjya 11:38-13:21 | karana 21 09:45 | karana 22 22:27 | bhadra 09:45-22:27 | nak 2 28 03:10 | month 10 2085`;
const K = `
2025-12-25 | tithi 5 13:43 | tithi 6 26 13:43 | karana 10 13:43 | karana 11 26 01:47 | nak 23 08:17 | nak 24 26 08:59 | rahu 13:38-14:56
2026-01-01 | tithi 13 22:22 | tithi 14 02 18:53 | nak 4 22:47
2026-12-22 | tithi 13 14:24 | tithi 14 23 10:47 | karana 26 14:24 | karana 27 23 00:38 | nak 3 10:45 | rahu 14:54-16:11
2026-12-25 | rise 07:11 | set 17:30 | tithi 17 23:26 | tithi 18 26 20:05 | karana 33 13:15 | karana 34 23:26 | karana 35 26 09:42 | nak 7 22:49 | rahu 11:03-12:21
2026-12-27 | tithi 19 17:13 | tithi 20 28 14:58 | karana 39 28 04:01 | nak 9 18:04 | nak 10 28 16:32 | rahu 16:14-17:32
2027-01-04 | tithi 27 18:16 | tithi 28 05 20:39`;

function compare(text, limb, other) {
  const bad = []; let n = 0;
  for (const line of text.trim().split('\n')) {
    const [date, ...items] = line.split(' | '), [y, m, d] = date.split('-').map(Number), L = A.dayLimbs(y, m, d, ...DELHI), tz = 5.5, J = s => jd(y, m, d, s, tz);
    const off = (j, s, tol, what) => { n++; if (j == null || Math.abs(j - J(s)) * 1440 > tol + 0.5) bad.push(`${date} ${what}: published ${s}, here ${show(j, tz)}`); };
    for (const it of items) {
      const [k, ...r] = it.split(' '), v = r.join(' ');
      if (k === 'rise' || k === 'set') off(L[k], v, 1, k);
      else if (k === 'moonrise' || k === 'moonset') { n++; const j = L[k]; if (v === 'none') { if (j != null) bad.push(`${date} ${k}: none published, here ${show(j, tz)}`); } else { const e = j == null ? 99 : (J(v) - j) * 1440 * (k === 'moonrise' ? 1 : -1); if (e < 3 || e > 6.5) bad.push(`${date} ${k}: published ${v}, here ${show(j, tz)}`); } }
      else if (k === 'month') { n++; const [mo, vs] = r.map(Number); if (L.month.purnimanta + 1 !== mo || L.month.vikram !== vs || L.month.shaka !== vs - 135) bad.push(`${date} month ${v}: ${JSON.stringify(L.month)}`); }
      else if (['tithi', 'nak', 'karana', 'sign'].includes(k)) { const i = +r[0] - 1, z = L[{ tithi: 'tithis', nak: 'naks', karana: 'karanas', sign: 'moonSigns' }[k]].find(x => x.i === i); off(z && z.end, r.slice(1).join(' '), limb, `${k} ${r[0]} ends`); }
      else if (v === 'none') { n++; if (L[k]) bad.push(`${date} ${k}: none published`); }
      else { const [a, b] = v.split('-'), all = [].concat(L[k]).filter(Boolean), z = all.sort((p, q) => Math.abs(p.start - J(a)) - Math.abs(q.start - J(a)))[0]; const tol = k === 'bhadra' ? limb : other; off(z && z.start, a, tol, k); off(z && z.end, b, tol, k + ' end'); }
    }
  }
  assert.deepStrictEqual(bad, []); return n;
}
test('twelve days of New Delhi as Drik Panchang prints them: every time within two minutes', t => { t.diagnostic(`${compare(P, 2, 1)} published values`); });
test('six more days: the ends of tithi, nakshatra and karana within two minutes', t => { t.diagnostic(`${compare(K, 2, 1)} published values`); });

test('two thousand random days and places: the limbs join without a gap and agree with sunrise', () => {
  let s = 311; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, bad = [], N = +process.env.N || 2000;
  const Z = [[28.61, 77.21, 5.5], [13.08, 80.27, 5.5], [19.07, 72.87, 5.5], [27.7, 85.32, 5.75], [51.5, -0.12, 0], [40.7, -74, -5], [-33.87, 151.2, 10], [1.35, 103.8, 8], [59.9, 10.7, 1]];
  for (let k = 0; k < N; k++) {
    const y = 1900 + Math.floor(rnd() * 201), m = 1 + Math.floor(rnd() * 12), d = 1 + Math.floor(rnd() * 28), z = Z[k % Z.length], L = A.dayLimbs(y, m, d, ...z), D = A.dayPanchang(y, m, d, ...z), id = `${y}-${m}-${d} ${z}`; if (!L) { bad.push(id + ' nothing'); continue; }
    for (const [key, first] of [['tithis', D.tithi - 1], ['naks', D.nak.index], ['yogas', D.yoga - 1], ['karanas', D.karana - 1], ['moonSigns', D.moonSign], ['sunSigns', D.sunSign]]) {
      const a = L[key]; if (a[0].i !== first || a[0].start > L.rise + 1e-5 || a[a.length - 1].end < L.next - 1e-5) bad.push(`${id} ${key} ${a[0].i} ${first}`);
      for (let i = 1; i < a.length; i++) if (Math.abs(a[i].start - a[i - 1].end) > 1e-9 || a[i].end <= a[i].start) bad.push(`${id} ${key} gap`);
    }
    if (!(L.next - L.rise > 0.97 && L.next - L.rise < 1.03) || L.dur.length !== [1, 2, 2, 1, 2, 2, 2][L.weekday] || (L.weekday === 3) !== (L.abhijit === null) || L.amrit.length > 2 || L.varjya.length > 3) bad.push(id + ' times');
    for (const q of [...L.amrit, ...L.varjya]) if (!(q.end > L.rise && q.start < L.next && (q.end - q.start) * 24 > 1.2 && (q.end - q.start) * 24 < 1.9)) bad.push(id + ' amrit or varjya');
  }
  assert.deepStrictEqual(bad.slice(0, 5), []);
});

test('the Vikram year: one change a year, with the bright half of Chaitra; early January is still in the old year', () => {
  const bad = []; for (let y = 1950; y <= 2050; y++) {
    for (const d of [1, 8, 15]) { const M = A.lunarMonth(A.localToJd(y, 1, d, 6, 0, 0, 5.5), 5.5, 'mean'); if (M.vikram !== y + 56 || M.shaka !== y - 79) bad.push([y, 1, d, M]); }
    let was = null, n = 0; for (let k = 0; k < 50; k++) { const M = A.lunarMonth(A.localToJd(y, 3, 5, 6, 0, 0, 5.5) + k, 5.5, 'mean'); if (was != null && M.vikram !== was) { n++; if (M.vikram !== was + 1 || M.amanta !== 0) bad.push([y, k, M]); } was = M.vikram; } if (n !== 1) bad.push([y, 'changes', n]);
  }
  assert.deepStrictEqual(bad.slice(0, 5), []);
});

test('sign changes of Jupiter, Saturn and the mean node, and a rising sign, as published', () => {
  // panchangbodh.com (Jupiter to the minute, the days for Saturn), ajmerastro.com (Rahu), drikpanchang.com (Vrishchika lagna in New Delhi)
  const T = 5.5, at = (y, m, d, h, i) => A.localToJd(y, m, d, h, i, 0, T), bad = [], seg = (p, a, b) => A.signSegments(p, a, b, 5, 'mean').slice(1);
  const J = seg('Jupiter', at(2025, 11, 1, 0, 0), at(2028, 1, 1, 0, 0)), S = seg('Saturn', at(2027, 1, 1, 0, 0), at(2028, 1, 1, 0, 0)), R = seg('Rahu', at(2026, 6, 1, 0, 0), at(2028, 12, 1, 0, 0));
  for (const [list, sign, j, tol] of [[J, 2, at(2025, 12, 5, 17, 25), 3], [J, 3, at(2026, 6, 2, 1, 50), 3], [J, 4, at(2026, 10, 31, 12, 2), 3], [J, 3, at(2027, 1, 25, 1, 31), 3], [R, 9, at(2026, 12, 5, 22, 33), 3], [J, 5, at(2027, 11, 26, 12, 0), 720], [S, 11, at(2027, 10, 20, 12, 0), 720], [R, 8, at(2028, 6, 24, 12, 0), 720]])
    if (!list.some(z => z.sign === sign && Math.abs(z.start - j) * 1440 <= tol)) bad.push([sign, show(j, T), list.map(z => z.sign + ' ' + show(z.start, T)).join(', ')]);
  for (const [j, s] of [[at(2026, 12, 25, 4, 15), 6], [at(2026, 12, 25, 4, 20), 7], [at(2026, 12, 25, 6, 33), 7], [at(2026, 12, 25, 6, 39), 8]]) if (Math.floor(A.ascSidAt(j, DELHI[0], DELHI[1]) / 30) !== s) bad.push(['lagna', show(j, T), s]);
  assert.deepStrictEqual(bad, []);
});
