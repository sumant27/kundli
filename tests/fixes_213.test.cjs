// Faults found in 2.1.2 (some by an outside review, some by our own checks), each written to fail on 2.1.2 and pass on 2.1.3:
//  - exact edges of nakshatra, pada and divisional parts gave the part before (binary fractions of 10/3 and 40/3)
//  - a JD made from a whole minute came back as the minute before (the birth-time trial showed +4 min for +5 and saved it)
//  - beyond the polar circles the lagna was sometimes the point of the ecliptic setting in the west, and the Sripati houses
//    then went round twice
//  - a chart made without settings took the ayanamsa and sunrise of the chart made before it
//  - a division the app does not have (D13) gave the D1 sign instead of nothing
//  - seconds of a birth time were not checked (12:34:85 passed)
//  - every chart searched Saturn's next hundred years at once (most of its time), which made a long Milan list slow
// Run with: node --test tests/
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const cut = (a, b) => { const i = html.indexOf(a); assert.ok(i >= 0, 'missing ' + a); const j = html.indexOf(b, i); assert.ok(j > i, 'missing end ' + b); return html.slice(i, j); };
const A = new Function(cut('const Astro = (() => {', "if (typeof module !== 'undefined') module.exports = Astro;") + '; return Astro;')();
const D = Math.PI / 180, rev = x => ((x % 360) + 360) % 360;
const spell = (k, N) => [k * 360 / N, k * (360 / N), (k * 360) / N, 360 * k / N, k / N * 360].filter(x => x < 360);

test('nakshatra and pada: every spelling of an exact edge starts the new pada; a millionth of a degree below is the pada before', () => {
  assert.ok(A.nakPos, 'nakPos missing');
  for (let k = 0; k < 108; k++) for (const e of spell(k, 108)) for (const [x, want] of [[e, k], [e - 1e-6, (k + 107) % 108], [e + 1e-6, k]]) {
    if (x < 0) continue; const r = A.nakPos(x);
    assert.strictEqual(r.n * 4 + r.pada - 1, want, `${x}: nakshatra ${r.n} pada ${r.pada}`);
  }
  assert.strictEqual(A.nakPos(20).pada, 3); assert.strictEqual(A.nakPos(40 / 3).n, 1); assert.strictEqual(A.nakPos(40 / 3).f, 0);
});

test('divisional charts: every exact part edge, in all 16 divisions (D30 with its unequal parts), and the chart\'s own D9/D10/D7 agree', () => {
  for (const n of [2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 40, 45, 60]) for (let k = 0; k < 12 * n; k++) for (const e of spell(k, 12 * n)) {
    const mid = (k + 0.5) * 30 / n, prev = ((k + 12 * n - 1) % (12 * n) + 0.5) * 30 / n;
    for (const [x, ref] of [[e, mid], [e - 1e-6, prev], [e + 1e-6, mid]]) if (x >= 0) assert.strictEqual(A.varga(x, n), A.varga(ref, n), `D${n} at ${x}`);
  }
  for (let s = 0; s < 12; s++) for (const b of (s % 2 === 0 ? [5, 10, 18, 25] : [5, 12, 20, 25])) {
    const e = s * 30 + b; assert.strictEqual(A.varga(e, 30), A.varga(e + 0.5, 30), `D30 at ${e}`); assert.strictEqual(A.varga(e - 1e-6, 30), A.varga(e - 0.5, 30), `D30 below ${e}`);
  }
  const c = A.makeChart({ y: 1962, m: 2, d: 5, hh: 5, mm: 30, tz: 5.5, lat: 28.61, lon: 77.21 });
  for (const p of A.ALL) { const L = c.sid[p]; assert.deepStrictEqual([c.planets[p].sign, c.planets[p].d9, c.planets[p].d10, c.planets[p].d7], [A.varga(L, 1), A.varga(L, 9), A.varga(L, 10), A.varga(L, 7)], p); }
});

test('a division the app does not have gives nothing (not the D1 sign)', () => {
  for (const n of [5, 6, 8, 11, 13, 81, 0, -1]) assert.strictEqual(A.varga(128, n), null, `D${n}`);
});

test('a clock time made into a JD comes back as the same minute (every minute of a day at five offsets; trial times ±1 to 60 min)', () => {
  for (const tz of [5.5, 0, -5, 5.75, 13.75]) for (let k = 0; k < 1440; k++) {
    const hh = Math.floor(k / 60), mm = k % 60, r = A.jdToLocal(A.localToJd(2024, 2, 29, hh, mm, 0, tz), tz);
    assert.deepStrictEqual([r.d, r.hh, r.mm], [29, hh, mm], `tz ${tz} ${hh}:${mm}`);
  }
  for (const off of [-60, -30, -5, -1, 1, 5, 15, 30, 60]) for (let hh = 0; hh < 24; hh++) {
    const r = A.jdToLocal(A.localToJd(1990, 3, 3, hh, 0, 0, 5.5) + off / 1440, 5.5), w = new Date(Date.UTC(1990, 2, 3, hh, off));
    assert.deepStrictEqual([r.d, r.hh, r.mm], [w.getUTCDate(), w.getUTCHours(), w.getUTCMinutes()], `${hh}:00 ${off} min`);
  }
});

