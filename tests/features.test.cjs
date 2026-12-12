// Checks the newer tools inside index.html: five-level Vimshottari and Tajika sahams against PyJHora (a port of
// Jagannatha Hora), numerology, Navagraha yantras, ghati-pal conversion and the Lal Kitab rin rules.
// Run with: node --test tests/
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const cut = (a, b) => { const i = html.indexOf(a); assert.ok(i >= 0, 'missing ' + a); const j = html.indexOf(b, i); assert.ok(j > i, 'missing end ' + b); return html.slice(i, j); };
const A = new Function(cut('const Astro = (() => {', "if (typeof module !== 'undefined') module.exports = Astro;") + '; return Astro;')();
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'jhora-reference.json'), 'utf8'));
const PL = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu'];
const chartOf = ([y, m, d, hh, mm, lat, lon, tz]) => A.makeChart({ y, m, d, hh, mm, ss: 0, tz, lat, lon, nodeMode: 'mean', name: 't' });

test('Vimshottari down to prana dasha splits every period like Jagannatha Hora', () => {
  const vimSub = new Function('A', cut('function vimSub(P)', '\n') + '; return vimSub;')(A);
  for (const { in: inp, rows } of Object.values(ref.prana)) {
    const c = chartOf(inp), tz = inp[7], [, [Y0, M0, D0, H0]] = rows[0];
    // the reference uses geometric positions, so its whole time scale is shifted by a constant: align the first mahadasha
    const shift = c.vimshottari.periods[0].start - (A.localToJd(Y0, M0, D0, 0, 0, 0, tz) + H0 / 24);
    assert.ok(Math.abs(shift) < 0.25, `shift ${shift}`);
    for (const [[a, b, p, s, q], [Y, M, D, H]] of rows) {
      const jd = A.localToJd(Y, M, D, 0, 0, 0, tz) + H / 24 + shift;
      const md = c.vimshottari.periods.find(x => x.lord === PL[a] && x.start <= jd + 1e-3 && x.end > jd - 1e-3);
      const ad = md.ads.find(x => x.lord === PL[b] && x.start <= jd + 1e-3 && x.end > jd - 1e-3);
      const pd = ad.pds.find(x => x.lord === PL[p] && x.start <= jd + 1e-3 && x.end > jd - 1e-3);
      const sd = vimSub(pd).find(x => x.lord === PL[s] && x.start <= jd + 1e-3 && x.end > jd - 1e-3);
      const pr = vimSub(sd).find(x => x.lord === PL[q]);
      assert.ok(Math.abs(pr.start - jd) * 86400 < 1, `${PL[a]}>${PL[b]}>${PL[p]}>${PL[s]}>${PL[q]} off by ${((pr.start - jd) * 86400).toFixed(1)} s`);
    }
  }
});

test('Tajika sahams follow the Jagannatha Hora formulas, day and night', () => {
  const S = new Function('A', cut('const SAH_ORDER', 'function renderSahams') + '; return { SAH_ORDER, sahams };')(A);
  for (const [name, r] of Object.entries(ref.sahams)) {
    const c = chartOf(r.in), isDay = c.jd >= c.sunrise && c.jd < c.sunset;
    assert.equal(!isDay, r.night, `${name} day/night`);
    const sh = S.sahams(c.sid, c.ascSid, isDay);
    for (const k of S.SAH_ORDER) assert.ok(Math.abs(((sh[k] - r[k] + 540) % 360) - 180) * 60 < 2, `${name} ${k}: ${sh[k].toFixed(3)} vs ${r[k]}`);
  }
});

test('Numerology: Chaldean and Pythagorean name numbers, moolank and bhagyank', () => {
  const N = new Function('A', cut('const NUM_CH = ', 'function numCard(') + '; return { nameNums, dobNums, numRel, numRed };')(A);
  assert.deepEqual([N.nameNums('Ram', 'ch').tot, N.nameNums('Ram', 'ch').single], [7, 7]);        // R2 A1 M4
  assert.deepEqual([N.nameNums('Ram', 'py').tot, N.nameNums('Ram', 'py').single], [14, 5]);       // R9 A1 M4
  assert.equal(N.nameNums('राम', 'ch'), null);                                                     // needs Latin letters
  const d = N.dobNums('1947-08-15'); assert.equal(d.mool, 6); assert.equal(d.bhag, 8);           // 1+5; 1+5+0+8+1+9+4+7 = 35 -> 8
  assert.equal(N.numRed(29, true), 11); assert.equal(N.numRed(29), 2);
  assert.equal(N.numRel(1, 2), 'numFriendly');   // Sun and Moon are friends
  assert.equal(N.numRel(1, 8), 'numHard');       // Sun and Saturn
});

