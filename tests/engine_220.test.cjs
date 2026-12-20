// New calculations of 2.2.0: Kalachakra dasha (against PyJHora), Bhrigu Bindu and Bhrigu Chakra Paddhati, the whole-day range
// for an unknown birth time. Run: node --test tests/engine_220.test.cjs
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
const arc = (a, b) => Math.abs(((a - b + 540) % 360) - 180);

test('Kalachakra dasha: signs and years of every maha and antar dasha agree with PyJHora (SANTHANAM), 40 charts', () => {
  const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'kalachakra-reference.json'), 'utf8'));
  let md = 0, ad = 0, worstStart = 0;
  for (const c of ref.charts) {
    const [y, m, d] = c.dob, [hh, mi] = c.tob;
    const ch = A.makeChart({ y, m, d, hh, mm: mi, ss: 0, tz: c.tz, lat: c.lat, lon: c.lon });
    const kc = A.kalachakra(ch.sid.Moon, ch.jd, 200);
    c.md.forEach((r, i) => { const x = kc.md[i]; assert.ok(x, `${c.id} MD ${i} missing`); assert.strictEqual(x.sign, r[0], `${c.id} MD ${i} sign`); assert.ok(Math.abs(x.years - r[3]) < 1e-9, `${c.id} MD ${i} years`); md++; });
    const flat = kc.md.flatMap(x => x.ad.map(a => [x.sign, a.sign, a.years]));
    c.ad.forEach((r, i) => { const f = flat[i]; assert.ok(f && f[0] === r[0] && f[1] === r[1] && Math.abs(f[2] - r[2]) < 1e-8, `${c.id} AD ${i}: ${f} / ${r}`); ad++; });
    // one arcsecond of Moon moves a Kalachakra date by up to 3 days (a pada of 3°20' stands for 83-100 years), and the app's
    // Moon is within 2" of PyJHora's: the first maha dasha starts within a week of PyJHora's
    worstStart = Math.max(worstStart, Math.abs(kc.md[0].start - c.md[0][1]));
    // the periods follow one another without a gap
    kc.md.forEach((x, i) => { if (i) assert.ok(Math.abs(x.start - kc.md[i - 1].end) < 1e-6); assert.ok(Math.abs(x.ad[0].start - x.start) < 1e-6 && Math.abs(x.ad[8].end - x.end) < 1e-6); });
  }
  console.log(`Kalachakra: ${md} maha and ${ad} antar dashas agree; first maha dasha start within ${worstStart.toFixed(2)} days of PyJHora`);
  assert.ok(worstStart < 7);
});

test('Kalachakra: rows, groups and gati', () => {
  // the row totals (paramayush) are 100, 85, 83, 86 in each group
  const tot = r => r.reduce((a, s) => a + A.KC_YEARS[s], 0);
  assert.deepStrictEqual(A.KC_ROWS.map(g => g.map(tot)), [[100, 85, 83, 86], [100, 85, 83, 86], [86, 83, 85, 100], [86, 83, 85, 100]]);
  // 15 savya and 12 apasavya nakshatras
  assert.strictEqual(A.KC_GROUP.filter(g => g < 2).length, 15); assert.strictEqual(A.KC_GROUP.filter(g => g >= 2).length, 12);
  // Ashwini pada 1, Moon at 0°01' (0.3 of 100 years gone): Aries ... Sagittarius, deha Aries, jeeva Sagittarius; at 1° 30 years
  // are gone and the Gemini dasha runs
  assert.strictEqual(A.kalachakra(1, 2451545, 120).md[0].sign, 2);
  const k = A.kalachakra(1 / 60, 2451545, 120);
  assert.strictEqual(k.birth.deha, 0); assert.strictEqual(k.birth.jeeva, 8); assert.strictEqual(k.md[0].sign, 0);
  // Ashwini pada 2 row: Capricorn Aquarius Pisces Scorpio Libra Virgo Cancer Leo Gemini -> Pisces->Scorpio simhavalokana,
  // Virgo->Cancer manduka, Cancer->Leo markati, Leo->Gemini manduka
  const k2 = A.kalachakra(4.0, 2451545, 120);
  const g = Object.fromEntries(k2.md.filter(x => x.gati).map(x => [x.sign, x.gati]));
  assert.strictEqual(g[7], 'simha'); assert.strictEqual(g[3], 'manduka'); assert.strictEqual(g[4], 'markati'); assert.strictEqual(g[2], 'manduka');
});

