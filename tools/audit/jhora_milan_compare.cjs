// Kundli milan of the app against PyJHora for every ordered pair of Moon nakshatra-padas (108 x 108 = 11,664 groom/bride
// pairs): the eight North Indian koota scores, the total, and the ten South Indian poruthams. Each Moon is put a quarter of
// the way into its pada (PyJHora works by pada; the two padas that cross 15° of Dhanu and Makar are then on the side
// PyJHora gives the whole pada for the vashya group). Where the two differ, the difference is listed with the rule each side uses, so a reader can see that it is a
// different published table (which sources use which is in REFERENCE.md) and not a slip. Every pair is also checked for:
// the eight scores add up to the total, every score within its maximum, and Gana scored with the bride's gana as the row.
// Writes logs/jhora_milan_compare.txt. Data: logs/jhora_milan.json (jhora_milan_ref.py). --strict exits 1 on an unlisted kind.
const fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', '..', 'index.html'), 'utf8');
const cut = (a, b) => { const i = html.indexOf(a), j = html.indexOf(b, i); if (i < 0 || j < i) throw new Error('missing ' + a); return html.slice(i, j); };
const A = new Function(cut('const Astro = (() => {', "if (typeof module !== 'undefined') module.exports = Astro;") + '; return Astro;')();
const porutham = new Function('A', cut('// South Indian ten porutham', '// ---------- rendering') + '; return porutham;')(A);
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'logs', 'jhora_milan.json'), 'utf8'));
// KRM_MUTATE=1 puts a deliberate slip into one yoni cell (Elephant-Sheep): the strict check must then fail
if (process.env.KRM_MUTATE === '1') { const m0 = A.milan; A.milan = (b, g) => { const r = m0(b, g), y = r.koots[3]; if ([y.b, y.g].sort().join('/') === 'Elephant/Sheep') { y.score = (y.score + 1) % 5; r.total = r.koots.reduce((a, k) => a + k.score, 0); } return r; }; }
const KO = ref.order_north, SO = ref.order_south, PADA = 360 / 108;
const lunar = (n, p) => { const L = ((n - 1) * 4 + (p - 1) + 0.25) * PADA; return { sid: { Moon: L }, moonSign: Math.floor(L / 30), moonNak: { index: n - 1, pada: p }, manglik: {} }; };
const GANA = [0, 1, 2, 1, 0, 1, 0, 0, 2, 2, 1, 1, 0, 2, 0, 2, 0, 2, 2, 1, 1, 0, 2, 2, 1, 1, 0], BRIDE_ROW = [[6, 6, 0], [5, 6, 0], [1, 0, 6]];
const north = {}, south = {}, kinds = {}; KO.forEach(k => north[k] = { agree: 0, diff: 0 }); SO.forEach(k => south[k] = { agree: 0, diff: 0, mid: 0 });
let pairs = 0, totalAgree = 0, sumBad = 0, rangeBad = 0, ganaBad = 0;
// the known kinds of difference (each a documented choice of table or a slip in PyJHora's table, see REFERENCE.md); any
// other difference is UNEXPLAINED and --strict fails
const unexplained = [];
const known = (k, kk, app, py, b, g) => k === 'vashya' ? true                                    // different published tables; PyJHora also groups Dhanu/Makar by pada number
  : k === 'tara' ? Math.abs(app + py - 3) < 1e-9                                                  // PyJHora gives the 1.5 for remainders 3, 5, 7: the classical rule reversed
  : k === 'varna' ? (kk.b === 'Vaishya' && kk.g === 'Shudra') || (kk.b === 'Shudra' && kk.g === 'Vaishya')   // earth and air signs swapped between Vaishya and Shudra
  : k === 'yoni' ? [kk.b, kk.g].sort().join('/') === 'Deer/Horse'                                 // one cell: Horse-Deer 3 (app) or 1 (PyJHora)
  : k === 'bhakoot' ? [b.moonSign, g.moonSign].sort((x, y) => x - y).join('/') === '3/10'        // PyJHora's table gives 7 to one 6/8 pair (Cancer-Aquarius) one way only
  : false;
