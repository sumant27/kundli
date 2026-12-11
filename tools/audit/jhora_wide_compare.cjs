// The app against PyJHora (git 6fca1477) on 240 charts: 200 random ones (1900-2099, 60°S to 60°N) and 40 picked at
// boundaries (the Moon 0.01°-0.05° inside or past a nakshatra edge, the lagna inside or past a sign edge).
// Compared: positions, all fifteen divisional charts D2-D60, Vimshottari antardashas, Yogini, Ashtottari, Shodashottari and
// Dwadashottari dashas, Chara dasha (two schools), panchang with sunrise and sunset, Ashtakavarga, chara karakas, arudha padas.
// A value agrees; or it is explained only when the app's own calculation, run on PyJHora's own longitudes, gives PyJHora's
// answer (PyJHora uses geometric positions, the app apparent ones, about 20" apart, so a body right at an edge can fall on
// the other side), or the app's arithmetic with PyJHora's named convention gives PyJHora's answer; or it is UNEXPLAINED.
// Writes logs/jhora_wide_compare.txt. --strict: exit 1 if anything is unexplained. Data: logs/jhora_wide.json (jhora_wide_ref.py).
const fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', '..', 'index.html'), 'utf8');
const cut = (a, b) => { const i = html.indexOf(a), j = html.indexOf(b, i); if (i < 0 || j < i) throw new Error('missing ' + a); return html.slice(i, j); };
const A = new Function(cut('const Astro = (() => {', "if (typeof module !== 'undefined') module.exports = Astro;") + '; return Astro;')();
const X = new Function('A', cut('// ---------- calculations', 'function doshas(') + '\n' + cut('// Ashtottari (108 years)', '// South Indian ten porutham') + '; return { ashtottari, shodashottari, dwadashottari, charaDasha, arudhaPadas, jaiminiLord, jmDignity };')(A);
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'logs', 'jhora_wide.json'), 'utf8'));
const strict = process.argv.includes('--strict');
if (process.env.KRM_MUTATE === '1') { const v = A.varga; A.varga = (L, n) => n === 9 && L > 100 && L < 110 ? (v(L, n) + 1) % 12 : v(L, n); A.vargaTable = c => { const o = {}; for (const n of A.VARGAS) { o[n] = { lagna: A.varga(c.ascSid, n) }; for (const p of A.ALL) o[n][p] = A.varga(c.sid[p], n); } return o; }; }

const PL = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu'];
// Jaimini: savya (odd-footed) signs count forward; PyJHora's dignity table (const.house_strengths_of_planets: 4 exalted, 0 debilitated)
const SAVYA = [0, 1, 2, 6, 7, 8], CO = { 7: ['Mars', 'Ketu'], 10: ['Saturn', 'Rahu'] };
const PY_DIG = { Sun: [4, 1, 2, 2, 5, 2, 0, 3, 3, 1, 1, 3], Moon: [2, 4, 3, 5, 3, 3, 2, 0, 2, 2, 2, 2], Mars: [5, 2, 1, 0, 3, 1, 2, 5, 3, 4, 2, 3], Mercury: [2, 3, 5, 1, 3, 5, 3, 2, 2, 2, 2, 0],
  Jupiter: [3, 1, 1, 4, 3, 1, 1, 3, 5, 0, 2, 5], Venus: [2, 5, 3, 1, 1, 0, 5, 2, 3, 3, 3, 4], Saturn: [0, 3, 3, 1, 1, 3, 4, 1, 2, 5, 5, 2], Rahu: [1, 4, 4, 1, 1, 3, 3, 0, 0, 3, 1, 3], Ketu: [1, 0, 0, 1, 1, 3, 3, 4, 4, 3, 1, 3] };
