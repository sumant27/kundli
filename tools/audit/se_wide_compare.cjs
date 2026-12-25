// The app against Swiss Ephemeris beyond the places of the planets: other ayanamsas, KP cusps and lords, solar returns, rising and setting,
// altitude, azimuth and brightness, the limbs of a day, eclipses, sign changes of 300 years, passings over a point.
//   node tools/audit/se_wide_compare.cjs [data.json]     (data: tools/audit/se_wide_ref.py; default tests/se-wide-reference.json)
// Every line says how many values were compared, the largest difference, and the limit; a line over its limit makes the exit code 1.
const fs = require('fs'), path = require('path'), root = path.join(__dirname, '..', '..');
function compare(file, page) {
  const D = JSON.parse(fs.readFileSync(file || path.join(root, 'tests', 'se-wide-reference.json'), 'utf8')), html = fs.readFileSync(page || path.join(root, 'index.html'), 'utf8');
  const i = html.indexOf('const Astro = (() => {'), j = html.indexOf("if (typeof module !== 'undefined') module.exports = Astro;", i), A = new Function(html.slice(i, j) + '; return Astro;')();
  const ang = (a, b) => ((a - b + 540) % 360 + 360) % 360 - 180, P = ['Sun', 'Moon', 'Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn'], PK = [...P, 'Rahu'], O = D.meta.order, st = new Map();
  // one kind of value: its limit, how many, the largest difference and where; bad = outside the limit
  const put = (k, lim, e, at) => { const s = st.get(k) || { lim, n: 0, sum: 0, max: 0, at: '', bad: [] }; st.set(k, s); const a = Math.abs(e); s.n++; s.sum += a; if (!(a <= s.max)) { s.max = a; s.at = at; } if (!(a <= lim)) s.bad.push([at, e]); };
  const same = (k, ok, at) => put(k, 0, ok ? 0 : 1, at);
  // lords are the same, or the point stands within 5 seconds of arc of an edge of its part
  const lords = (k, got, want, at) => { const [z, d] = want.split(' '); same(k, (O.indexOf(got.star) + '' + O.indexOf(got.sub) + O.indexOf(got.subsub)) === z || +d < 5, at); };
  for (const r of D.births) {
    const [y, m, d, hh, mm, lat, lon] = r.in, at = r.in.join(' '), inp = { y, m, d, hh, mm, ss: 0, tz: 0, lat, lon, nodeMode: 'mean' }, pl = { lat, lon }, jd = A.localToJd(y, m, d, hh, mm, 0, 0);
    for (const k in r.ay) put(`Moon with the ayanamsa ${k} (")`, 3, ang(A.makeChart({ ...inp, ayan: k }).sid.Moon, r.ay[k]) * 3600, at);
    const c = A.makeChart({ ...inp, ayan: 'lahiri' }), k = A.kp(c);
    const ch = A.chalit(c); for (let h = 1; h <= 12; h++) { put('Bhava chalit after Sripati: middles and borders (")', 20, ang(ch.madhya[h], r.bh[0][h - 1]) * 3600, at + ' house ' + h); put('Bhava chalit after Sripati: middles and borders (")', 20, ang(ch.sandhi[h === 1 ? 12 : h - 1], r.bh[1][h - 1]) * 3600, at + ' house ' + h); }
    for (let h = 1; h <= 12; h++) { put('KP cusps, Placidus (")', 20, ang(k.cusps[h], r.cusp[h - 1]) * 3600, at + ' house ' + h); lords('KP star, sub and sub-sub lord of a cusp', k.cuspLords[h], r.cl[h - 1], at + ' house ' + h); }
    for (const p of PK) { lords('KP star, sub and sub-sub lord of a planet', k.lords[p], r.pl[p], at + ' ' + p); same('KP house of a planet', k.occ[p] === r.ho[p], at + ' ' + p); }
    for (const p of P) put('tropical places (")', 5, ang(A.geoPlace(p, jd).lam, r.trop[p]) * 3600, at + ' ' + p);
    const [age, t, asc, pos] = r.ret, v = A.varshphal(c, age); put('varshphal: moment of the year (s)', 25, (v.jd - t) * 86400, at + ' age ' + age); P.forEach((p, i) => put('varshphal: planets (")', 12, ang(v.positions[p].lon, pos[i]) * 3600, at + ' ' + p));
    if (Math.abs(lat) < 50) put('varshphal: lagna, latitude below 50 (")', 600, ang(v.varshaLagna * 30 + v.varshaLagnaDeg, asc) * 3600, at);
    for (const p of P) {
      const s = r.sky[p], q = A.topoPlace(p, jd, pl), i = p === 'Sun' || p === 'Moon' ? null : A.planetInfo(p, jd);
      put('altitude (")', 6, (q.alt - s[1]) * 3600, at + ' ' + p); put('azimuth (")', 6, ang(q.az, s[0]) * Math.cos(s[1] * Math.PI / 180) * 3600, at + ' ' + p);
      if (i) { put('distance from the Sun (deg)', 0.002, i.elong - s[3], at + ' ' + p); put('brightness (mag)', 0.01, i.mag - s[4], at + ' ' + p); }
      const ev = [[], [], []]; for (let n = 0; n < 2; n++) { const x = new Date(Date.UTC(y, m - 1, d + n)), o = A.riseTransitSet(p, x.getUTCFullYear(), x.getUTCMonth() + 1, x.getUTCDate(), pl, 0);[o.rise, o.set, o.transit].forEach((z, q2) => { if (z && z >= jd) ev[q2].push(z); }); }
      r.rt[p].forEach((z, q2) => { const a = ev[q2].sort((a1, b1) => a1 - b1)[0]; if (z && a && Math.abs(z - a) < 0.3) put(q2 === 2 ? 'transit (s)' : 'rising and setting (s)', q2 === 2 ? 2 : 90, (a - z) * 86400, at + ' ' + p); });
    }
  }
  for (const r of D.days) {
    const at = r.in.join(' '), L = A.dayLimbs(...r.in); put('sunrise and sunset (s)', 20, (L.rise - r.rise) * 86400, at); put('sunrise and sunset (s)', 20, (L.set - r.set) * 86400, at);
    for (const k of ['tithis', 'karanas', 'naks', 'yogas', 'moonSigns']) { const mine = L[k].slice(); if (mine[0].end - L.rise < 4e-4 && mine[0].i !== r[k][0][0]) mine.shift(); else if (r[k][0][1] - r.rise < 4e-4 && mine[0].i !== r[k][0][0]) r[k].shift();   // one that ends in the very seconds of sunrise
      r[k].forEach(([i, e], n) => { const x = mine[n]; if (!x) { same('limbs of a day: the same ones', Math.abs(r[k][n - 1][1] - r.next) < 4e-4, at + ' ' + k); return; } same('limbs of a day: the same ones', x.i === i, at + ' ' + k); put('limbs of a day: their end (s)', 6, (x.end - e) * 86400, at + ' ' + k); }); }
  }
  const up = (g, j) => { const p = A.topoPlace('Sun', j, g); return p.alt + p.sd + 34 / 60; };
  for (const [lat, lon, jd, type, t, [mag, area]] of D.solar) {
    const g = { lat, lon }, at = [lat, lon, t[0]].join(' '), e = A.eclipsesBetween(t[0] - 3, t[0] + 3).find(x => x.kind === 'solar'), x = e && A.solarLocal(e.greatest, g); if (!x) { same('solar eclipses of a place', false, at); continue; }
    if (mag > 0.02) { if (t[1]) put('solar eclipse: begin and end (s)', 60, (x.C1 - t[1]) * 86400, at); if (t[4]) put('solar eclipse: begin and end (s)', 60, (x.C4 - t[4]) * 86400, at); }
    if (up(g, x.max) > 0.3) { put('solar eclipse: size and covered area', 0.004, x.mag - mag, at); put('solar eclipse: size and covered area', 0.004, x.obsc - Math.min(area, 1), at); same('solar eclipse: total, annular or partial', x.localType === (type & 4 ? 'total' : type & 8 ? 'annular' : 'partial'), at); }
  }
  if (D.lunar.length) {
    const all = A.eclipsesBetween(D.lunar[0][1][0] - 5, D.lunar[D.lunar.length - 1][1][0] + 5).filter(e => e.kind === 'lunar'); same('lunar eclipses 1900 to 2099: as many', all.length === D.lunar.length, all.length + ' here, ' + D.lunar.length + ' there');
    for (const [type, t, [u, p]] of D.lunar) { const e = all.find(x => Math.abs(x.greatest - t[0]) < 1); if (!e) { same('lunar eclipses 1900 to 2099: as many', false, t[0]); continue; } put('lunar eclipse: greatest (s)', 15, (e.greatest - t[0]) * 86400, t[0]); put('lunar eclipse: size', 0.002, e.pmag - p, t[0]); if (u > 0) put('lunar eclipse: size', 0.002, e.umag - u, t[0]); if (Math.abs(u) > 0.002 && Math.abs(u - 1) > 0.002) same('lunar eclipse: total, partial or penumbral', e.type === (type & 4 ? 'total' : type & 16 ? 'partial' : 'penumbral'), t[0]); }
  }
  // the same crossings in the same order, each within the limit
  const pair = (k, lim, ref, got, at) => { same(k + ': as many', ref.length === got.length, at + ' ' + got.length + ' here, ' + ref.length + ' there'); if (ref.length === got.length) ref.forEach((t, i) => put(k + ' (min)', lim, (got[i] - t) * 1440, at + ' ' + A.iso(t, 0))); };
  const j0 = A.localToJd(1850, 1, 1, 0, 0, 0, 0), j1 = A.localToJd(2150, 1, 1, 0, 0, 0, 0), NAME = { Saturn: 'Saturn', Jupiter: 'Jupiter', Rahu: 'mean Rahu', RahuTrue: 'true Rahu' };
  for (const n in D.signs) { const b = n.replace('True', ''), L = A.ingresses(b, j0, j1, b === 'Saturn' ? 6 : b === 'Jupiter' ? 3 : 4, n === 'RahuTrue' ? 'true' : 'mean').filter(x => x.jd < j1 - 1), R = D.signs[n].filter(x => x[0] < j1 - 1); pair('sign changes of ' + NAME[n] + ' 1850 to 2149', 60, R.map(x => x[0]), L.map(x => x.jd), n); same('sign changes: from and to', L.every((x, i) => R[i] && x.from === R[i][1] && x.to === R[i][2]), n); }
  for (const [bb, a, b, ev] of D.points) for (const mode of ['mean', 'true']) { const L = A.bbTransits(bb, a, b, mode); for (const k in ev) { const isT = k.includes('True'), node = k.startsWith('Rahu'); if (node ? isT !== (mode === 'true') : mode === 'true') continue; const body = k.endsWith('/Ketu') ? 'Ketu' : k.replace('True', ''); pair('passing over the Bhrigu Bindu', 90, ev[k], L.filter(x => x.body === body).map(x => x.jd), bb + ' ' + k); } }
  return [...st].map(([k, s]) => ({ k, ...s, mean: s.sum / s.n }));
}
module.exports = compare;
if (require.main === module) {
  const R = compare(process.argv[2], process.argv[3]); let n = 0, bad = 0;
  for (const s of R) { n += s.n; bad += s.bad.length; const yes = s.lim === 0; console.log(`${s.bad.length ? 'FAIL' : 'ok  '} ${s.k.padEnd(56)} ${String(s.n).padStart(7)} compared, ${yes ? `${s.bad.length} unlike` : `mean ${s.mean.toFixed(4)}, largest ${s.max.toFixed(4)}, allowed ${s.lim}`}${s.bad.length ? ' ' + JSON.stringify(s.bad.slice(0, 4)) : ''}`); }
  console.log(`${n} values compared, ${bad} outside the limits`); process.exit(bad ? 1 : 0);
}
