// Time zone of a birth: the app's zoneOffset() against the IANA time zone database (tests/tz-reference.json, made by
// tools/audit/tz_ref.py with Python's zoneinfo) for 40 zones from 1900 to 2030: every change of offset, clock times next to it,
// midnight on change days and random times in every decade. Also: clock times that came twice or never, India before 1906
// (local mean time of the birthplace) and India's war time.
// Run with: node --test tests/
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const i = html.indexOf('function zoneOffset('), j = html.indexOf('\nconst fmtOff', i);
assert.ok(i >= 0 && j > i, 'zoneOffset not found in index.html');
const { zoneOffset, zoneClock } = new Function(html.slice(i, j) + '; return { zoneOffset, zoneClock };')();
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'tz-reference.json'), 'utf8'));
const SEC = 1 / 3600;
// Left out on purpose, with the reason:
//  - India before 1906: the app uses the local mean time of the birthplace (clocks showed sun time), not Madras time;
//    checked separately below.
//  - Kuala Lumpur before 1901: the browser's time zone data (ICU) starts it at Singapore Mean Time, Python's keeps the 1901
//    change from local mean time.
const skip = c => (c.zone === 'Asia/Kolkata' && c.date < '1906') || (c.zone === 'Asia/Kuala_Lumpur' && c.date < '1901-01-02');

// The time zone database itself is corrected a few times a year (2026f moved the 1965 change of Sao Paulo, for example). When this Node
// carries another edition than the reference, a handful of zones may differ; with the same edition nothing may.
const REFTZ = (ref.source.match(/\b(20\d\d[a-z])\b/) || [])[1], sameTz = process.versions.tz === REFTZ;
const judge = (t, bad, n) => { const z = [...new Set(bad.map(b => b.split(' ')[0]))]; if (bad.length) t.diagnostic(`Node has ${process.versions.tz}, the reference ${REFTZ}: ${bad.length} of ${n} differ, zones ${z.join(', ')}; e.g. ${bad[0]}`); assert.ok(!bad.length || (!sameTz && z.length <= 3 && bad.length < n / 100), bad.slice(0, 5).join('; ')); };

test(`clock times with one possible offset match the IANA database (${ref.source})`, t => {
  let n = 0; const bad = [];
  for (const c of ref.cases) {
    if (skip(c)) continue; n++;
    const o = zoneOffset(c.zone, c.date, c.time, 0);
    if (!(o != null && Math.abs(o - c.offsets[0]) < SEC)) bad.push(`${c.zone} ${c.date} ${c.time} (${c.kind}): app ${o}, IANA ${c.offsets[0]}`);
    else if (zoneClock(c.zone, c.date, c.time, 0) !== '') bad.push(`${c.zone} ${c.date} ${c.time} wrongly flagged`);
  }
  assert.ok(n > 14000, `only ${n} cases`); judge(t, bad, n);
});

test('a clock time that came twice (clocks went back) is flagged, and the first one is used', t => {
  let n = 0; const bad = [];
  for (const c of ref.special.filter(c => c.kind === 'twice')) {
    if (skip(c)) continue; n++;
    if (zoneClock(c.zone, c.date, c.time, 0) !== 'twice' || !(Math.abs(zoneOffset(c.zone, c.date, c.time, 0) - Math.max(...c.offsets)) < SEC)) bad.push(`${c.zone} ${c.date} ${c.time}`);
  }
  assert.ok(n > 1500); judge(t, bad, n);
});

test('a clock time that never came (clocks went forward) is flagged and read with the offset from before the change', t => {
  let n = 0; const bad = [];
  for (const c of ref.special.filter(c => c.kind === 'never')) {
    if (skip(c) || (c.zone === 'Asia/Kolkata' && c.date === '1906-01-01')) continue; n++;   // India: IST from 1 Jan 1906
    if (zoneClock(c.zone, c.date, c.time, 0) !== 'never' || !(Math.abs(zoneOffset(c.zone, c.date, c.time, 0) - c.change[0]) < SEC)) bad.push(`${c.zone} ${c.date} ${c.time}`);
  }
  assert.ok(n > 1500); judge(t, bad, n);
});

test('India before 1906: local mean time of the birthplace, to the second', () => {
  for (const [town, lon] of [['Delhi', 77.21], ['Mumbai', 72.88], ['Kolkata', 88.36], ['Chennai', 80.27], ['Jagadhri', 77.30]])
    for (const date of ['1850-06-01', '1890-01-15', '1905-12-31']) {
      const o = zoneOffset('Asia/Kolkata', date, '12:00', lon);
      assert.strictEqual(o, Math.round(lon / 15 * 3600) / 3600, `${town} ${date}`);
    }
});

test('India war time: +6:30 from 1 Oct 1941 to 14 May 1942 and from 1 Sep 1942 to 14 Oct 1945 (IANA Asia/Kolkata)', () => {
  const cases = [['1941-09-30', 5.5], ['1941-10-01', 6.5], ['1942-05-14', 6.5], ['1942-05-15', 5.5], ['1942-08-31', 5.5],
    ['1942-09-01', 6.5], ['1944-01-01', 6.5], ['1945-10-14', 6.5], ['1945-10-15', 5.5], ['1946-01-01', 5.5], ['1971-12-16', 5.5]];
  for (const [date, want] of cases) assert.strictEqual(zoneOffset('Asia/Kolkata', date, '12:00', 88.36), want, date);
});

test('unknown or missing zones give no offset', () => {
  assert.strictEqual(zoneOffset('', '2020-01-01', '12:00'), null);
  assert.strictEqual(zoneOffset('Not/AZone', '2020-01-01', '12:00'), null);
  assert.strictEqual(zoneOffset('Asia/Kolkata', '', '12:00'), null);
});
