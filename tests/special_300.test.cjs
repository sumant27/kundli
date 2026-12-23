// 3.0.0: 21 awkward births against Swiss Ephemeris (tests/special-reference.json): eight planets in one house, 00:00 and 23:59,
// births abroad with summer time, 5:45 and war-time zones, 64° north, 1901, 29 February, and births 30 to 60 seconds before and
// after a change of lagna, Moon sign and nakshatra, 10 minutes around a Sun ingress. Compared: every planet's place, sign, house,
// nakshatra and pada, the lagna, all 81 antardashas, the solar return (varshphal), its lagna, planets and Muntha at 1, 30 and 64.
// Also the Bhrigu Bindu.   Run: node --test tests/special_300.test.cjs
const { test } = require('node:test'), assert = require('assert'), fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8'), REF = require('./special-reference.json');
const i0 = html.indexOf('const Astro = (() => {'), i1 = html.indexOf("if (typeof module !== 'undefined') module.exports = Astro;", i0); assert.ok(i0 > 0 && i1 > i0, 'engine not found');
const A = new Function(html.slice(i0, i1) + '; return Astro;')();
const arc = (a, b) => Math.abs(((a - b + 540) % 360 + 360) % 360 - 180) * 3600;
for (const r of REF.charts) test(r.name, () => {
  const [y, m, d, hh, mm, ss, lat, lon, tz] = r.inp, c = A.makeChart({ y, m, d, hh, mm, ss, tz, lat, lon, name: r.name, nodeMode: 'mean' }), up = (v, max, what) => assert.ok(v <= max, `${what}: off by ${v.toFixed(2)} (at most ${max})`);
  up(arc(c.ascSid, r.asc), 2, 'lagna, arc seconds'); assert.equal(c.lagna, Math.floor(r.asc / 30), 'lagna sign');
  for (const p in r.lon) { const L = r.lon[p], q = c.planets[p]; up(arc(c.sid[p], L), 3, p + ', arc seconds'); assert.equal(q.sign, Math.floor(L / 30), p + ' sign'); assert.equal(q.house, (Math.floor(L / 30) - Math.floor(r.asc / 30) + 12) % 12 + 1, p + ' house'); assert.equal(q.nak, A.NAKS[Math.floor(L / (360 / 27))], p + ' nakshatra'); assert.equal(q.pada, Math.floor(L % (360 / 27) / (360 / 108)) + 1, p + ' pada'); }
  const ads = c.vimshottari.periods.flatMap(z => z.ads.map(a => [z.lord, a.lord, a.start]));
  for (const [a, b, t] of r.dasha) { const x = ads.find(z => z[0] === a && z[1] === b && Math.abs(z[2] - t) < 30); if (x) up(Math.abs(x[2] - t), 0.3, `dasha ${a}-${b}, days`); else assert.ok(t <= c.jd, `dasha ${a}-${b} is missing`); }
  for (const [age, t, asc, L] of r.varsha) { const v = A.varshphal(c, age); up(Math.abs((v.jd || v.start) - t) * 86400, 30, `year ${age}: its start, seconds`); assert.equal(v.varshaLagna, Math.floor(asc / 30), `year ${age}: lagna`); ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu'].forEach((p, i) => up(arc(v.positions[p].lon, L[i]), 20, `year ${age}: ${p}, arc seconds`)); assert.ok([v.muntha, v.munthaSign].includes((c.lagna + age) % 12), `year ${age}: Muntha`); }
});
test('Bhrigu Bindu: half of the arc from Rahu forward to the Moon', () => { for (const [ra, mo, want] of [[10, 50, 30], [350, 30, 10], [100, 90, 275], [0, 200, 100]]) assert.ok(arc(A.bhriguBindu({ Rahu: ra, Moon: mo }), want) < 0.01, `${ra}, ${mo}`); });
