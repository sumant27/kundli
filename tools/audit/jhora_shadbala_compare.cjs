// Shadbala of the app against PyJHora (git 6fca1477) on 200 random charts, with a reason for every difference.
//
// For every value there are four numbers:
//   ours     the app
//   theirs   PyJHora
//   redo     PyJHora's own arithmetic, done again here from PyJHora's own inputs (saved by jhora_shadbala_ref.py under 'x').
//            It must give back PyJHora's number; if it does not, the difference is not understood and counts as unexplained.
//   classic  the classical rule (B.V. Raman, Graha and Bhava Balas; BPHS), worked out here from PyJHora's own inputs
//            without the app's code.
// A value agrees when ours and theirs are within the tolerance. Otherwise it is explained only when redo gives PyJHora's
// number, classic gives ours (within the measured difference of the two programs' inputs), and the step where redo and
// classic part is one of the named PyJHora conventions. Anything else is unexplained.
// Writes logs/jhora_shadbala_compare.txt (summary) and logs/jhora_shadbala_cases.csv (every value that does not agree).
// --strict: exit 1 if anything is unexplained (the GitHub test run uses this).
const fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', '..', 'index.html'), 'utf8');
const cut = (a, b) => { const i = html.indexOf(a), j = html.indexOf(b, i); return html.slice(i, j); };
const A = new Function(cut('const Astro = (() => {', "if (typeof module !== 'undefined') module.exports = Astro;") + '; return Astro;')();
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'logs', 'jhora_shadbala.json'), 'utf8'));
// KRM_MUTATE=1 makes the app's numbers slightly wrong on purpose; tests/shadbala_reference.test.cjs uses it to show that the
// check really fails when the app goes wrong (Saturn's Chesta +3, Mars's Drik +0.5, Moon's Nathonnatha +2)
if (process.env.KRM_MUTATE === '1') {
  const sb = A.shadbala;
  A.shadbala = (c, o) => { const s = sb(c, o); s.planets.Saturn.chesta += 3; s.planets.Mars.drik += 0.5; s.planets.Moon.natho += 2; return s; };
}
const strict = process.argv.includes('--strict');

const P = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'], NODES = ['Rahu', 'Ketu'];
const WEEK = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'];            // 0 = Sunday
const CHALDEAN = ['Saturn', 'Jupiter', 'Mars', 'Sun', 'Venus', 'Mercury', 'Moon'];       // order of the horas
const PY_HORA = [6, 4, 2, 0, 5, 3, 1], PY_ABDA = [2, 3, 4, 5, 6, 0, 1];                  // PyJHora const.py
const rev = x => ((x % 360) + 360) % 360, angd = (a, b) => { const d = rev(a - b); return d > 180 ? d - 360 : d; };
const r2 = x => Math.round(x * 100) / 100, sgn = L => Math.floor(rev(L) / 30);
const near = (a, b, t) => Math.abs(a - b) <= t;

const K = ['uchcha', 'sapta', 'oja', 'kendradi', 'drekkana', 'dig', 'natho', 'paksha', 'tribhaga', 'abda', 'masa', 'vara', 'hora', 'ayana', 'chesta', 'drik'];
const TOL = { uchcha: 0.3, dig: 1.5, natho: 1.5, ayana: 1.5, chesta: 1.5, drik: 0.1, paksha: 0.5 };
const stat = {}; K.forEach(k => stat[k] = { n: 0, agree: 0, why: {}, bad: [] });
const csv = [['part', 'date', 'time', 'lat', 'lon', 'tz', 'planet', 'ours', 'pyjhora', 'pyjhora_redone', 'classic_from_pyjhora_inputs', 'reason', 'details'].join(',')];
const chestaRows = [];

