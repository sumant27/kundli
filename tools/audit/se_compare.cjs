// Compares the app's engine with Swiss Ephemeris for the 200 random moments of se_sample.json; prints the largest error per body.
const fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', '..', 'index.html'), 'utf8');
const i = html.indexOf('const Astro = (() => {'), j = html.indexOf("if (typeof module !== 'undefined') module.exports = Astro;", i);
const A = new Function(html.slice(i, j) + '; return Astro;')();
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'logs', 'se_sample.json'), 'utf8'));
const sec = (a, b) => Math.abs(((a - b + 540) % 360) - 180) * 3600, worst = {};
const lim = { Sun: 5, Moon: 10, Mercury: 5, Venus: 5, Mars: 5, Jupiter: 5, Saturn: 5, MeanRahu: 5, TrueRahu: 40, Asc: 30 };
// the true node is a short series (Swiss Ephemeris integrates the osculating node); near the polar circle the ascendant
// moves many times faster than the sky, so a tiny sidereal-time difference becomes more arc there: limit 120" above 60°
let bad = 0;
for (const c of ref.cases) {
  const pm = A.positions(c.jdUT, 'mean'), pt = A.positions(c.jdUT, 'true');
  const ours = { ...pm.sid, MeanRahu: pm.sid.Rahu, TrueRahu: pt.sid.Rahu };
  for (const k of Object.keys(c.sid)) { const e = sec(ours[k], c.sid[k]); if (!worst[k] || e > worst[k][0]) worst[k] = [e, c.jdUT]; if (e > lim[k]) bad++; }
  const asc = ((A.ascendant(c.jdUT, c.lat, c.lon).asc - A.lahiri(c.jdUT)) % 360 + 360) % 360, e = sec(asc, c.asc);
  if (!worst.Asc || e > worst.Asc[0]) worst.Asc = [e, c.jdUT]; if (e > (Math.abs(c.lat) > 60 ? 120 : lim.Asc)) bad++;
}
console.log(`reference: ${ref.source}, ${ref.cases.length} moments 1900-2099`);
for (const [k, [e, jd]] of Object.entries(worst)) console.log(`${k.padEnd(9)} largest difference ${e.toFixed(2)}" (limit ${lim[k]}")  at JD ${jd.toFixed(3)}`);
console.log(bad ? `${bad} values over the limit` : 'all within the limits');
process.exit(bad ? 1 : 0);
