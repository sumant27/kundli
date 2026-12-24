// Found by the audit of 5000 random kundlis, each written to fail on 3.0.0 and pass on 3.1.0:
//  - north of 62 degrees the KP (Placidus) cusps were up to 3 degrees off, because the search stopped before it had settled
//  - a cancelled debilitation was judged by three of its six classical grounds, and the ground was not told
//  - every classical ground is checked here by a second set of rules on 3000 charts
// Run with: node --test tests/
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const cut = (a, b) => { const i = html.indexOf(a); assert.ok(i >= 0, 'missing ' + a); const j = html.indexOf(b, i); assert.ok(j > i, 'missing end ' + b); return html.slice(i, j); };
const A = new Function(cut('const Astro = (() => {', "if (typeof module !== 'undefined') module.exports = Astro;") + '; return Astro;')();
const D = Math.PI / 180, rev = x => ((x % 360) + 360) % 360, dif = (a, b) => ((a - b) % 360 + 540) % 360 - 180;
let sd = 1; const rnd = () => { sd = (sd * 1103515245 + 12345) % 2147483648; return sd / 2147483648; };

test('Placidus cusps, 0 to 66.4 degrees north and south: each one has done exactly its part of the half-day', () => {
  const E = 23.4393 * D; let worst = 0;
  for (const lat of [0, 12, 28.6, 45, 55, 60, 62, 63, 64, 65, 66, 66.4, -33, -54, -64, -66]) for (let ramc = 0.25; ramc < 360; ramc += 3.7) {
    const c = A.placidus(ramc, 23.4393, lat);
    // right ascension and half day arc of a point of the ecliptic, straight from the formulas
    const ra = l => rev(Math.atan2(Math.sin(l * D) * Math.cos(E), Math.cos(l * D)) / D), dsa = l => Math.acos(Math.max(-1, Math.min(1, -Math.tan(lat * D) * Math.tan(Math.asin(Math.sin(E) * Math.sin(l * D)))))) / D;
    for (const [h, f] of [[11, 1 / 3], [12, 2 / 3], [1, 1]]) worst = Math.max(worst, Math.abs(dif(ra(c[h]), ramc + f * dsa(c[h]))));
    for (const [h, f] of [[2, 2 / 3], [3, 1 / 3]]) worst = Math.max(worst, Math.abs(dif(ra(c[h]), ramc + 180 - f * (180 - dsa(c[h])))));
    const asc = rev(Math.atan2(Math.cos(ramc * D), -(Math.sin(ramc * D) * Math.cos(E) + Math.tan(lat * D) * Math.sin(E))) / D);
    assert.ok(Math.abs(dif(c[1], asc)) < 1e-6, `latitude ${lat}, RAMC ${ramc}: first cusp ${c[1]}, ascendant ${asc}`);
  }
  assert.ok(worst < 1e-6, `worst ${worst} degrees`);
});

test('cancelled debilitation: the six grounds, each told with its planet, on 3000 random charts', () => {
  const LORD = ['Mars', 'Venus', 'Mercury', 'Moon', 'Sun', 'Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn', 'Saturn', 'Jupiter'], EX = { Sun: 0, Moon: 1, Mars: 9, Mercury: 5, Jupiter: 3, Venus: 11, Saturn: 6 }, KEN = [1, 4, 7, 10], seen = {}; let deb = 0, canc = 0;
  for (let i = 0; i < 3000; i++) {
    sd = i * 7919 + 13; rnd(); rnd(); const c = A.makeChart({ y: 1900 + Math.floor(rnd() * 150), m: 1 + Math.floor(rnd() * 12), d: 1 + Math.floor(rnd() * 28), hh: Math.floor(rnd() * 24), mm: Math.floor(rnd() * 60), ss: 0, tz: 5.5, lat: 8 + rnd() * 27, lon: 68 + rnd() * 29, nodeMode: 'mean', ayan: 'lahiri' });
    const s = p => c.planets[p].sign, h = p => (s(p) - c.lagna + 12) % 12 + 1, from = (p, q) => (s(p) - s(q) + 12) % 12 + 1, ang = q => KEN.includes(h(q)) || KEN.includes(from(q, 'Moon'));
    const sees = (p, q) => { const k = from(q, p); return k === 7 || (p === 'Mars' && (k === 4 || k === 8)) || (p === 'Jupiter' && (k === 5 || k === 9)) || (p === 'Saturn' && (k === 3 || k === 10)); };
    for (const p in EX) {
      const got = (c.yogas.find(y => y.key === 'Neecha Bhanga' && y.a[0] === p) || { a: [p, []] }).a[1].map(g => g.join(' ')).sort(), want = [];
      if ((EX[p] + 6) % 12 === s(p)) {
        deb++; const l = LORD[s(p)], x = Object.keys(EX).find(q => EX[q] === s(p)), e = LORD[EX[p]];
        if (ang(l)) want.push('r ' + l); if (x && ang(x)) want.push('x ' + x); if (e !== l && ang(e)) want.push('e ' + e); if (s(l) === s(p) || sees(l, p)) want.push('d ' + l); if (x && s(x) === s(p)) want.push('w ' + x); if (l !== p && LORD[s(l)] === p) want.push('p ' + l);
        if (want.length) canc++;
      }
      want.sort(); want.forEach(w => { seen[w[0]] = (seen[w[0]] || 0) + 1; }); assert.deepStrictEqual(got, want, `chart ${i}, ${p}`);
    }
  }
  assert.ok(deb > 1200 && canc < deb && Object.keys(seen).length === 6, JSON.stringify({ deb, canc, seen }));
});