// ---------- classical rules, from PyJHora's inputs ----------
// benefics for Paksha and Drik bala: Jupiter, Venus, the waxing Moon, and Mercury alone or with more benefics than malefics
// in its sign (Sun, Mars, Saturn, Rahu, Ketu and the waning Moon are malefics); on a tie the nearer planet decides
function classicBenefics(L) {           // L: name -> sidereal longitude, nodes included
  const waxing = rev(L.Moon - L.Sun) < 180, isBen = q => q === 'Jupiter' || q === 'Venus' || (q === 'Moon' && waxing);
  const set = new Set(P.filter(isBen)), ms = sgn(L.Mercury), co = [...P, ...NODES].filter(q => q !== 'Mercury' && sgn(L[q]) === ms);
  const nb = co.filter(isBen).length, nm = co.length - nb;
  let merc = nm <= nb;
  if (nm && nm === nb) { const d = q => Math.abs(angd(L[q], L.Mercury)); merc = isBen(co.slice().sort((a, b) => d(a) - d(b))[0]); }
  if (merc) set.add('Mercury');
  return set;
}
// BPHS drishti in virupas; the special aspects of Mars, Jupiter and Saturn are added, and a full aspect is 60 (cap optional
// so that PyJHora's uncapped value can be redone with the same function)
function drishti(d, aspector, cap) {
  d = rev(d);
  let v = d < 30 ? 0 : d < 60 ? (d - 30) / 2 : d < 90 ? d - 60 + 15 : d < 120 ? (120 - d) / 2 + 30 : d < 150 ? 150 - d : d < 180 ? (d - 150) * 2 : d < 300 ? (300 - d) / 2 : 0;
  if (aspector === 'Mars' && ((d >= 90 && d < 120) || (d >= 210 && d < 240))) v += 15;
  if (aspector === 'Jupiter' && ((d >= 120 && d < 150) || (d >= 240 && d < 270))) v += 30;
  if (aspector === 'Saturn' && ((d >= 60 && d < 90) || (d >= 270 && d < 300))) v += 45;
  return cap ? Math.min(60, v) : v;
}
// Meeus, Astronomical Algorithms (2nd ed.), Table 31.A: mean longitudes, mean equinox of date (the Sun's = the Earth's + 180°)
const MEEUS = { Mercury: [252.250906, 149474.0722491, 0.00030350, 0.000000018], Venus: [181.979801, 58519.2130302, 0.00031014, 0.000000015],
  Sun: [280.466457, 36000.7698278, 0.00030322, 0.000000020], Mars: [355.433000, 19141.6964471, 0.00031052, 0.000000016],
  Jupiter: [34.351519, 3036.3027748, 0.00022330, 0.000000037], Saturn: [50.077444, 1223.5110686, 0.00051908, -0.000000030] };
const meeusMean = (p, jde) => { const T = (jde - 2451545) / 36525, k = MEEUS[p]; return rev(k[0] + k[1] * T + k[2] * T * T + k[3] * T ** 3); };
const meeusGap = {}, tableGap = {};
const weekdayOf = (y, m, d, back) => ((Math.floor(A.julianDay(y, m, d, 12) - (back ? 1 : 0) + 1.5) % 7) + 7) % 7;

function add(k, row, p, ours, theirs, redo, classic, reasons, details, ok) {
  const st = stat[k]; st.n++;
  if (ok === 'agree') { st.agree++; return; }
  const [y, m, d, hh, mi, lat, lon, tz] = row.in;
  const why = ok === 'explained' ? reasons.join(' + ') : 'UNEXPLAINED';
  if (ok === 'explained') st.why[why] = (st.why[why] || 0) + 1; else st.bad.push(`${row.in.join(',')} ${p} ours ${ours.toFixed(2)} PyJHora ${theirs}`);
  const f = v => (typeof v === 'number' ? v.toFixed(2) : v == null ? '' : String(v));
  csv.push([k, `${y}-${m}-${d}`, `${hh}:${String(mi).padStart(2, '0')}`, lat, lon, tz, p, f(ours), f(theirs), f(redo), f(classic), `"${why}"`, `"${details || ''}"`].join(','));
}