test('Navagraha yantras are magic squares with totals 15 (Sun) to 39 (Ketu)', () => {
  const Y = new Function(cut('const YANTRA0 = ', ';\n') + '; return YANTRA0;')();
  for (let k = 0; k < 9; k++) {
    const g = Y.map(r => r.map(v => v + k)), want = 15 + 3 * k, sums = [...g.map(r => r[0] + r[1] + r[2]), ...[0, 1, 2].map(j => g[0][j] + g[1][j] + g[2][j]), g[0][0] + g[1][1] + g[2][2], g[0][2] + g[1][1] + g[2][0]];
    assert.ok(sums.every(s => s === want), `yantra ${k}: ${sums}`);
  }
});

test('Ghati, pal and vipal convert exactly (1 ghati = 24 minutes)', () => {
  const ghParts = new Function(cut('function ghParts(g)', '\n') + '; return ghParts;')();
  assert.deepEqual(ghParts(60 / 24), [2, 30, 0]);       // one hour
  assert.deepEqual(ghParts(12 + 15 / 60 + 30 / 3600), [12, 15, 30]);
});

test('Lal Kitab rin rules pick the classical combinations', () => {
  const R = new Function(cut('const LK_RIN = ', 'function renderLkA') + '; return lkRins;')();
  const at = h => ({ planets: Object.fromEntries(PL.map(p => [p, { house: h[p] || 1 }])) });
  assert.deepEqual(R(at({ Ketu: 4, Sun: 3, Moon: 3, Mars: 3, Mercury: 3, Jupiter: 3, Venus: 3, Saturn: 3, Rahu: 10 })).map(x => x[0]), ['matri', 'behan']);
  assert.deepEqual(R(at({ Venus: 2, Mercury: 9, Rahu: 7, Sun: 7, Moon: 4, Mars: 3, Jupiter: 3, Saturn: 3, Ketu: 1 })).map(x => x[0]), ['pitri', 'stri', 'sambandhi']);
});

test('Numerology: the total decides; new endings keep the prefix; pasted numbers are ranked best first', () => {
  const N = new Function('A', '$', cut('const NUM_CH = ', 'function renderNum()') + '; return { dobNums, numLevel, numEndings, numCompare, digSum, numRed };')(A, () => null);
  const D = N.dobNums('1991-08-27');
  const ends = N.numEndings('987654321', D);
  for (const e of ends) { assert.equal(N.numRed(N.digSum('98765432' + e.d)), e.root); assert.ok(['best', 'good'].includes(N.numLevel(e.root, D))); }
  assert.ok(ends.every((e, i) => i === 0 || !(e.level === 'best' && ends[i - 1].level === 'good')), 'best endings first');
  const all = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].filter(d => ['best', 'good'].includes(N.numLevel(N.numRed(N.digSum('98765432' + d)), D)));
  assert.deepEqual(ends.map(e => e.d).sort(), all.sort());
  const cmp = N.numCompare('98100 12345,\n 98100 12346; 98100-12345\nabc', D);
  assert.equal(cmp.length, 2, 'duplicates and text without digits are skipped');
  const rank = { best: 0, good: 1, neutral: 2, avoid: 3 };
  assert.ok(cmp.every((r, i) => i === 0 || rank[cmp[i - 1].level] <= rank[r.level]));
  assert.equal(N.numCompare(Array.from({ length: 50 }, (_, i) => String(1000 + i)).join(','), D).length, 30);
});