// independent horizon projection: where is a point of the ecliptic (true equinox, latitude 0) in the sky?
function horizon(lam, eps, last, lat) {
  const ra = Math.atan2(Math.sin(lam * D) * Math.cos(eps * D), Math.cos(lam * D)) / D, dec = Math.asin(Math.sin(eps * D) * Math.sin(lam * D)) / D, H = (last - ra) * D;
  return { up: Math.sin(lat * D) * Math.sin(dec * D) + Math.cos(lat * D) * Math.cos(dec * D) * Math.cos(H), east: -Math.cos(dec * D) * Math.sin(H) };
}
test('the lagna is the point of the ecliptic rising in the east at every latitude to 89°, and the Sripati houses go round once', () => {
  let n = 0;
  for (const lat of [0, 30, 60, 66, 66.7, 67, 68, 70, 72, 75, 78, 80, 85, 89, -30, -66.7, -70, -75, -80, -85, -89]) for (let k = 0; k < 96; k++) {
    const jd = 2451545 + k * 0.0151 + lat * 0.731, lon = (k * 37) % 360 - 180, a = A.ascendant(jd, lat, lon);
    const h = horizon(rev(a.asc + a.dpsi), a.eps, rev(A.gast(jd) + lon), lat); n++;
    assert.ok(Math.abs(h.up) < 1e-9, `lat ${lat} JD ${jd}: not on the horizon (${h.up})`);
    assert.ok(h.east > 0, `lat ${lat} JD ${jd}: the lagna ${a.asc.toFixed(3)} is setting in the west`);
    const asc = a.asc, mc = a.mc, ic = rev(mc + 180), dsc = rev(asc + 180), sum = rev(ic - asc) + rev(dsc - ic) + rev(mc - dsc) + rev(asc - mc);
    assert.ok(Math.abs(sum - 360) < 1e-7, `lat ${lat} JD ${jd}: Sripati quadrants add to ${sum}`);
  }
  // and a whole chart: the bhava chalit cusps go once round the circle, each house holding its own madhya
  for (const lat of [69.65, 78.22, -77.85]) for (let hh = 0; hh < 24; hh += 3) {
    const c = A.makeChart({ y: 2001, m: 12, d: 21, hh, mm: 0, tz: 1, lat, lon: 18.96 }), ch = A.chalit(c);
    let tot = 0; for (let h = 1; h <= 12; h++) tot += rev(ch.madhya[h % 12 + 1] - ch.madhya[h]);
    assert.ok(Math.abs(tot - 360) < 1e-6, `lat ${lat} ${hh}h: madhya circuit ${tot}`);
  }
  assert.ok(n > 1900);
});

test('a chart made without settings uses Lahiri and the visible sunrise, whatever the chart before it used', () => {
  const inp = { y: 2000, m: 1, d: 1, hh: 12, mm: 0, ss: 0, lat: 28.61, lon: 77.21, tz: 5.5 };
  const c1 = A.makeChart(inp); A.makeChart({ ...inp, ayan: 'sayana', rise: 'center' }); const c2 = A.makeChart(inp);
  assert.strictEqual(c2.sid.Moon, c1.sid.Moon); assert.strictEqual(c2.sunrise, c1.sunrise); assert.strictEqual(A.getAyanMode(), 'lahiri');
});

test('Sade Sati (a hundred years of Saturn) is worked out only when asked for, with the chart\'s own ayanamsa', () => {
  const inp = { y: 1980, m: 5, d: 5, hh: 6, mm: 0, tz: 5.5, lat: 19.07, lon: 72.88, ayan: 'raman' };
  let t0 = process.hrtime.bigint(); for (let k = 0; k < 20; k++) A.makeChart({ ...inp, d: 1 + k }); const build = Number(process.hrtime.bigint() - t0) / 20;
  const c = A.makeChart(inp); A.makeChart({ ...inp, ayan: 'lahiri' });   // another ayanamsa in between
  t0 = process.hrtime.bigint(); const s = c.saturn; const sat = Number(process.hrtime.bigint() - t0);
  assert.ok(build < sat / 5, `a chart takes ${(build / 1e6).toFixed(1)} ms, the Saturn search ${(sat / 1e6).toFixed(1)} ms`);
  A.setAyanamsa('raman'); const want = A.makeChart(inp); A.setAyanamsa('lahiri');
  assert.deepStrictEqual(s.cycles.map(x => [x.start.toFixed(4), x.end.toFixed(4)]), want.saturn.cycles.map(x => [x.start.toFixed(4), x.end.toFixed(4)]));
  assert.strictEqual(A.getAyanMode(), 'lahiri', 'the search must not leave its ayanamsa behind');
  assert.ok(Object.keys(c).includes('saturn') && JSON.stringify(c).includes('"cycles"'), 'still part of the chart');
});

test('birth time: seconds are kept and checked (HH:MM, HH:MM:SS; 60 seconds or more refused)', () => {
  const vb = new Function(cut('function validBirth(v) {', 'function readForm(') + '; return validBirth;')();
  const nt = new Function('const pad = n => String(n).padStart(2, "0");' + cut('function normTime(s) {', '\n') + '; return normTime;')();
  const base = { date: '2020-01-01', lat: 28.6, lon: 77.2, tz: 5.5 };
  for (const [time, ok] of [['12:34', true], ['12:34:56', true], ['12:34:59', true], ['12:34:60', false], ['12:34:85', false], ['24:00', false], ['12:60', false]]) assert.strictEqual(vb({ ...base, time }), ok, time);
  assert.deepStrictEqual(['10:30', '10:30:00', '10:30:15', '9:05:07', '10:30:15.5'].map(nt), ['10:30', '10:30', '10:30:15', '09:05:07', '10:30:15']);
  const a = A.makeChart({ y: 2020, m: 1, d: 1, hh: 12, mm: 34, ss: 0, tz: 5.5, lat: 28.6, lon: 77.2 }), b = A.makeChart({ y: 2020, m: 1, d: 1, hh: 12, mm: 34, ss: 56, tz: 5.5, lat: 28.6, lon: 77.2 });
  assert.ok(Math.abs((b.jd - a.jd) * 86400 - 56) < 1e-3, 'seconds reach the engine');
});