let mercAgree = 0, mercNote = [];
for (const row of ref) {
  const [y, m, d, hh, mi, lat, lon, tz] = row.in, x = row.x;
  const c = A.makeChart({ y, m, d, hh, mm: mi, ss: 0, tz, lat, lon, name: 'x' });
  const s = A.shadbala(c), sp = s.planets;
  // PyJHora's longitudes (geometric, Lahiri) by name; Rahu and Ketu from its rasi chart
  const Lpy = {}; P.forEach((p, i) => Lpy[p] = x.pos[i]); Lpy.Rahu = x.rasi[7]; Lpy.Ketu = x.rasi[8];
  // the app's own Sthana arithmetic run on PyJHora's longitudes: separates "same rule, other input" from "other rule"
  const cl = Object.assign({}, c, { sid: Object.assign({}, c.sid, Lpy), lagna: sgn(x.asc) });
  const spPy = A.shadbala(cl).planets;
  const benC = classicBenefics(Lpy), benA = classicBenefics(c.sid), benPy = new Set(x.ben.map(i => P[i])), malPy = new Set(x.mal.map(i => P[i]));
  // why PyJHora's Mercury can differ from the app's: each reason is checked, not assumed
  const mercWhy = [];
  {
    const ms = sgn(Lpy.Mercury), nodesWith = NODES.filter(q => sgn(Lpy[q]) === ms);
    if (benPy.has('Mercury') !== benC.has('Mercury')) {
      const withoutNodes = classicBenefics(Object.assign({}, Lpy, { Rahu: Lpy.Mercury + 90, Ketu: Lpy.Mercury + 270 }));
      if (nodesWith.length && withoutNodes.has('Mercury') === benPy.has('Mercury')) mercWhy.push(`PyJHora leaves ${nodesWith.join(' and ')} out of Mercury's company`);
      else {
        const co = [...P, ...NODES].filter(q => q !== 'Mercury' && sgn(Lpy[q]) === ms), d = q => Math.abs(angd(Lpy[q], Lpy.Mercury));
        const ascNearest = sgn(x.asc) === ms && co.every(q => Math.abs(angd(x.asc, Lpy.Mercury)) < d(q));
        if (ascNearest) mercWhy.push(`PyJHora's tie-break between ${co.join(' and ')} takes the ascendant, the nearest point to Mercury in its sign, as if it were a planet`);
      }
    }
    if (benC.has('Mercury') !== benA.has('Mercury')) {
      const moved = [...P, ...NODES].filter(q => q !== 'Mercury' && (sgn(Lpy[q]) === sgn(Lpy.Mercury) || sgn(c.sid[q]) === sgn(c.sid.Mercury)) && sgn(Lpy[q]) !== sgn(c.sid[q]));
      mercWhy.push(`input: ${moved.length ? moved.map(q => `${q} at ${rev(c.sid[q]).toFixed(2)}° in the app (${['Rahu', 'Ketu'].includes(q) ? 'mean node' : 'apparent'}) and ${rev(Lpy[q]).toFixed(2)}° in PyJHora`).join(', ') : 'longitudes'} fall in different signs, which changes Mercury's company`);
    }
  }


  if (benPy.has('Mercury') === benA.has('Mercury')) mercAgree++;
  else mercNote.push(`${row.in.join(',')}: PyJHora ${benPy.has('Mercury') ? 'benefic' : 'malefic'}, app ${benA.has('Mercury') ? 'benefic' : 'malefic'} (${mercWhy.join('; ') || 'UNEXPLAINED'})`);
  // --- parts that depend on the longitudes only ---
  for (const k of ['uchcha', 'sapta', 'oja', 'kendradi', 'drekkana']) P.forEach((p, i) => {
    const ours = sp[p][k], theirs = row[k][i], tol = TOL[k] ?? 0.01, alt = spPy[p][k];
    if (near(ours, theirs, tol)) return add(k, row, p, ours, theirs, null, null, [], '', 'agree');
    const dL = Math.abs(angd(c.sid[p], x.pos[i])) * 3600;
    if (near(alt, theirs, tol)) return add(k, row, p, ours, theirs, alt, alt, ['input: PyJHora\'s geometric longitude lies across a division boundary from the app\'s apparent one'], `app ${c.sid[p].toFixed(5)} PyJHora ${x.pos[i].toFixed(5)} (${dL.toFixed(1)}")`, 'explained');
    // PyJHora gives the 45 virupas of moolatrikona for the whole sign, the app (BPHS, Raman) only inside its degree range
    const MT = { Sun: [4, 0, 20], Moon: [1, 3, 30], Mars: [0, 0, 12], Mercury: [5, 15, 20], Jupiter: [8, 0, 10], Venus: [6, 0, 15], Saturn: [10, 0, 20] }[p];
    const L = x.pos[i], deg = rev(L) % 30;
    if (k === 'sapta' && sgn(L) === MT[0] && !(deg >= MT[1] && deg < MT[2]) && [30, 22.5, 15, 7.5, 3.75, 1.875].some(v => near(theirs - alt, 45 - v, 0.011)))
      return add(k, row, p, ours, theirs, null, alt, ['PyJHora: moolatrikona for the whole sign, not only its degrees'], `${p} at ${deg.toFixed(2)}° of the moolatrikona sign`, 'explained');
    add(k, row, p, ours, theirs, null, alt, [], '', 'bad');
  });

  // --- Dig: PyJHora takes the arc to the powerless bhava madhya without reducing arcs above 180° ---
  P.forEach((p, i) => {
    const pw = [3, 9, 3, 6, 6, 9, 0][i], arc = Math.abs(x.bm[pw] - x.pos[i]), redo = r2(arc / 3), classic = Math.abs(angd(x.pos[i], x.bm[pw])) / 3;
    const ours = sp[p].dig, theirs = row.dig[i];
    if (near(ours, theirs, TOL.dig)) return add('dig', row, p, ours, theirs, redo, classic, [], '', 'agree');
    const ok = near(redo, theirs, 0.011) && near(classic, ours, TOL.dig) && arc > 180;
    add('dig', row, p, ours, theirs, redo, classic, ['PyJHora: arc above 180° not taken from 360°'], `arc ${arc.toFixed(2)}°`, ok ? 'explained' : 'bad');
  });

  // --- Nathonnatha: strength from the time of birth to local midnight and noon ---
  {
    const noon = (x.srise + x.pset) / 2;            // midway between last sunset and this sunrise, plus 12 hours
    let tn = Math.abs(x.tobh - noon); if (tn > 12) tn = 24 - tn;
    const tdiffPy = x.tobh < 12 ? (x.tobh - x.mnhl) * 5 : (24 + x.mnhl - x.tobh) * 5;
    const flip = noon < 12, split = (x.tobh < 12) !== (x.tobh < noon), wrap = x.tobh < noon - 12 || x.tobh > noon + 12;
    P.forEach((p, i) => {
      const day = ['Sun', 'Jupiter', 'Venus'].includes(p), redo = p === 'Mercury' ? 60 : r2(day ? tdiffPy : 60 - tdiffPy);
      const classic = p === 'Mercury' ? 60 : day ? 5 * (12 - tn) : 5 * tn, ours = sp[p].natho, theirs = row.natho[i];
      if (near(ours, theirs, TOL.natho)) return add('natho', row, p, ours, theirs, redo, classic, [], '', 'agree');
      const why = [];
      if (flip) why.push('PyJHora: local midnight before 0:00 by the clock is turned into a time after 0:00');
      if (split) why.push('PyJHora: forenoon and afternoon split at 12:00 by the clock, not at local noon');
      if (wrap) why.push('PyJHora: time before local midnight not wrapped');
      const ok = near(redo, theirs, 0.011) && near(classic, ours, TOL.natho) && why.length > 0;
      add('natho', row, p, ours, theirs, redo, classic, why, `birth ${x.tobh.toFixed(3)} h, local noon ${noon.toFixed(3)} h, PyJHora midnight ${x.mnhl.toFixed(3)} h`, ok ? 'explained' : 'bad');
    });
  }

  // --- Paksha ---
  {
    const el = rev(x.pos[1] - x.pos[0]), pk = el > 180 ? 360 - el : el, pb = r2(Math.abs(x.pos[0] - x.pos[1]) / 3);
    P.forEach((p, i) => {
      let redo = malPy.has(p) ? r2(60 - pb) : pb; if (p === 'Moon') redo *= 2;
      let classic = p === 'Moon' || benC.has(p) ? pk / 3 : 60 - pk / 3; if (p === 'Moon') classic *= 2;
      const elA = rev(c.sid.Moon - c.sid.Sun), pkA = elA > 180 ? 360 - elA : elA;
      let classicA = p === 'Moon' || benA.has(p) ? pkA / 3 : 60 - pkA / 3; if (p === 'Moon') classicA *= 2;
      const ours = sp[p].paksha, theirs = row.paksha[i];
      if (near(ours, theirs, TOL.paksha)) return add('paksha', row, p, ours, theirs, redo, classic, [], '', 'agree');
      const why = [];
      if (Math.abs(x.pos[0] - x.pos[1]) > 180) why.push('PyJHora: Sun-Moon distance above 180° not taken from 360°');
      if (p === 'Moon' && malPy.has('Moon')) why.push('PyJHora: waning Moon given the malefic value (the app and Raman: the Moon always takes the benefic value, doubled)');
      if (p === 'Mercury') why.push(...mercWhy);
      const ok = near(redo, theirs, 0.021) && near(classicA, ours, 1e-6) && why.length > 0 && (near(classic, ours, TOL.paksha) || (p === 'Mercury' && mercWhy.some(w => w.startsWith('input'))));
      add('paksha', row, p, ours, theirs, redo, classic, why, `Sun ${x.pos[0].toFixed(3)} Moon ${x.pos[1].toFixed(3)}`, ok ? 'explained' : 'bad');
    });
  }

  // --- Tribhaga, Abda, Vara, Ayana: compared directly ---
  for (const k of ['tribhaga', 'abda', 'vara', 'ayana']) P.forEach((p, i) => {
    const ours = sp[p][k], theirs = row[k][i];
    add(k, row, p, ours, theirs, null, null, [], '', near(ours, theirs, TOL[k] ?? 0.01) ? 'agree' : 'bad');
  });

  // --- Masa: lord of Raman's 30-day month, counted for the Vedic day (from sunrise) ---
  {
    const before = x.tobh < x.srise, lordPy = PY_ABDA[(Math.floor(x.ahar / 30) * 2 + 1) % 7], lordC = PY_ABDA[(Math.floor((x.ahar - (before ? 1 : 0)) / 30) * 2 + 1) % 7];
    P.forEach((p, i) => {
      const ours = sp[p].masa, theirs = row.masa[i], redo = i === lordPy ? 30 : 0, classic = i === lordC ? 30 : 0;
      if (near(ours, theirs, 0.01)) return add('masa', row, p, ours, theirs, redo, classic, [], '', 'agree');
      const ok = redo === theirs && classic === ours && before;
      add('masa', row, p, ours, theirs, redo, classic, ['birth before sunrise: the Vedic day (app, Raman) is still the previous date; PyJHora counts the calendar date'], `birth ${x.tobh.toFixed(3)} h, sunrise ${x.srise.toFixed(3)} h`, ok ? 'explained' : 'bad');
    });
  }

  // --- Hora: 60-minute horas from sunrise, the first one ruled by the lord of the weekday ---
  {
    let day = x.vaara, t = x.tobh; if (t < x.srise) { day = (day + 6) % 7; t += 24; }
    const lordPy = P[PY_HORA[(Math.floor(t - x.srise) + day + 1) % 7]];
    // classical hora from each program's own sunrise (the app: upper limb with refraction by default; PyJHora: disc centre
    // without refraction, swe.BIT_HINDU_RISING); the Vedic day and its weekday begin at that sunrise
    const fr = A.localDay(c.jd, lat, lon, tz, c.sunrise, c.sunset), rl = A.jdToLocal(fr.rise + 1e-4, tz);
    const wdA = weekdayOf(rl.y, rl.m, rl.d, false), nA = Math.floor((c.jd - fr.rise) * 24), lordC = CHALDEAN[(CHALDEAN.indexOf(WEEK[wdA]) + nA) % 7];
    const before = x.tobh < x.srise, wdH = weekdayOf(y, m, d, before), n = Math.floor((before ? x.tobh + 24 : x.tobh) - x.srise);
    const lordCpy = CHALDEAN[(CHALDEAN.indexOf(WEEK[wdH]) + n) % 7], civilWd = weekdayOf(y, m, d, false);
    const riseGap = ((fr.rise - A.localToJd(y, m, d, 0, 0, 0, tz)) * 24 + (before ? 24 : 0) - x.srise) * 60;
    P.forEach((p, i) => {
      const ours = sp[p].hora, theirs = row.hora[i], redo = p === lordPy ? 60 : 0, classic = p === lordC ? 60 : 0;
      if (near(ours, theirs, 0.01)) return add('hora', row, p, ours, theirs, redo, classic, [], '', 'agree');
      const why = [];
      if (lordPy !== lordCpy) why.push('PyJHora: the hora count does not start from the lord of the weekday (its first hora of a Sunday is Jupiter\'s)');
      if (lordPy !== lordCpy && x.vaara !== civilWd) why.push('PyJHora: its weekday changes at local noon (Julian day number)');
      if (lordCpy !== lordC) why.push('input: sunrise convention (PyJHora uses the disc centre without refraction, the app the upper limb with refraction by default) puts the birth in the neighbouring hora');
      const ok = redo === theirs && classic === ours && why.length > 0;
      add('hora', row, p, ours, theirs, redo, classic, why, `weekday ${WEEK[wdA]}, hora ${nA + 1} after sunrise: classical ${lordC}, PyJHora ${lordPy}; PyJHora's sunrise ${(-riseGap).toFixed(1)} min after the app's`, ok ? 'explained' : 'bad');
    });
  }

  // --- Chesta: (seeghrochcha - average of mean and true longitude) / 3, the arc reduced to 180° ---
  P.forEach((p, i) => {
    if (p === 'Sun' || p === 'Moon') {          // inside Kala bala (Ayana, Paksha doubled): Chesta row 0 in the app (Raman)
      const ours = sp[p].chesta, theirs = row.chesta[i];
      return add('chesta', row, p, ours, theirs, null, null, [], '', near(ours, 0, 1e-9) && near(theirs, 0, 1e-9) ? 'agree' : 'bad');
    }
    const inner = p === 'Mercury' || p === 'Venus', seeg = inner ? x.mean[i] : x.sunMean, mean = inner ? x.sunMean : x.mean[i], tru = x.pos[i];
    const naive = 0.5 * (tru + mean), redo = r2(Math.abs(seeg - naive) / 3);
    const circ = rev(mean + angd(tru, mean) / 2); let ckC = rev(seeg - circ); if (ckC > 180) ckC = 360 - ckC; const classic = ckC / 3;
    const ours = sp[p].chesta, theirs = row.chesta[i];
    // the app's own inputs, tropical, made sidereal with the chart's ayanamsa
    const ay = rev(A.positions(c.jd, c.input.nodeMode).trop.Sun - c.sid.Sun), q = sp[p].ckIn;
    const dS = angd(q.seeg - ay, seeg), dM = angd(q.mean - ay, mean), dT = angd(q.true - ay, tru);
    const bound = (Math.abs(dS) + Math.abs(dM) / 2 + Math.abs(dT) / 2) / 3 + 0.02;
    // the classical formula on the app's own inputs must give the app's number exactly, and those inputs must be the modern
    // mean longitudes (checked against Meeus)
    const circA = rev(q.mean + angd(q.true, q.mean) / 2); let ckA = rev(q.seeg - circA); if (ckA > 180) ckA = 360 - ckA; const classicA = ckA / 3;
    const jde = c.jd + A.deltaT(c.jd) / 86400, own = inner ? q.seeg : q.mean, sunM = inner ? q.mean : q.seeg;
    meeusGap[p] = Math.max(meeusGap[p] || 0, Math.abs(angd(own, meeusMean(p, jde)))); meeusGap.Sun = Math.max(meeusGap.Sun || 0, Math.abs(angd(sunM, meeusMean('Sun', jde))));
    const tg = tableGap[p] = tableGap[p] || [Infinity, -Infinity], ownGap = inner ? dS : dM; tg[0] = Math.min(tg[0], ownGap); tg[1] = Math.max(tg[1], ownGap);
    const sg = tableGap.Sun = tableGap.Sun || [Infinity, -Infinity], sunGap = inner ? dM : dS; sg[0] = Math.min(sg[0], sunGap); sg[1] = Math.max(sg[1], sunGap);
    const details = `PyJHora inputs: seeghrochcha ${seeg.toFixed(3)}, mean ${mean.toFixed(3)}, true ${tru.toFixed(3)}; app (sidereal): ${rev(q.seeg - ay).toFixed(3)}, ${rev(q.mean - ay).toFixed(3)}, ${rev(q.true - ay).toFixed(3)}; mean-table difference ${dS.toFixed(2)}° / ${dM.toFixed(2)}°`;
    if (!near(classicA, ours, 1e-9)) return add('chesta', row, p, ours, theirs, redo, classic, [], 'app arithmetic differs from the classical formula on its own inputs', 'bad');
    if (near(ours, theirs, TOL.chesta)) return add('chesta', row, p, ours, theirs, redo, classic, [], '', 'agree');
    const why = [];
    if (Math.abs(tru - mean) > 180) why.push('PyJHora: mean and true longitude averaged straight across 0° Aries (the shorter arc gives the other side of the circle)');
    if (Math.abs(seeg - naive) > 180) why.push('PyJHora: Chesta kendra above 180° not taken from 360°');
    if (!why.length) why.push('input: PyJHora\'s mean longitudes (its Ujjain 1900 epoch tables) differ from the modern mean longitudes the app uses');
    const ok = near(redo, theirs, 0.011) && near(classic, ours, bound);
    add('chesta', row, p, ours, theirs, redo, classic, why, details, ok ? 'explained' : 'bad');
    chestaRows.push(`${y}-${String(m).padStart(2, '0')}-${String(d).padStart(2, '0')} ${hh}:${String(mi).padStart(2, '0')} (UTC${tz >= 0 ? '+' : ''}${tz}) ${lat},${lon} ${p.padEnd(7)} app ${ours.toFixed(2).padStart(5)}  PyJHora ${String(theirs).padStart(5)}  redone ${redo.toFixed(2).padStart(5)}  classical from PyJHora's inputs ${classic.toFixed(2).padStart(5)} (allowed for inputs ±${bound.toFixed(2)})  ${ok ? why.join(' + ') : 'UNEXPLAINED'}\n      ${details}`);
  });

  // --- Drik: (benefic aspects - malefic aspects) / 4 ---
  P.forEach((p, i) => {
    let bP = 0, mP = 0, bC = 0, mC = 0, overflow = false;
    P.forEach((q, j) => {
      const angPy = r2(rev(x.rasi[i] - x.rasi[j])), vPy = r2(drishti(angPy, q, false));
      if (benPy.has(q)) bP += vPy; if (malPy.has(q)) mP += vPy;
      if (q !== p) { const vC = drishti(Lpy[p] - Lpy[q], q, true); if (benC.has(q)) bC += vC; else mC += vC; if (vPy > 60 && (benPy.has(q) || malPy.has(q))) overflow = true; }
    });
    let bA = 0, mA = 0; P.forEach(q => { if (q !== p) { const v = drishti(c.sid[p] - c.sid[q], q, true); if (benA.has(q)) bA += v; else mA += v; } });
    const redo = r2((bP - mP) / 4), classic = (bC - mC) / 4, classicA = (bA - mA) / 4, ours = sp[p].drik, theirs = row.drik[i];
    if (near(ours, theirs, TOL.drik)) return add('drik', row, p, ours, theirs, redo, classic, [], '', 'agree');
    const why = [];
    if (overflow) why.push('PyJHora: special aspect added above the full aspect of 60 virupas');
    const diffBen = P.filter(q => q !== p && (benPy.has(q) !== benC.has(q) || (!benPy.has(q) && !malPy.has(q))));
    if (diffBen.length) why.push(`benefic or malefic: ${diffBen.map(q => `${q} (PyJHora ${benPy.has(q) ? 'benefic' : malPy.has(q) ? 'malefic' : 'neither'}, classical ${benC.has(q) ? 'benefic' : 'malefic'})`).join(', ')}`);
    if (diffBen.includes('Mercury') || benC.has('Mercury') !== benA.has('Mercury')) why.push(...mercWhy);
    const ok = near(redo, theirs, 0.03) && near(classicA, ours, 0.01) && why.length > 0 && (near(classic, ours, TOL.drik) || mercWhy.some(w => w.startsWith('input')));
    add('drik', row, p, ours, theirs, redo, classic, why, '', ok ? 'explained' : 'bad');
  });
}

