// The words of the app on many random births: "<first> <count> <lang> <full 0|1>". Every page is written out and read back; then
//  1 a heading (subject, planet, house, yoga, dosha) has one verdict in the whole app; a stretch of time has one word everywhere
//  2 the time line of life and of every subject has no gap; "better times" lie only in green spells, "care" only in red ones, inside the ages
//  3 the yoga list, the summary, the subject pages and the report name the same yogas; strong and care points never overlap
//  4 no broken text: undefined, NaN, null, [object, an unfilled {word}, an empty sentence, a doubled word
const [f0, n0, lang, full] = (z => [+z[0], +z[1], z[2] || 'hn', +(z[3] || 0)])((__ARGS__ || '0 3 hn 1').split(' ')), U = s23(lang).U, MN = Object.values(s23(lang).MN).map(v => v[0]);
const KW = {}; for (const k in U) if (/^[a-z][gar]$/.test(k)) (KW[U[k][0]] = KW[U[k][0]] || []).push(k[0]); for (const w of MN) (KW[w] = KW[w] || []).push('m'); for (const k of ['hS', 'hM', 'hW', 'hN']) KW[s23(lang).YG[k][0]] = ['yoga'];
const TW = [...['tg', 'ta', 'tr'].map(k => U[k][0]), ...MN].sort((a, b) => b.length - a.length), reE = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), TWR = new RegExp(TW.map(reE).join('|'), 'giu'), LVW = {};
{ const WX = s23(lang).WX || {}; for (const k in WX) KW[WX[k][0]] = KW[WX[k][0]] || ['west']; for (const k of ['stS', 'stM', 'stL']) { const w = s23(lang).Y[k][0]; KW[w] = [...(KW[w] || []), 'dosh']; } }
const [APY, APN] = ['yes', 'no'].map(k => ((s23(lang).CD || {})[k] || [])[0]);
const F = {}, cnt = {}, add = (k, s) => { (F[k] = F[k] || { n: 0, eg: [] }).n++; if (F[k].eg.length < 4) F[k].eg.push(String(s).slice(0, 420)); }, tick = (k, n = 1) => { cnt[k] = (cnt[k] || 0) + n; };
const RG = /(?:\d{1,2} )?[^\s\d()–,;:›]+\.? \d{4} – (?:\d{1,2} )?[^\s\d()–,;:›]+\.? \d{4}/u, P0 = new DOMParser(), txt = e => e.textContent.replace(/\s+/g, ' ').trim();
const BAD = [/undefined/, /\bNaN\b/, /\[object/, /\{\w+\}/, /\bnull\b/, /(?<!\.)\.\.(?!\.)/, /[।۔]\./, / ,/, /\( ?\)/, /: ?\./, /;\s*[.;]/, /(?<![\p{L}\p{M}])(?!lagna|dheere|alag|kabhi)(\p{L}{4,}) \1(?![\p{L}\p{M}])/u];
if (lang !== 'en') BAD.pop();   // 'dheere dheere' and the like are right in Indian languages
if (ui !== lang) { ui = lang; applyUI(); }
// birth number i: dates 1920-2025, places up to 58 degrees, civil offsets; one in ten uses another ayanamsa, one in ten the true node
let sd = 1; const rnd = () => { sd = (sd * 1103515245 + 12345) % 2147483648; return sd / 2147483648; };
const birth = i => { sd = (i + 1) * 104729 + 7; rnd(); rnd(); rnd(); const y = 1920 + Math.floor(rnd() * 106), m = 1 + Math.floor(rnd() * 12), d = 1 + Math.floor(rnd() * 28), lat = rnd() < 0.6 ? 8 + rnd() * 27 : -50 + rnd() * 108, lon = rnd() < 0.6 ? 68 + rnd() * 29 : -180 + rnd() * 360;
  return { y, m, d, hh: Math.floor(rnd() * 24), mm: Math.floor(rnd() * 60), ss: 0, tz: lat > 7 && lon > 67 && lon < 98 && rnd() < 0.9 ? 5.5 : Math.round(lon / 15), lat, lon, nodeMode: rnd() < 0.1 ? 'true' : 'mean', ayan: rnd() < 0.1 ? ['raman', 'kp', 'yukteshwar', 'fagan'][Math.floor(rnd() * 4)] : 'lahiri', gender: rnd() < 0.5 ? 'male' : 'female' }; };
for (let i = f0; i < f0 + n0; i++) {
  const b = birth(i);
  // one birth in eight has no known time: the chart is read from the Moon sign, and the pages that need the time stay hidden
  const tu = i % 8 === 3; if (tu) { b.hh = 12; b.mm = 0; } chart = A.makeChart(b); if (tu) tuApply(chart); lastInput = { ...b, name: 'T', tu }; varsha = A.varshphal(chart, Math.max(0, Math.floor((now23() - chart.jd) / A.YR))); tr = A.transitsNow(chart, now23(), 12); vargaData = A.vargaTable(chart); chalitData = A.chalit(chart); kpData = A.kp(chart); proD = A.proDetails(chart);
  const c = chart, X = ctx23(lang, c), now = now31(c), W = {}, tag = `#${i} ${b.y}-${b.m}-${b.d} ${b.hh}:${b.mm} ${b.lat.toFixed(2)},${b.lon.toFixed(2)} ${b.gender}${tu ? ' time unknown' : ''}`; tick('births');
  // ---- 2 time lines
  const life = phLife(c); for (let j = 1; j < life.length; j++) if (Math.abs(life[j].start - life[j - 1].end) > 1e-4) add('life has a gap', tag); if (life[0].start > c.jd + 0.01 || life[life.length - 1].end < c.jd + 100 * A.YR) add('life not covered', tag);
  for (const k of AREA23.concat(['govt', 'loan', 'vehicle', 'move', 'love', 'exam', 'court'].filter(k => PX_AREAS[k]))) {
    const L = topLife(c, k); tick('subject time lines');
    for (let j = 1; j < L.length; j++) { if (Math.abs(L[j].start - L[j - 1].end) > 1e-4) add('subject line has a gap', tag + k); if (L[j].lv === L[j - 1].lv) add('subject line not joined', tag + k); }
    for (const s of L) for (const G of life) if (G.end > s.start + 1 && G.start < s.end - 1) { const g = LV23[G.cls]; if ((s.lv === 'g' && g === 'r') || (s.lv === 'r' && g === 'g')) add('subject against the phase of life', `${tag} ${k} ${X.f(s.start)}`); }
    const age = AGE23[k] || [0, 118], z = windows23(c, k), q = care31(c, k), inn = (w, lv) => L.filter(s => s.end > w.start + 0.01 && s.start < w.end - 0.01).every(s => s.lv === lv);
    for (const w of z) { tick('better times'); if (!inn(w, 'g')) add('better time outside green', `${tag} ${k} ${winTxt23(X, w)}`); if (w.start < now - 1 || w.start < c.jd + age[0] * A.YR - 1 || w.end > c.jd + age[1] * A.YR + 1) add('better time outside the ages', `${tag} ${k} ${winTxt23(X, w)}`); if (w.end <= w.start) add('empty better time', tag + k); if (w.peak && (w.peak[0] < w.start - 1 || w.peak[1] > w.end + 1)) add('best part outside the better time', tag + k); }
    for (const w of q) { tick('care times'); if (!inn(w, 'r')) add('care time outside red', tag + k); for (const y of z) if (y.end > w.start + 1 && y.start < w.end - 1) add('care and better times overlap', tag + k); }
    for (const w of easier31(c, k)) if (!inn(w, 'a')) add('easier time outside amber', tag + k);
    const n = pct31(area23(c, k).sc, LV23[area23(c, k).verdict]), v = LV23[area23(c, k).verdict]; if ((v === 'g') !== (n >= 62) || (v === 'r') !== (n <= 20)) add('meter against the word', `${tag} ${k} ${v} ${n}`);
  }
  // ---- 3 yogas, strong and care points
  const Y = yogas31(X), rjN = (Y.find(y => y.k === 'rj') || {}).name, vrOn = Y.some(y => y.k === 'vr' && y.on) /* its name holds the words Raja Yoga */, onY = new Set(Y.filter(y => y.on).map(y => y.name)), offY = new Set(Y.filter(y => !y.on).map(y => y.name)); tick('yogas', Y.length);
  for (const y of Y) { if (y.on && !y.nab && y.k !== 'vr' && y.k !== 'rj' && y.k !== 'dh' && y.k !== 'nb' && y.f.some(f => !f[0]) && !['ad', 'ld', 'va', 'am', 'pa', 'as', 'sa', 'ch', 'kn'].includes(y.k)) add('a yoga that is there has a failed rule', `${tag} ${y.name}: ${y.f.map(f => (f[0] ? '+' : '-') + f[1]).join('; ')}`); if (!y.on && y.f.every(f => f[0])) add('a yoga that is not there has no failed rule', `${tag} ${y.name}: ${y.f.map(f => f[1]).join('; ')}`); if (y.on && y.st !== 'S' && ![...y.mid, ...y.weak].length) add('no reason for a medium or weak yoga', `${tag} ${y.name}`); if (!y.f.length || !y.eff) add('yoga without reason or effect', y.name); }
  const pw = power31(c); if (pw.sp.some(p => pw.cp.includes(p))) add('planet strong and care', tag); if (pw.hs.some(h => pw.wk.includes(h))) add('house strong and care', tag);
  // ---- 1 and 4: every page
  const put = (key0, kind, lv, word, pg) => { const key = key0.trim(), o = W[key + ' | ' + kind] = W[key + ' | ' + kind] || {}, w = word.toLowerCase(); (o[w] = o[w] || new Set()).add(pg); tick('verdicts read'); if (lv && kind !== 'yoga') { const z = LVW[w] = LVW[w] || {}; (z[lv] = z[lv] || new Set()).add(pg); } };
  const OK = new Set(), ph0 = phAt(c, now); if (ph0) OK.add(`${U['t' + LV23[ph0.cls]][0]}|${X.f(ph0.end)}`.toLowerCase()); for (const k of Object.keys(PX_AREAS).concat('edu', 'family')) { const J = joint31(X, AREA23.includes(k) || PX_AREAS[k] ? k : 'career'); if (J.n) OK.add(`${U['t' + J.n][0]}|${X.f(J.till)}`.toLowerCase()); }
  const NW = reE(X.u('nw').toLowerCase()), TL = reE(X.u('tll', { b: '@@' })).replace('@@', '([^()]{6,24}?)'), T3W = ['tg', 'ta', 'tr'].map(k => reE(U[k][0])).join('|');
  const NOTE = [new RegExp(` ?\\(${NW}: (${T3W}), ${TL}\\)`, 'giu'), new RegExp(`; ${NW}: (${T3W}), ${TL}(?=\\))`, 'giu')];
  const clean = (l, pg) => { for (const n of NOTE) l = l.replace(n, (m, w, d) => { tick('notes on today'); if (!OK.has(`${w}|${d}`.toLowerCase())) add('a note on today that is not the phase of today', `${tag} ${pg}: ${m} | ${[...OK].join('; ')}`); return ''; }); return l; };
  const read = (pg, html, sub, xp) => {
    if (!html) return; const D = P0.parseFromString(html, 'text/html'); if (xp) D.querySelectorAll('.srl,script,style,select,textarea,input').forEach(e => e.remove()); const all = clean(txt(D.body), pg); tick('pages'); tick('letters', all.length);
    for (const e of D.querySelectorAll('p,li,h3,h4,td,small,span,button,b,summary')) if (!e.children.length || e.tagName === 'P' || e.tagName === 'LI') { const s = txt(e); if (!e.querySelector('br') && /[^\s] {2,}[^\s]/.test(e.textContent) && !/\n/.test(e.textContent)) add('a gap in a sentence', `${pg}: ${(e.textContent.match(/.{0,50}[^\s] {2,}[^\s].{0,40}/) || [s])[0]}`); for (const w of BAD) if (w.test(s)) add('broken text ' + w, `${pg}: ${(s.match(new RegExp('.{0,60}(?:' + w.source + ').{0,40}', 'u')) || [s])[0]}`); }
    for (const e of D.querySelectorAll('.s3q > b')) if (!txt(e.parentNode).slice(txt(e).length).trim() && !e.parentNode.querySelector('svg,i')) add('a question without an answer', `${pg}: ${txt(e)}`);
    for (const e of D.querySelectorAll('.lv')) {
      const lv = (e.className.match(/lv-(\w)/) || [])[1], w0 = txt(e), tile = e.closest('.ha23'), w = (tile ? w0.replace(/^[^:]*: /, '') : w0).replace(/ \(.*\)$/, ''), kinds = KW[w] || ['?'], card = e.closest('.s3c'), li = e.closest('li,tr'), tw = e.closest('.tw'); if (!w || e.closest('.slg,.lg31') || w === APY || w === APN /* 'applies here' in the table of conditional dashas is no word on a time */) continue; if (kinds[0] === '?' && !/\d/.test(w) && !pg.startsWith('X ')) { put('unknown word', '?', lv, w, pg); }
      if (tile) { const now1 = w0.startsWith(X.u('nw')); tick('verdicts read'); const J = joint31(X, tile.dataset.topic); if ((now1 ? J.n : J.p) !== lv) add('home tile against the subject', tag + tile.dataset.topic); }
      else if (tw && card) { const h = txt(card.querySelector('h4')), k = AREA23.find(z => X.L.A[z][0] === h) || card.getAttribute('data-area') || h, lb = txt(tw.children[0]), now1 = lb === X.u('nw') || lb === X.u('yrw'); put(`${k}`, lb === X.u('nw') ? 'now' : now1 ? 'this year' : 'birth', lv, w + (now1 && tw.children[2] ? ' ' + txt(tw.children[2]) : ''), pg); }
      else if (li) { const s = txt(li), r = s.match(RG); if (r) put(`${sub || ''} ${r[0]}`, 'time', lv, w, pg); else { const nm = li.querySelector('.yn31,b,strong,td'); if (nm && nm !== e && !nm.contains(e)) put(`${sub || ''} ${txt(nm)}`, kinds.join(''), lv, w, pg); } }
      else if (card && card.querySelector('h4')) { const h = txt(card.querySelector('h4')); if (e.closest('.s3h')) { const r = h.match(RG); put(r ? r[0] : `${h}`, r ? (w0 !== w ? 'today' : 'time') : kinds.join(''), lv, w, pg); } }
    }
    // "(date – date: word)", as beside the periods of a yoga, a planet or a house
    for (const m of all.matchAll(new RegExp(`(${RG.source}): ([^()]+)\\)`, 'gu'))) if (TW.some(y => y.toLowerCase() === m[2].toLowerCase())) { tick('periods with a verdict'); put(` ${m[1]}`, 'time', '', m[2], pg); }
    { const re = new RegExp('(' + ['tg', 'ta', 'tr'].map(k => reE(U[k][0])).join('|') + ')[^()]{0,12}\\((' + reE(X.u('tll', { b: '@@' })).replace('@@', '([^()]{6,24}?)') + ')\\)', 'giu'); for (const m of all.matchAll(re)) { tick('words with a last day'); if (!OK.has((m[1] + '|' + m[3]).toLowerCase())) add('a word with a last day that no verdict has', `${tag} ${pg}: ${m[0]} | ${[...OK].join('; ')}`); } }
    for (const y of offY) if (pg !== 's-av' && pg !== 'report' && !(y === rjN && vrOn) && new RegExp('(?<![\\p{L}\\p{M}])' + reE(y) + '(?![\\p{L}\\p{M}])', 'u').test(all) && !['s-print', 's-dosh', 's-upay'].includes(pg) && !(/^(Adhi|Bhadra)$/.test(y) && pg.startsWith('X ')) && !(pg === 's-today' && X.b('PB', 'bhI').includes(y)) /* the Bhadra of a day is a time, not the yoga of that name */ && ![...onY].some(o => o.includes(y))) add('a page names a yoga that is not there', `${tag} ${pg}: ${y} … ${all.slice(Math.max(0, all.indexOf(y) - 60), all.indexOf(y) + 60)}`);
  };
  for (const k in SB23) if (!(tu && TU_POLICY[k] === 'hide') && !['s-ppf', 's-prashna', 's-qa', 's-topic', 's-home'].includes(k) && (full || ['s-saral', 's-dasha', 's-phala', 's-av', 's-planets', 's-bhava', 's-transit', 's-kp', 's-varsha', 's-today', 's-dosh', 's-upay', 's-jaimini'].includes(k))) { try { read(k, nowBox23(k) + SB23[k](X)); } catch (e) { add('error ' + k + ' ' + e.message, tag); } }
  if (ctx23().lang === lang) try { srl23.add('s-home'); renderHome23(); read('home', $('#homeSum').innerHTML); } catch (e) { add('error home ' + e.message, tag); }
  for (const k of AREA23) { topic31 = k; try { read('topic ' + k, topicPage31(X), k); } catch (e) { add('error topic ' + e.message, tag); } }
  for (const q of QA23) { try { read('qa ' + q, cards23(X, [ans23(X, q)]), AREA23.includes(q) ? q : 'qa ' + q); } catch (e) { add('error qa ' + q + ' ' + e.message, tag); } }
  const pl = ppfAll23(c); for (const p of pl.filter((_, j) => full || j % 7 === i % 7).slice(0, full ? 60 : 12)) { try { read('ppf', card23(X, ppfCard23(X, p))); } catch (e) { add('error ppf ' + e.message, tag); } }
  if (full >= 2) {   // the Expert pages: every line with one stretch of time and one word for it
    try { renderAll(); } catch (e) { add('error expert ' + e.message, tag); }
    for (const S of document.querySelectorAll('section[id^="s-"]')) { if ((tu && TU_POLICY[S.id] === 'hide') || ['s-print', 's-qa', 's-milan', 's-cal', 's-eph', 's-khagol', 's-muhurta', 's-today'].includes(S.id)) continue; const T = S.cloneNode(true); T.querySelectorAll('.srl,script,style,select,textarea,input').forEach(e => e.remove()); read('X ' + S.id, T.innerHTML, '', 1);
      // the technical part names the same verdict for a subject as its page and its tile
      for (const h of T.querySelectorAll('h3,h4,h5')) { const m = txt(h).match(/^(.+?): ([^:(]+?)(?: \(.*)?$/u); if (!m) continue; const k = Object.keys(PX_AREAS).find(z => ((XQ[lang] || XQ.en).area[z] || '') === m[1]); if (!k) continue; const w = m[2].trim().toLowerCase(), ps = { g: U.pg[0].toLowerCase(), a: U.pa[0].toLowerCase(), r: U.pr[0].toLowerCase() }; if (!Object.values(ps).includes(w)) continue; tick('Expert subject verdicts'); if (w !== ps[LV23[area23(c, k).verdict]]) add('the Expert text gives a subject another verdict', `${tag} ${S.id} ${txt(h)}`); }
      const T3 = ['tg', 'ta', 'tr'].map(k => U[k][0]).sort((a, b) => b.length - a.length), T3R = new RegExp(T3.map(reE).join('|'), 'giu'), DT = /^(?:\d{1,2} )[^\s\d()–,;:›]+\.? \d{4}$/u, bt = X.b('TP', 'tG').toLowerCase();
      for (const e of T.querySelectorAll('li,tr,p')) {
        if (e.querySelector('li,p,tr')) continue; let hd = e; while (hd && hd !== T && !(hd.previousElementSibling && /^H[2-5]$/.test(hd.previousElementSibling.tagName))) hd = hd.previousElementSibling || hd.parentElement;
        const hx = hd && hd !== T ? txt(hd.previousElementSibling) : '', sb = Object.values(XQ[lang] && XQ[lang].area || XQ.en.area).find(a => hx.startsWith(a)) || '', l = clean(txt(e), 'X ' + S.id).trim(), at = `X ${S.id} ${hx}`;
        // a table row: two dates side by side and a cell that is a verdict word
        if (e.tagName === 'TR') { const cs = [...e.children].map(z => clean(txt(z), 'X ' + S.id).trim()), i = cs.findIndex((x, j) => DT.test(x) && DT.test(cs[j + 1] || '')), w = i >= 0 && cs.find(x => TW.some(y => y.toLowerCase() === x.toLowerCase())); if (w) { tick('Expert table rows with a verdict'); put(`${sb} ${cs[i]} – ${cs[i + 1]}`, 'time', '', w, at); } continue; }
        if (S.id === 's-bhava') continue;   // the rest of the house readings is running text, where a short word like 'care' is no verdict
        const rs = [...l.matchAll(new RegExp(RG.source, 'gu'))], ws = [...l.matchAll(T3R)], ws9 = [...l.matchAll(TWR)];
        // the line "better times" of a subject stands for good times
        if (sb && l.toLowerCase().startsWith(bt + ':')) { for (const r of rs) put(`${sb} ${r[0]}`, 'time', '', U.tg[0], at + ' (better times)'); continue; }
        if (rs.length === 1 && ws.length === 1) { tick('Expert lines with a verdict'); put(`${sb} ${rs[0][0]}`, 'time', '', ws[0][0], at); } else if (rs.length === 1 && !ws.length && ws9.length === 1) { tick('Expert lines with a verdict'); put(`${sb} ${rs[0][0]}`, 'time', '', ws9[0][0], at); }
        // a phase with a shorter spell inside: the first range has the first word
        else if (rs.length > 1 && ws.length > 1 && l.startsWith(rs[0][0])) { tick('Expert lines with a verdict'); put(`${sb} ${rs[0][0]}`, 'time', '', ws[0][0], at); }
      }
    }
  }
  try { read('report', rep23Html(lang)); } catch (e) { add('error report ' + e.message, tag); }
  const base = w => { const m = Object.entries(s23(lang).MN).find(z => z[1][0].toLowerCase() === w); return m ? m[0][0] : ['g', 'a', 'r'].find(l => U['t' + l][0].toLowerCase() === w) || w; };
  for (const k in W) if (k.endsWith('| time') ? new Set(Object.keys(W[k]).map(base)).size > 1 : Object.keys(W[k]).length > 1) add('two verdicts: ' + k.replace(/^.*\| /, ''), `${tag} ${k} => ${Object.entries(W[k]).map(([w, s]) => `${w} [${[...s].slice(0, 4).join(', ')}]`).join(' / ')}`);
  for (const k in W) if (k.startsWith('unknown')) add('word outside the vocabulary', `${k} ${Object.entries(W[k]).map(([w, s]) => `${w} [${[...s].slice(0, 3).join(', ')}]`).join(' / ')}`);
}
for (const w in LVW) if (Object.keys(LVW[w]).length > 1) add('one word in two colours', `${w}: ${Object.entries(LVW[w]).map(([l, s]) => `${l} [${[...s].slice(0, 5).join(', ')}]`).join(' / ')}`);
return JSON.stringify({ cnt, faults: F }, null, 1);
