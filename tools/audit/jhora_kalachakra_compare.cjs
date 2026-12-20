// Kalachakra dasha against PyJHora (tools/audit/jhora_kalachakra_ref.py): signs, years and start/end of every maha and antar dasha.
// Run: node tools/audit/jhora_kalachakra_compare.cjs [astro.js]
const fs = require('fs'), path = require('path');
const A = require(process.argv[2] || path.join(__dirname, '..', '..', 'astro.js'));
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'logs', 'jhora_kalachakra.json'), 'utf8'));
let n = 0, mdBad = 0, adBad = 0, dateWorst = 0, dateSame = 0, adRows = 0, mdRows = 0, moonWorst = 0; const bad = [];
for (const c of ref.charts) {
  const [y, m, d] = c.dob, [hh, mi] = c.tob;
  const ch = A.makeChart({ y, m, d, hh, mm: mi, ss: 0, tz: c.tz, lat: c.lat, lon: c.lon });
  moonWorst = Math.max(moonWorst, Math.abs(((ch.sid.Moon - c.moon + 540) % 360) - 180) * 3600);
  const kc = A.kalachakra(ch.sid.Moon, ch.jd, 200); n++;
  // the same arithmetic from PyJHora's own Moon: the dates must then agree to the minute (1" of Moon moves them up to 3 days)
  const k2 = A.kalachakra(c.moon, c.jdUT, 200);
  c.md.forEach((r, i) => { const x = k2.md[i]; if (x && x.sign === r[0]) dateSame = Math.max(dateSame, Math.abs(x.start - r[1]), Math.abs(x.end - r[2])); });
  c.md.forEach((r, i) => { mdRows++; const x = kc.md[i]; if (!x || x.sign !== r[0] || Math.abs(x.years - r[3]) > 1e-9) { mdBad++; bad.push(`${c.id} MD${i} ${x && x.sign}/${r[0]}`); return; } dateWorst = Math.max(dateWorst, Math.abs(x.start - r[1]), Math.abs(x.end - r[2])); });
  const flat = kc.md.flatMap(x => x.ad.map(a => [x.sign, a]));
  c.ad.forEach((r, i) => { adRows++; const f = flat[i]; if (!f || f[0] !== r[0] || f[1].sign !== r[1] || Math.abs(f[1].years - r[4]) > 1e-9) { adBad++; if (bad.length < 30) bad.push(`${c.id} AD${i} ${f && f[0]}-${f && f[1].sign}/${r[0]}-${r[1]}`); return; } dateWorst = Math.max(dateWorst, Math.abs(f[1].start - r[2]), Math.abs(f[1].end - r[3])); });
}
console.log(`${n} charts: maha dashas ${mdRows - mdBad} of ${mdRows} agree, antar dashas ${adRows - adBad} of ${adRows}; dates within ${(dateWorst / 1).toFixed(2)} days (${(dateSame * 1440).toFixed(2)} min from PyJHora's own Moon); Moon within ${moonWorst.toFixed(2)}" of PyJHora`);
if (bad.length) console.log('differences:', bad.slice(0, 30).join(' | '));
process.exitCode = mdBad || adBad ? 1 : 0;