const yrsFor = (s, ls) => ls === s ? 12 : SAVYA.includes(s) ? (ls - s + 12) % 12 : (s - ls + 12) % 12;
const SIGNS = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo', 'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'];
const rev = x => ((x % 360) + 360) % 360, arcsec = (a, b) => Math.abs(((a - b + 540) % 360) - 180) * 3600, sgn = L => Math.floor(rev(L) / 30);
const local = (Y, M, D, H, tz) => A.localToJd(Y, M, D, 0, 0, 0, tz) + H / 24;
const PARTS = ['positions', 'varga', 'vimshottari', 'yogini', 'ashtottari', 'shodashottari', 'dwadashottari', 'chara', 'panchang', 'sunrise', 'ashtakavarga', 'karakas', 'arudhas'];
const st = {}; PARTS.forEach(k => st[k] = { n: 0, agree: 0, why: {}, bad: [], skip: 0 });
const tally = (k, verdict, why, note) => { const s = st[k]; s.n++; if (verdict === 'agree') s.agree++; else if (verdict === 'skip') s.skip++; else if (verdict === 'explained') s.why[why] = (s.why[why] || 0) + 1; else s.bad.push(note); };
const maxPos = {}; let edgeMax = 0;
// Ashtottari as PyJHora does it, without Abhijit: Saturn's 10 years shared by Purva Ashadha, Uttara Ashadha and Shravana
const AO = [['Sun', 6], ['Moon', 15], ['Mars', 8], ['Mercury', 17], ['Saturn', 10], ['Jupiter', 19], ['Rahu', 12], ['Venus', 21]];
const AO_G = [[5, 6, 7, 8], [9, 10, 11], [12, 13, 14, 15], [16, 17, 18], [19, 20, 21], [22, 23, 24], [25, 26, 0, 1], [2, 3, 4]];
function aoPlain(L, jd) {
  const NK = 40 / 3, nk = Math.min(26, Math.floor(rev(L) / NK)), g = AO_G.findIndex(x => x.includes(nk)), part = AO_G[g].indexOf(nk), n = AO_G[g].length, f = (rev(L) - nk * NK) / NK;
  let t0 = jd - (part + f) * AO[g][1] / n * A.YR; const out = [];
  for (let k = 0; k < 16; k++) { const [p, y] = AO[(g + k) % 8]; out.push({ lord: p, start: t0 }); t0 += y * A.YR; }
  return out;
}
const kinds = {};