test('Remedy start: own hora is the first twelfth of daylight, starts now if running, Rahu/Ketu get no invented hora', () => {
  // a fake panchang: every day sunrise 06:00 and sunset 18:00 (tz 0), Shukla paksha, weekday from the day number
  const day0 = 2461000.5, fakeA = {
    jdToLocal: (j) => ({ y: 2026, m: 1, d: Math.floor(j - day0) + 1, n: Math.floor(j - day0) }),
    dayPanchang: (y, m, d) => ({ rise: day0 + (d - 1) + 0.25, set: day0 + (d - 1) + 0.75, weekday: (d - 1) % 7, tithi: 5 })
  };
  // upStart reads the local day at the place (localAt) and that day's offset (civilOff); here both are the fake's fixed tz 0
  const up = new Function('A', 'localAt', 'civilOff', 'pad', cut('const UP_DAY = ', 'function upStartText(') + '; return upStart;')(fakeA, (inp, j) => fakeA.jdToLocal(j, inp.tz), inp => inp.tz, n => String(n).padStart(2, '0'));
  const c = { input: { tz: 0, lat: 0, lon: 0 } };
  const s1 = up(c, 'Sun', day0 + 0.1);                       // day 0 is a Sunday, before sunrise
  assert.ok(Math.abs(s1.a - (day0 + 0.25)) < 1e-9 && Math.abs(s1.b - (day0 + 0.25 + 0.5 / 12)) < 1e-9 && !s1.now);
  const s2 = up(c, 'Sun', day0 + 0.26);                      // inside the hora: from now until its end
  assert.ok(Math.abs(s2.a - (day0 + 0.26)) < 1e-9 && Math.abs(s2.b - (day0 + 0.25 + 0.5 / 12)) < 1e-9 && s2.now);
  const s3 = up(c, 'Sun', day0 + 0.3);                       // hora over: next Sunday
  assert.ok(Math.abs(s3.a - (day0 + 7.25)) < 1e-9);
  const r = up(c, 'Rahu', day0 + 6.1);                       // Saturday: after sunset, no end shown
  assert.ok(r.node && Math.abs(r.a - (day0 + 6.75)) < 1e-9);
  const txt = cut('upStart: (d, dt, a, b, P, node, now) => node ?', '\n');
  assert.ok(!/node \? `[^`]*\$\{b\}/.test(txt), 'the Rahu/Ketu text must not show an end time');
  assert.ok(!/first hour after sunrise/.test(html), 'the hora is not a fixed 60-minute hour');
});

test('OpenRouter sign-in: PKCE verifier only in session storage, expires, and needs the exact state', () => {
  const mk = () => { const m = new Map(); return { getItem: k => (m.has(k) ? m.get(k) : null), setItem: (k, v) => m.set(k, String(v)), removeItem: k => m.delete(k), m }; };
  const ss = mk(), ls = mk(); ls.setItem('kundli-or-ver', 'old');
  let now = 1_000_000;
  const env = new Function('sessionStorage', 'localStorage', 'Date', cut('const OR_KEYS = ', 'async function orLogin()') + '; return { ssGet, ssSet, orClear, orPending };')(ss, ls, { now: () => now });
  assert.equal(env.ssGet('kundli-or-ver'), null, 'never read from localStorage');
  env.orClear(); assert.equal(ls.getItem('kundli-or-ver'), null, 'old localStorage copies are removed');
  env.ssSet('kundli-or-ver', 'v1'); env.ssSet('kundli-or-state', 's1'); env.ssSet('kundli-or-started', String(now));
  assert.equal(ls.m.size, 0, 'nothing written to localStorage');
  assert.ok(env.orPending('v1')); assert.ok(!env.orPending('v2')); assert.ok(!env.orPending(''));
  now += 29 * 60 * 1000; assert.ok(env.orPending('v1'));
  now += 2 * 60 * 1000; assert.ok(!env.orPending('v1'), 'expired after 30 minutes');
  const fin = cut('async function orFinish()', 'function initByok()');
  assert.ok(/if \(!ver\) return false/.test(fin), 'an unrelated ?code= is left alone');
  assert.ok(/!want \|\| !st \|\| st !== want/.test(fin), 'state must be present and equal');
  assert.ok(/code_challenge_method=S256&state=\$\{st\}/.test(cut('async function orLogin()', 'async function orExchange(')), 'phone flow sends state too');
});

test('Kemadruma: the Yoga page and the Dosh page use one cancellation rule', () => {
  let n = 0, seen = 0;
  for (let i = 0; i < 400 && seen < 25; i++) {
    const c = A.makeChart({ y: 1950 + (i * 7) % 80, m: 1 + i % 12, d: 1 + (i * 3) % 28, hh: (i * 5) % 24, mm: (i * 13) % 60, ss: 0, tz: 5.5, lat: 28.6, lon: 77.2, name: 'k' });
    const k = c.yogas.find(y => y.key === 'Kemadruma'); if (!k) continue; seen++;
    const S = p => Math.floor(c.sid[p] / 30), H = p => (S(p) - c.lagna + 12) % 12 + 1, ms = S('Moon');
    const want = ['Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'].filter(p => [3, 6, 9].includes((S(p) - ms + 12) % 12) || [1, 4, 7, 10].includes(H(p)));
    assert.deepEqual(k.a[0], want); assert.equal(k.bhang, want.length > 0);
    assert.ok(!['Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'].some(p => S(p) === ms), 'no planet with the Moon');
    n++;
  }
  assert.ok(n >= 5, `only ${n} Kemadruma charts found`);
  const adv = cut('const kem = (c.yogas || []).find', 'const gapOf');
  assert.ok(/kem\.bhang \? 'bhang' : 'yes'/.test(adv));
});
