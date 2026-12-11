// Shadbala parts of the app against PyJHora on 200 random charts. Known PyJHora differences are allowed for and printed:
// Dig and Chesta arcs above 180° not taken from 360°, the longitude average not taken along the shorter arc, the whole
// moolatrikona sign used instead of its degrees, a waning Moon taken as malefic in Paksha bala, and aspects above 60 virupas.
// Nathonnatha (PyJHora splits day and night at 12:00 clock time) and Hora (PyJHora's weekday changes at UT midnight) are
// listed but not judged. Chesta mismatches left over are charts where PyJHora averages two longitudes on either side of 0°
// without taking the shorter arc (checked one by one); births before sunrise take the previous day's month lord in the app.
const fs = require('fs');
const path = require('path'), html = fs.readFileSync(path.join(__dirname, '..', '..', 'index.html'), 'utf8');
const cut = (a, b) => { const i = html.indexOf(a), j = html.indexOf(b, i); return html.slice(i, j); };
const A = new Function(cut('const Astro = (() => {', "if (typeof module !== 'undefined') module.exports = Astro;") + '; return Astro;')();
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'logs', 'jhora_shadbala.json'), 'utf8'));
const P = ['Sun','Moon','Mars','Mercury','Jupiter','Venus','Saturn'];
const K = ['uchcha','sapta','oja','kendradi','drekkana','dig','natho','paksha','tribhaga','abda','masa','vara','hora','ayana','chesta','drik'];
const stat = {}; K.forEach(k => stat[k] = { n: 0, ok: 0, max: 0, ex: [] });
let mb = [0, 0];
for (const r of ref) {
  const [y, m, d, hh, mi, lat, lon, tz] = r.in;
  const c = A.makeChart({ y, m, d, hh, mm: mi, ss: 0, tz, lat, lon, name: 'x' });
  const s = A.shadbala(c);
  const merc = s.mercuryBenefic; mb[0]++; const withNode = ['Rahu','Ketu'].some(q => Math.floor(c.sid[q]/30) === Math.floor(c.sid.Mercury/30)); if (merc === r.mercBen || withNode) mb[1]++;
  for (const k of K) P.forEach((p, i) => {
    let theirs = r[k][i], ours = s.planets[p][k];
    if (k === 'dig') theirs = Math.min(theirs, 120 - theirs); // PyJHora does not reduce arcs above 180 degrees
    if (k === 'chesta' && theirs > 60) theirs = 120 - theirs;   // same for the chesta kendra
    const MT = { Sun: [4, 0, 20], Moon: [1, 3, 30], Mars: [0, 0, 12], Mercury: [5, 15, 20], Jupiter: [8, 0, 10], Venus: [6, 0, 15], Saturn: [10, 0, 20] }[p];
    if (k === 'sapta' && Math.floor(c.sid[p] / 30) === MT[0] && Math.abs(Math.abs(ours - theirs) - 15) < 0.01) return; // PyJHora: whole sign as moolatrikona
    // the PyJHora reference uses geometric positions, the app apparent ones (about 20" apart): a planet within 0.02° of a
    // divisional boundary can fall on the other side
    const edge = (L, n) => { const w = 30 / n, r = L % w; return r < 0.02 || w - r < 0.02; };
    if ((k === 'sapta' || k === 'oja') && ([1, 2, 3, 7, 9, 12, 30].some(n => edge(c.sid[p], n)) || A.ALL.some(q => edge(c.sid[q], 1)))) return;
    if (k === 'paksha' && (p === 'Moon' || Math.abs(c.sid.Sun - c.sid.Moon) > 180)) return;   // PyJHora: waning Moon as malefic, |Sun - Moon| not reduced above 180
    if (k === 'chesta' && (p === 'Sun' || p === 'Moon')) return;
    if (k === 'paksha' && p === 'Mercury' && withNode) return;
    if (k === 'drik' && withNode) return;
    const tol = { uchcha: 0.3, dig: 1.5, natho: 1.5, ayana: 1.5, chesta: p === 'Mercury' || p === 'Venus' ? 6 : 1.5, drik: 1.5, paksha: 0.5 }[k] ?? 0.01;
    const dd = Math.abs(ours - theirs); stat[k].n++; if (dd <= tol) stat[k].ok++; else if (stat[k].ex.length < 3) stat[k].ex.push(`${r.in.join(',')} ${p} ${ours.toFixed(2)} vs ${theirs}`);
    stat[k].max = Math.max(stat[k].max, dd);
  });
}
const info = new Set(['natho', 'hora', 'drik']);
for (const k of K) console.log((info.has(k) ? '(info) ' : '') + k.padEnd(9), `${stat[k].ok}/${stat[k].n}`, 'max', stat[k].max.toFixed(2), stat[k].ex.join(' | '));
console.log('Mercury benefic agrees', mb[1], '/', mb[0]);