const LIMIT = +process.env.KRM_LIMIT || Infinity;   // the self-test runs on fewer charts
for (const [name, r] of Object.entries(ref.charts).slice(0, LIMIT)) {
  kinds[r.kind] = (kinds[r.kind] || 0) + 1;
  const [y, m, d, hh, mm, lat, lon, tz] = r.in, inp = { y, m, d, hh, mm, ss: 0, tz, lat, lon, name };
  // PyJHora: true nodes and the centre of the Sun's disc for sunrise; the app offers both settings
  const c = A.makeChart({ ...inp, nodeMode: 'mean' }), ct = A.makeChart({ ...inp, nodeMode: 'true' }), cc = A.makeChart({ ...inp, nodeMode: 'mean', rise: 'center' });
  A.setRiseMode('visible');
  const Lpy = {}; for (const [p, s, l] of r.pos) Lpy[p === 'L' ? 'L' : PL[+p]] = s * 30 + l;
  const mine = p => p === 'L' ? c.ascSid : (['Rahu', 'Ketu'].includes(p) ? ct : c).sid[p];
  // the app's own calculation on PyJHora's longitudes
  const onPy = base => Object.assign({}, base, { sid: Object.assign({}, base.sid, Object.fromEntries(PL.map(p => [p, Lpy[p]]))), ascSid: Lpy.L, lagna: sgn(Lpy.L) });
  const cPy = onPy(c), ctPy = onPy(ct);

  // positions
  // PyJHora gives geometric positions, the app apparent ones: they differ by the aberration (about 20.5") plus the planet's own
  // motion during the light time (up to 0.0098 days for Mercury and Venus, 0.0156 for Mars, 0.037 for Jupiter, 0.064 for Saturn)
  const LT = { Sun: 0.0059, Moon: 0.00002, Mars: 0.0156, Mercury: 0.0098, Jupiter: 0.037, Venus: 0.0098, Saturn: 0.064, Rahu: 0, Ketu: 0 };
  const spd = A.proDetails(c).planets;
  for (const p of ['L', ...PL]) {
    const e = arcsec(mine(p), Lpy[p]), lim = p === 'L' ? 60 : 25 + Math.abs((spd[p] && spd[p].speed) || 0) * LT[p] * 3600; maxPos[p] = Math.max(maxPos[p] || 0, e);
    if (e < 60) tally('positions', 'agree');
    else if (e < lim) tally('positions', 'explained', `PyJHora's geometric and the app's apparent position: ${p} moving ${Math.abs(spd[p].speed).toFixed(2)}°/day, aberration and light time allow up to ${lim.toFixed(0)}"`);
    else tally('positions', 'bad', '', `${name} ${p} ${e.toFixed(1)}" (allowed ${lim.toFixed(0)}")`);
  }
  // divisional charts
  const vt = A.vargaTable(c), vtt = A.vargaTable(ct);
  for (const f in r.varga) for (const [p, s] of r.varga[f]) {
    const body = p === 'L' ? 'L' : PL[+p], my = p === 'L' ? vt[f].lagna : (+p >= 7 ? vtt : vt)[f][body];
    if (my === s) { tally('varga', 'agree'); continue; }
    if (A.varga(Lpy[body], +f) === s) { edgeMax = Math.max(edgeMax, arcsec(mine(body), Lpy[body])); tally('varga', 'explained', 'input: the body stands right at a division edge (the two programs\' longitudes, under a minute of arc apart, lie on its two sides); the app\'s rule on PyJHora\'s longitude gives PyJHora\'s sign'); }
    else tally('varga', 'bad', '', `${name} D${f} ${body}: app ${my}, PyJHora ${s}`);
  }
  // dashas: dates within half a day; otherwise the app's own dasha from PyJHora's Moon must give PyJHora's dates
  const vimList = v => { const a = []; for (const md of v.periods) for (const ad of md.ads) a.push([md.lord, ad.lord, ad.start]); return a; };
  const nakList = list => { const a = []; for (const md of list) for (const ad of md.ads) a.push([md.lord, ad.lord, ad.start]); return a; };
  const cmpAds = (part, rows, mineAds, pyAds) => rows.slice(0, 30).forEach(([[a, b], [Y, M, D, H]]) => {
    const jd = local(Y, M, D, H, tz), find = list => list.find(x => x[0] === PL[a] && x[1] === PL[b] && Math.abs(x[2] - jd) < 400);
    const hit = find(mineAds);
    if (hit && Math.abs(hit[2] - jd) < 0.5) return tally(part, 'agree');
    const h2 = find(pyAds);
    if (h2 && Math.abs(h2[2] - jd) < 0.5) return tally(part, 'explained', `input: the Moon is ${arcsec(c.sid.Moon, Lpy.Moon).toFixed(0)}" apart in the two programs; from PyJHora's Moon the app gives PyJHora's dates`);
    tally(part, 'bad', '', `${name} ${part} ${PL[a]}-${PL[b]} ${hit ? (hit[2] - jd).toFixed(2) + ' d' : 'missing'}`);
  });
  cmpAds('vimshottari', r.vim[1], vimList(c.vimshottari), vimList(A.vimshottari(Lpy.Moon, c.jd, 135)));
  cmpAds('shodashottari', r.sho, nakList(X.shodashottari(c)), nakList(X.shodashottari(cPy)));
  cmpAds('dwadashottari', r.dwa, nakList(X.dwadashottari(c)), nakList(X.dwadashottari(cPy)));
  const mdStarts = rows => { const s = []; let prev = null; for (const [[mdI], [Y, M, D, H]] of rows) if (mdI !== prev) { s.push([mdI, local(Y, M, D, H, tz)]); prev = mdI; } return s.slice(1, 6); };
  const cmpMds = (part, rows, list, listPy) => mdStarts(rows).forEach(([mdI, jd]) => {
    const find = l => l.find(x => Math.abs(x.start - jd) < 3), hit = find(list);
    if (hit && hit.lord === PL[mdI] && Math.abs(hit.start - jd) < 0.5) return tally(part, 'agree');
    const h2 = find(listPy);
    if (h2 && h2.lord === PL[mdI] && Math.abs(h2.start - jd) < 0.5) return tally(part, 'explained', `input: the Moon is ${arcsec(c.sid.Moon, Lpy.Moon).toFixed(0)}" apart in the two programs; from PyJHora's Moon the app gives PyJHora's dates`);
    tally(part, 'bad', '', `${name} ${part} ${PL[mdI]} ${hit ? hit.lord + ' ' + (hit.start - jd).toFixed(2) + ' d' : 'missing'}`);
  });
  cmpMds('yogini', r.yog, c.yogini, A.yogini(Lpy.Moon, c.jd, 135));
  // Ashtottari: the app gives Abhijit its own share in Saturn's group (Purva Ashadha, Uttara Ashadha, Shravana), PyJHora does not
  if ([19, 20, 21].includes(c.moonNak.index)) {
    const mineAo = X.ashtottari(c), plain = aoPlain(c.sid.Moon, c.jd);
    mdStarts(r.ao).forEach(([mdI, jd]) => {
      const find = l => l.find(x => Math.abs(x.start - jd) < 3), hit = find(mineAo), h2 = find(plain);
      if (hit && hit.lord === PL[mdI] && Math.abs(hit.start - jd) < 0.5) tally('ashtottari', 'agree');
      else if (h2 && h2.lord === PL[mdI] && Math.abs(h2.start - jd) < 0.5) tally('ashtottari', 'explained', 'Abhijit: the app gives Abhijit its own quarter of Saturn\'s 10 years (Moon in Purva Ashadha, Uttara Ashadha or Shravana); without it, the app\'s arithmetic gives PyJHora\'s dates');
      else tally('ashtottari', 'bad', '', `${name} ashtottari ${PL[mdI]}`);
    });
  } else cmpMds('ashtottari', r.ao, X.ashtottari(c), X.ashtottari(cPy));
  // Chara dasha, both schools
  // PyJHora 'PVN_RAO' against the app's K.N. Rao / P.V.R. method (no year added or taken), PyJHora 'KN_RAO' (which adds a year for
  // an exalted lord and takes one for a debilitated lord) against the app's 'adj' method, which does the same
  for (const [rk, school] of [['chara', 'knrao'], ['charaKn', 'adj']]) {
    const mineC = X.charaDasha(ct, school).filter(x => x.years > 0), theirs = r[rk].filter(x => x[2] > 0);
    theirs.slice(0, 12).forEach(([[s], , yrs], i) => {
      const m = mineC[i];
      if (m && m.sign === s && Math.abs(m.years - yrs) < 0.01) return tally('chara', 'agree');
      // which lord, which longitude and which year rule give PyJHora's number? each reason found is a checked one
      const L = X.jaiminiLord(s, ct, school), found = [];
      for (const q of CO[s] || [A.SIGN_LORD[s]]) for (const src of ['app', 'pyjhora']) for (const adj of school === 'adj' ? ['app', 'pyjhora'] : ['none']) {
        const qs = src === 'app' ? ct.planets[q].sign : sgn(Lpy[q]);
        let y = yrsFor(s, qs);
        if (adj === 'app') { const dg = X.jmDignity(ct, q); y += dg === 'exalted' ? 1 : dg === 'debilitated' ? -1 : 0; }
        if (adj === 'pyjhora') { const code = PY_DIG[q][qs]; y += code === 4 ? 1 : code === 0 ? -1 : 0; }
        if (m && m.sign === s && y === yrs) {
          const why = [];
          if (q !== L) why.push(`stronger co-lord of ${SIGNS[s]}: the two programs use different tie-break lists (the app: more planets with it, support from Jupiter, Mercury and the sign lord, exaltation, sign type, further advanced; PyJHora's list ends with the co-lord giving more years); the app takes ${L}, PyJHora ${q}`);
          if (src === 'pyjhora' && ct.planets[q].sign !== qs) why.push(`input: ${q} at ${rev(ct.sid[q]).toFixed(4)}° in the app and ${rev(Lpy[q]).toFixed(4)}° in PyJHora, on two sides of a sign edge`);
          if (adj === 'pyjhora' && q === 'Mercury' && qs === 5) why.push('Mercury in Virgo: PyJHora counts it as its own sign, not exalted, so adds no year (the app counts the exaltation)');
          else if (adj === 'pyjhora' && school === 'adj' && CO[s] && ct.planets[CO[s][0]].sign === s && ct.planets[CO[s][1]].sign === s) why.push(`both co-lords in ${SIGNS[s]}: the app gives 12 years, PyJHora adds a year for ${q}'s exaltation`);
          else if (adj === 'pyjhora' && src === 'app' && PY_DIG[q][qs] !== (X.jmDignity(ct, q) === 'exalted' ? 4 : X.jmDignity(ct, q) === 'debilitated' ? 0 : -1)) why.push(`dignity of ${q} in ${SIGNS[qs]} differs between the two tables`);
          if (why.length) found.push(why.join(' + '));
        }
      }
      if (found.length) tally('chara', 'explained', found[0]);
      else tally('chara', 'bad', '', `${name} ${school} #${i}: app ${m && SIGNS[m.sign] + ' ' + m.years}, PyJHora ${SIGNS[s]} ${yrs}`);
    });
  }
  // panchang
  {
    const pc = c.panchang, nk = L => [Math.floor(rev(L) / (40 / 3)) + 1, Math.floor((rev(L) % (40 / 3)) / (10 / 3)) + 1];
    const mineP = [pc.tithi, c.moonNak.index + 1, c.moonNak.pada, pc.yoga, pc.karana, pc.weekday], theirs = [r.tithi[0], r.nak[0], r.nak[1], r.yoga[0], r.karana[0], r.vaara];
    const pp = A.panchang(cPy.sid, c.jd, tz, c.sunrise), onPyP = [pp.tithi, ...nk(Lpy.Moon), pp.yoga, pp.karana, pp.weekday];
    ['tithi', 'nakshatra', 'pada', 'yoga', 'karana', 'weekday'].forEach((k, i) => {
      if (mineP[i] === theirs[i]) tally('panchang', 'agree');
      else if (onPyP[i] === theirs[i]) tally('panchang', 'explained', `input: ${k} edge between the two programs' Sun and Moon longitudes`);
      else if (k === 'weekday' && cc.panchang.weekday === theirs[i]) tally('panchang', 'explained', 'input: birth between the two sunrise conventions; with the disc-centre sunrise (as PyJHora) the app gives PyJHora\'s weekday');
      else tally('panchang', 'bad', '', `${name} ${k}: app ${mineP[i]}, PyJHora ${theirs[i]}`);
    });
    const loc = jd => ((jd + tz / 24 + 0.5) % 1) * 24;
    for (const [k, jd, ref2] of [['sunrise', cc.sunrise, r.sunrise[0]], ['sunset', cc.sunset, r.sunset[0]]]) {
      const e = Math.abs(loc(jd) - ref2) * 3600;
      tally('sunrise', e < 20 ? 'agree' : 'bad', '', `${name} ${k} ${e.toFixed(0)} s`);
    }
  }
  // Ashtakavarga: Sun, Mars, Mercury, Jupiter, Saturn bindu by bindu; Moon and Venus by total (PyJHora's Moon table differs
  // in three rows and its Venus table in one from the rows printed in BPHS editions, which the app keeps)
  {
    const av = c.ashtakavarga, avPy = A.ashtakavarga(cPy.sid, Lpy.L), sum = a => a.reduce((x, y) => x + y, 0);
    for (const i of [0, 2, 3, 4, 6]) {
      if (JSON.stringify(av.bav[PL[i]]) === JSON.stringify(r.bav[i])) tally('ashtakavarga', 'agree');
      else if (JSON.stringify(avPy.bav[PL[i]]) === JSON.stringify(r.bav[i])) tally('ashtakavarga', 'explained', 'input: a body right at a sign edge; on PyJHora\'s longitudes the app gives PyJHora\'s bindus');
      else tally('ashtakavarga', 'bad', '', `${name} ${PL[i]}`);
    }
    for (const [p, i, t] of [['Moon', 1, 49], ['Venus', 5, 52]]) tally('ashtakavarga', sum(av.bav[p]) === t && sum(r.bav[i]) === t ? 'agree' : 'bad', '', `${name} ${p} total`);
    tally('ashtakavarga', sum(av.sav) === 337 && sum(r.sav) === 337 ? 'agree' : 'bad', '', `${name} sav total`);
  }
  // chara karakas (eight, with Rahu) and arudha padas
  {
    const order = ['AK', 'AmK', 'BK', 'MK', 'PiK', 'PK', 'GK', 'DK'], kk = ch => { const dd = A.proDetails(ch); return order.map(k => Object.keys(dd.planets).find(p => dd.planets[p].karaka8 === k)); };
    const theirs = r.karakas.map(i => PL[i]);
    if (JSON.stringify(kk(ct)) === JSON.stringify(theirs)) tally('karakas', 'agree');
    else if (JSON.stringify(kk(ctPy)) === JSON.stringify(theirs)) tally('karakas', 'explained', 'input: two bodies within a few seconds of arc of the same degree in their signs; on PyJHora\'s longitudes the app gives PyJHora\'s order');
    else tally('karakas', 'bad', '', `${name} karakas app ${kk(ct).join(' ')} PyJHora ${theirs.join(' ')}`);
    const ap = ch => { const a = X.arudhaPadas(ch, 'pvr'); return Array.from({ length: 12 }, (_, i) => a[i + 1]); };
    const mineA = ap(ct);
    mineA.forEach((pada, i) => {
      if (pada === r.arudha[i]) return tally('arudhas', 'agree');
      const S = (ct.lagna + i) % 12, L = X.jaiminiLord(S, ct, 'knrao'), found = [];
      for (const q of CO[S] || [A.SIGN_LORD[S]]) for (const src of ['app', 'pyjhora']) {
        const LS = src === 'app' ? ct.planets[q].sign : sgn(Lpy[q]); let pd = (LS + (LS - S + 12) % 12) % 12;
        if (pd === S || pd === (S + 6) % 12) pd = (pd + 9) % 12;
        if (pd !== r.arudha[i]) continue;
        const why = [];
        if (q !== L) why.push(`stronger co-lord of ${SIGNS[S]}: different tie-break lists (see Chara dasha); the app takes ${L}, PyJHora ${q}`);
        if (src === 'pyjhora' && ct.planets[q].sign !== LS) why.push(`input: ${q} at ${rev(ct.sid[q]).toFixed(4)}° in the app and ${rev(Lpy[q]).toFixed(4)}° in PyJHora, on two sides of a sign edge`);
        if (why.length) found.push(why.join(' + '));
      }
      if (found.length) tally('arudhas', 'explained', found[0]); else tally('arudhas', 'bad', '', `${name} pada of house ${i + 1}: app ${pada}, PyJHora ${r.arudha[i]}`);
    });
  }
}