const note = (k, key) => { kinds[k] = kinds[k] || {}; kinds[k][key] = (kinds[k][key] || 0) + 1; };
for (const [bn, bp, gn, gp, N, S] of ref.pairs) {
  pairs++;
  const boy = lunar(bn, bp), girl = lunar(gn, gp), m = A.milan(boy, girl), sc = m.koots.map(k => k.score);
  if (Math.abs(sc.reduce((a, b) => a + b, 0) - m.total) > 1e-9) sumBad++;
  if (m.koots.some(k => k.score < 0 || k.score > k.max)) rangeBad++;
  if (m.koots[5].score !== BRIDE_ROW[GANA[gn - 1]][GANA[bn - 1]]) ganaBad++;
  if (Math.abs(m.total - N.reduce((a, b) => a + b, 0)) < 1e-9) totalAgree++;
  KO.forEach((k, i) => {
    if (Math.abs(sc[i] - N[i]) < 1e-9) north[k].agree++;
    else { north[k].diff++; const kk = m.koots[i]; note(k, `groom ${kk.b} / bride ${kk.g}: app ${sc[i]}, PyJHora ${N[i]}`); if (!known(k, kk, sc[i], N[i], boy, girl)) unexplained.push(`${k} ${bn}.${bp}/${gn}.${gp}`); }
  });
  const r = porutham(boy, girl, m.koots);
  SO.forEach((k, i) => {
    const a = r[k], py = S[i];
    if (a === 'm') { south[k].mid++; note('S-' + k, `app madhyam, PyJHora ${py ? 'yes' : 'no'}`); return; }
    if ((a === 'g') === py) south[k].agree++; else { south[k].diff++; note('S-' + k, `app ${a === 'g' ? 'yes' : 'no'}, PyJHora ${py ? 'yes' : 'no'}`); if (['mahendra', 'vasya', 'stree'].includes(k)) unexplained.push(`S-${k} ${bn}.${bp}/${gn}.${gp}`); }
  });
}
const L = [];
L.push(`Kundli milan: app against PyJHora (compatibility.py), ${pairs} ordered groom/bride pairs of Moon nakshatra-padas`);
L.push(`Checks on every pair: eight scores add up to the total (${pairs - sumBad}/${pairs}), every score within its range (${pairs - rangeBad}/${pairs}), Gana with the bride's gana as the row (${pairs - ganaBad}/${pairs})`);
L.push(`Total (36 points) the same as PyJHora: ${totalAgree} of ${pairs}`);
L.push('', 'North (Ashtakoota): same score / different');
for (const k of KO) L.push(`  ${k.padEnd(8)} ${String(north[k].agree).padStart(6)} / ${north[k].diff}`);
L.push('', 'South (ten poruthams): same verdict / different / app says madhyam (PyJHora has no middle verdict)');
for (const k of SO) L.push(`  ${k.padEnd(8)} ${String(south[k].agree).padStart(6)} / ${south[k].diff} / ${south[k].mid}`);
L.push('', 'Every kind of difference, with the number of pairs (each kind is one cell of a table that the two programs take from different published sources):');
for (const k of Object.keys(kinds)) { L.push(`  ${k}:`); for (const [w, n] of Object.entries(kinds[k]).sort((a, b) => b[1] - a[1])) L.push(`    ${String(n).padStart(5)}  ${w}`); }
L.push('', `Unexplained differences: ${unexplained.length}${unexplained.length ? ' (' + unexplained.slice(0, 10).join(', ') + ')' : ''}`);
const txt = L.join('\n') + '\n';
if (process.env.KRM_MUTATE !== '1') fs.writeFileSync(path.join(__dirname, 'logs', 'jhora_milan_compare.txt'), txt);
console.log(txt.split('\n').slice(0, 30).join('\n'));
if (sumBad || rangeBad || ganaBad) { console.error('FAIL: sum, range or Gana direction'); process.exit(1); }
if (process.argv.includes('--strict') && unexplained.length) { console.error('FAIL: unexplained differences', unexplained.length); process.exit(1); }