test('Bhrigu Bindu: the Jagannatha Hora example (1 Jan 2000, 12:00, New Delhi: Leo 28°57\')', () => {
  const c = A.makeChart({ y: 2000, m: 1, d: 1, hh: 12, mm: 0, tz: 5.5, lat: 28.61, lon: 77.21 });
  const bb = A.bhriguBindu(c.sid);
  assert.ok(arc(bb, 120 + 28 + 57 / 60) < 1 / 60, `BB ${bb}`);
  // the transits found are real conjunctions
  const t = A.bbTransits(bb, 2461041.5, 2464693.5, 'mean');
  assert.ok(t.length >= 3);
  for (const x of t) { const L = x.body === 'Ketu' ? (A.positions(x.jd, 'mean').sid.Ketu) : A.positions(x.jd, 'mean').sid[x.body]; assert.ok(arc(L, bb) < 0.01, `${x.body} ${arc(L, bb)}`); }
});

test('Bhrigu Chakra Paddhati: year N wakes house ((N-1) mod 12) + 1 with the cycle lords', () => {
  const c = A.makeChart({ y: 1990, m: 6, d: 15, hh: 8, mm: 30, tz: 5.5, lat: 19.07, lon: 72.88 });
  for (let n = 1; n <= 108; n++) {
    const b = A.bcpYear(c, n);
    assert.strictEqual(b.house, (n - 1) % 12 + 1); assert.strictEqual(b.sign, (c.lagna + b.house - 1) % 12);
    assert.strictEqual(b.cycleLord, A.BCP_LORDS[Math.floor((n - 1) / 12)]);
    assert.deepStrictEqual(b.occupants, A.ALL.filter(p => c.planets[p].sign === b.sign));
  }
});

test('Unknown birth time: every change found in a day is real, to the second, and nothing is missed', () => {
  let n = 0;
  for (const [y, m, d] of [[1991, 3, 4], [1985, 11, 20], [2003, 7, 1], [1970, 1, 15], [2024, 2, 29]]) {
    const r = A.dayRange({ y, m, d, tz: 5.5 });
    for (const p of A.ALL) {
      const L = j => A.positions(j, 'mean').sid[p];
      for (const ch of r.planets[p].changes) {
        const parts = { sign: 12, nak: 27, pada: 108 }[ch.kind];
        assert.strictEqual(A.partOf(L(ch.jd - 2 / 86400), parts), ch.from, `${p} ${ch.kind} before`);
        assert.strictEqual(A.partOf(L(ch.jd + 2 / 86400), parts), ch.to, `${p} ${ch.kind} after`);
        n++;
      }
      // minute samples through the day find no change that was left out
      for (const [kind, parts] of [['sign', 12], ['nak', 27]].concat(p === 'Moon' ? [['pada', 108]] : [])) {
        let prev = A.partOf(L(r.j0), parts), seen = 0;
        for (let i = 1; i <= 1440; i += (p === 'Moon' ? 1 : 30)) { const v = A.partOf(L(r.j0 + i / 1440), parts); if (v !== prev) { seen++; prev = v; } }
        assert.strictEqual(seen, r.planets[p].changes.filter(x => x.kind === kind).length, `${y}-${m}-${d} ${p} ${kind}`);
      }
    }
  }
  console.log(`unknown time: ${n} changes checked`);
});