const out = [`PyJHora (git 6fca1477) against the app on ${Math.min(LIMIT, Object.keys(ref.charts).length)} charts (${Object.entries(kinds).map(([k, v]) => `${v} ${k}`).join(', ')}).`, ''];
let bad = 0;
for (const k of PARTS) {
  const s = st[k], ex = Object.values(s.why).reduce((a, b) => a + b, 0); bad += s.bad.length;
  out.push(`${k.padEnd(14)} ${String(s.n).padStart(5)} values: ${s.agree} agree, ${ex} explained, ${s.bad.length} unexplained`);
  for (const [w, n] of Object.entries(s.why)) out.push(`                 ${String(n).padStart(4)} × ${w}`);
  for (const b of s.bad.slice(0, process.env.ALLBAD ? 999 : 8)) out.push(`                 UNEXPLAINED ${b}`);
}
out.push('', `Division-edge cases: the two programs' longitudes at most ${edgeMax.toFixed(1)}" apart.`);
out.push('', 'Largest position difference (arc seconds; PyJHora geometric, the app apparent): ' + Object.entries(maxPos).map(([p, v]) => `${p} ${v.toFixed(1)}`).join(', '));
out.push('', bad ? `${bad} values UNEXPLAINED` : 'Every difference explained.');
if (process.env.KRM_MUTATE !== '1' && LIMIT === Infinity) fs.writeFileSync(path.join(__dirname, 'logs', 'jhora_wide_compare.txt'), out.join('\n') + '\n');
console.log(out.join('\n'));
if (strict && bad) process.exit(1);
