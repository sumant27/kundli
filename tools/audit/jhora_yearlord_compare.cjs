// Year and month lords of the app against PyJHora for 300 random dates. PyJHora counts no leap days before its 1951 base,
// so only dates from 1952 are judged; births before sunrise belong to the previous day in the app.
const fs = require('fs');
const path = require('path'), html = fs.readFileSync(path.join(__dirname, '..', '..', 'index.html'), 'utf8');
const cut = (a, b) => { const i = html.indexOf(a), j = html.indexOf(b, i); return html.slice(i, j); };
const A = new Function(cut('const Astro = (() => {', "if (typeof module !== 'undefined') module.exports = Astro;") + '; return Astro;')();
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'logs', 'jhora_yearlord.json'), 'utf8'));
let y = 0, m = 0, n = 0, y2 = 0, m2 = 0, n2 = 0; const bad = [];
for (const r of ref) {
  const [Y, M, D, hh, mi] = r.d;
  const s = A.shadbala(A.makeChart({ y: Y, m: M, d: D, hh, mm: mi, ss: 0, tz: 5.5, lat: 28.6, lon: 77.2, name: 'x' }));
  const pre = Y < 1952; // PyJHora counts no leap days before its 1951 base
  if (!pre) { n++; if (s.yearLord === r.abda) y++; else bad.push(r.d.join('-') + ' Y ' + s.yearLord + '/' + r.abda); if (s.monthLord === r.masa) m++; else bad.push(r.d.join('-') + ' M ' + s.monthLord + '/' + r.masa); }
  else { n2++; if (s.yearLord === r.abda) y2++; if (s.monthLord === r.masa) m2++; }
}
console.log('1952+: year', y, 'month', m, 'of', n, '| before 1952: year', y2, 'month', m2, 'of', n2); console.log(bad.slice(0, 12).join('\n'));