const out = [];
out.push(`PyJHora (git 6fca1477) against the app on ${ref.length} random charts, 1952-2049, 55°S to 60°N; ${P.length} planets each.`);
out.push('A value agrees within the tolerance, or is explained (PyJHora\'s own arithmetic redone from its own inputs gives its number,');
out.push('the classical rule from the same inputs gives the app\'s number, and the step between them is named), or is UNEXPLAINED.\n');
let unexplained = 0;
for (const k of K) {
  const st = stat[k], ex = Object.values(st.why).reduce((a, b) => a + b, 0); unexplained += st.bad.length;
  out.push(`${k.padEnd(9)} ${String(st.n).padStart(4)} values: ${st.agree} agree, ${ex} explained, ${st.bad.length} unexplained${TOL[k] ? ` (tolerance ${TOL[k]})` : ''}`);
  for (const [w, n] of Object.entries(st.why).sort((a, b) => b[1] - a[1])) out.push(`            ${String(n).padStart(4)} × ${w}`);
  for (const b of st.bad.slice(0, 5)) out.push(`            UNEXPLAINED ${b}`);
}
out.push(`\nMercury benefic or malefic, PyJHora against the app: ${mercAgree}/${ref.length} agree. The others:`);
out.push(...mercNote.map(n => '  ' + n));
unexplained += mercNote.filter(n => n.includes('UNEXPLAINED')).length;
out.push('\nChesta inputs. The app\'s mean longitudes against Meeus (Astronomical Algorithms, Table 31.A), largest difference:');
out.push('  ' + Object.entries(meeusGap).map(([p, v]) => `${p} ${v.toFixed(3)}°`).join(', '));
out.push('PyJHora\'s mean longitudes minus the app\'s (both sidereal, Lahiri), range over the 200 charts:');
out.push('  ' + Object.entries(tableGap).map(([p, [a, b]]) => `${p} ${a.toFixed(2)}° to ${b.toFixed(2)}°`).join(', '));
out.push('  (Raman\'s worked example uses tables like PyJHora\'s; the app keeps the modern values, so Mercury and Venus can differ from him.)');
out.push(`\nEvery Chesta value that does not agree (${chestaRows.length}):`);
out.push(...chestaRows.map(s => '  ' + s));
out.push(`\n${unexplained ? unexplained + ' values UNEXPLAINED' : 'Every difference explained.'} Full list: logs/jhora_shadbala_cases.csv`);
if (process.env.KRM_MUTATE !== '1') {
  fs.writeFileSync(path.join(__dirname, 'logs', 'jhora_shadbala_cases.csv'), csv.join('\n') + '\n');
  fs.writeFileSync(path.join(__dirname, 'logs', 'jhora_shadbala_compare.txt'), out.join('\n') + '\n');
}
console.log(out.filter(l => !l.startsWith('  ') || l.includes('UNEXPLAINED')).join('\n'));
if (strict && unexplained) process.exit(1);
