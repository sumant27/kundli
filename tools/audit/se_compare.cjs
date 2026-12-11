// Compares the app's engine with Swiss Ephemeris (with its ephemeris files) for the 1000 random moments of se_sample.json;
// prints the largest difference per body and the limit that applied there.
const fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', '..', 'index.html'), 'utf8');
const i = html.indexOf('const Astro = (() => {'), j = html.indexOf("if (typeof module !== 'undefined') module.exports = Astro;", i);
const A = new Function(html.slice(i, j) + '; return Astro;')();
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'logs', 'se_sample.json'), 'utf8'));
const sec = (a, b) => Math.abs(((a - b + 540) % 360) - 180) * 3600, worst = {};
const lim = { Sun: 3, Moon: 3, Mercury: 3, Venus: 3, Mars: 3, Jupiter: 3, Saturn: 3, MeanRahu: 1, TrueRahu: 5, Asc: 10 };
// near the polar circle the ascendant can move many times faster than the sky, so the same small sidereal-time difference
// is more arc there: limit 30" above 60° latitude
let bad = 0;
for (const c of ref.cases) {
  const pm = A.positions(c.jdUT, 'mean'), pt = A.positions(c.jdUT, 'true');
  const ours = { ...pm.sid, MeanRahu: pm.sid.Rahu, TrueRahu: pt.sid.Rahu };
  for (const k of Object.keys(c.sid)) { const e = sec(ours[k], c.sid[k]); if (!worst[k] || e > worst[k][0]) worst[k] = [e, c.jdUT, lim[k]]; if (e > lim[k]) bad++; }
  const asc = ((A.ascendant(c.jdUT, c.lat, c.lon).asc - A.lahiri(c.jdUT)) % 360 + 360) % 360, e = sec(asc, c.asc);
  const ascLim = Math.abs(c.lat) > 60 ? 30 : lim.Asc;   // the limit that applies at this latitude, printed with the worst case
  if (!worst.Asc || e > worst.Asc[0]) worst.Asc = [e, c.jdUT, ascLim]; if (e > ascLim) bad++;
}
console.log(`reference: ${ref.source}, ${ref.cases.length} moments 1900-2099`);
for (const [k, [e, jd, l]] of Object.entries(worst)) console.log(`${k.padEnd(9)} largest difference ${e.toFixed(2)}" (limit there ${l}")  at JD ${jd.toFixed(3)}`);
console.log(bad ? `${bad} values over the limit` : 'all within the limits');
process.exit(bad ? 1 : 0);
