// 3.0.0: many random charts inside the app's own page. The rules of the doshas, the main yogas and the Lal Kitab debts are worked out
// again here, apart from the app's code, and every place that speaks of the same thing (summary, dosha screen, questions, dasha,
// remedies, gems) must say the same. Called by sense_300_browser_test.py with (number of charts, languages, seed).
(N, langs, seed) => {
  let s = seed; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, ri = (a, b) => a + Math.floor(rnd() * (b - a + 1));
  const E = __t.ev, fail = {}, cnt = {}; const F = (k, m) => { (fail[k] = fail[k] || []).push(m); }, C = k => { cnt[k] = (cnt[k] || 0) + 1; };
  const txt = o => typeof o === 'string' ? o : Array.isArray(o) ? o.map(txt).join(' ') : o && typeof o === 'object' ? Object.values(o).map(txt).join(' ') : '';
  const A = E('A'), save = E('[chart, varsha]');
  const KEN = [1, 4, 7, 10];
  for (let i = 0; i < N; i++) {
    const inp = { y: ri(1935, 2024), m: ri(1, 12), d: ri(1, 28), hh: ri(0, 23), mm: ri(0, 59), ss: 0, tz: 5.5, lat: ri(-40, 58) + rnd(), lon: ri(-120, 150) + rnd(), nodeMode: 'mean', ayan: 'lahiri', rise: 'visible', name: 'x', gender: rnd() < .5 ? 'male' : 'female' };
    inp.tz = Math.round(inp.lon / 15 * 2) / 2; const id = `${inp.y}-${inp.m}-${inp.d} ${inp.hh}:${inp.mm} ${inp.lat.toFixed(2)},${inp.lon.toFixed(2)}`;
    let c; try { c = A.makeChart(inp); window.__c = c; E('chart = window.__c'); const ag = Math.max(0, Math.floor((E('now23()') - c.jd) / A.YR)); window.__a = ag; E('varsha = A.varshphal(chart, window.__a)'); } catch (e) { F('make', id + ' ' + e.message); continue; }
    const X = E('ctx23')('en', c), P = c.planets, S = p => P[p].sign, hs = (p, from) => (S(p) - from + 12) % 12 + 1;
    try {
      // 1. doshas, worked out again here from the rules
      const D = Object.fromEntries(E('dosh23')(c).map(d => [d.k, d])), W = [1, 2, 4, 7, 8, 12], m = [W.includes(hs('Mars', c.lagna)), W.includes(hs('Mars', S('Moon'))), W.includes(hs('Mars', S('Venus')))];
      const jupM = [1, 5, 7, 9].includes((S('Mars') - S('Jupiter') + 12) % 12 + 1), can = [0, 7, 9].includes(S('Mars')) || jupM || [4, 10].includes(S('Mars')) || ({ 2: [2, 5], 4: [0, 7], 7: [3, 9], 8: [8, 11], 12: [1, 6] }[hs('Mars', c.lagna)] || []).includes(S('Mars'));
      const mk = !m.some(Boolean) ? 'no' : can ? 'bhang' : m[0] || m[1] ? 'yes' : 'part'; if (D.manglik.st !== mk) F('manglik', `${id} ${D.manglik.st} ${mk}`); C('manglik ' + mk);
      const L = p => c.sid[p], arc = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'].map(p => ((L(p) - L('Rahu')) % 360 + 360) % 360), ks = arc.every(a => a < 180) || arc.every(a => a > 180) ? 'yes' : 'no'; if (D.kaalsarp.st !== ks) F('kaalsarp', id); C('kaalsarp ' + ks);
      const same = (a, b) => S(a) === S(b), rk = p => same(p, 'Rahu') || same(p, 'Ketu'), h9 = hs('Rahu', c.lagna) === 9 || hs('Ketu', c.lagna) === 9;
      const exp = { pitra: rk('Sun') || h9, grahan: rk('Sun') || rk('Moon'), guruchandal: rk('Jupiter'), angarak: rk('Mars'), shrapit: same('Saturn', 'Rahu'), vish: same('Moon', 'Saturn') };
      for (const k in exp) { if ((D[k].st === 'yes') !== exp[k]) F(k, id); if (exp[k]) C(k); }
      const adj = ['Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'].some(p => [2, 12].includes(hs(p, S('Moon')))), wm = ['Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'].some(p => same(p, 'Moon')), kn = ['Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'].some(p => KEN.includes(hs(p, S('Moon'))) || KEN.includes(hs(p, c.lagna)));
      const km = adj || wm ? 'no' : kn ? 'bhang' : 'yes'; if (D.kemadruma.st !== km) F('kemadruma', `${id} ${D.kemadruma.st} ${km} with ${wm}`); C('kemadruma ' + D.kemadruma.st);
      // 2. yogas again
      const all31 = E('yogas31')(X), Y = all31.filter(y => y.on), ab = all31.filter(y => !y.on), yk = new Set(Y.map(y => y.k)); const gk = KEN.includes(hs('Jupiter', S('Moon'))); if (yk.has('gk') !== gk) F('gajakesari', id); C('gk ' + gk);
      if (yk.has('bu') !== same('Sun', 'Mercury')) F('budhaditya', id); if (yk.has('cm') !== same('Moon', 'Mars')) F('chandramangal', id);
      const own = { Mars: [0, 7, 9], Mercury: [2, 5], Jupiter: [8, 11, 3], Venus: [1, 6, 11], Saturn: [9, 10, 6] }, mp = { ru: 'Mars', bh: 'Mercury', ha: 'Jupiter', ma: 'Venus', sh: 'Saturn' };
      for (const k in mp) { const p = mp[k], on = own[p].includes(S(p)) && KEN.includes(P[p].house); if (yk.has(k) !== on) F('mahapurush ' + k, id); }
      for (const a of ab) if (yk.has(a.k)) F('yog both', id + ' ' + a.k);
      // 3. one verdict everywhere
      const sum = E('summary23')(X), sid = Object.fromEntries(sum.map(z => [z.id, z])), Q = q => E('ans23')(X, q);
      for (const [a, q] of [['career', 'career'], ['wealth', 'money'], ['marriage', 'relation'], ['health', 'health'], ['edu', 'study']]) { const l = E('LV23')[E('area23')(c, a).verdict]; if (sid['su-' + a].lv !== l) F('summary area', `${id} ${a}`); if (Q(q).lv !== l) F('qa area', `${id} ${a} ${Q(q).lv} ${l}`); }
      const nw = E('nowCards23')(X), z = nw[1] || nw[0]; if (z) { if (sid['su-now'].lv !== z.lv || Q('now').lv !== z.lv) F('now level', id); const ph = E('phaseList23')(X, 6, 3)[0]; if (ph && ph.lv !== z.lv) F('now vs phases', `${id} ${ph.lv} ${z.lv}`); }
      const mq = Q('manglik'); if (/not present|cancel/i.test(txt(mq.q1)) === (mk === 'yes' || mk === 'part')) F('qa manglik', `${id} ${mk} ${txt(mq.q1)}`);
      const ss = Q('sadesati'), on = D.sadesati.st === 'yes'; if (/not present/.test(txt(ss.q1)) === on) F('qa sadesati', id);
      // 4. remedies and gems
      const g = E('gems23')(X), all = [...g.W, ...g.X, ...g.E].map(x => x[0]); if (new Set(all).size !== 7) F('gems count', id); for (const [p] of g.W) { const o = (c.functional[p] || {}).houses || []; if (o.length && o.every(h => [6, 8, 12].includes(h))) F('gem of a hard lord', id + p); if (E('kind23')(c, p) === 'care' && !o.some(h => [1, 5, 9].includes(h))) F('gem of a care planet', id + p); C('gem wear'); }
      const up = E('upCards23')(X, 'general', E('now23()')); if (!up.length) F('no remedy', id); if (txt(sid['su-upay'].q2) !== up.slice(0, 3).map(u => u.why1).join(' ')) F('remedies differ', id);
      // strong and weak named once each
      const st = A.ALL.filter(p => E('phSt')(c, p) === 'strong'), wk = A.ALL.filter(p => E('phSt')(c, p) === 'weak'), pw = txt(sid['su-pow']), cr = txt(sid['su-care']); for (const p of A.ALL) if (new RegExp(X.P(p) + ' is strong').test(pw) && new RegExp('(^| )' + X.P(p) + ': ').test(cr)) F('planet praised and warned', id + p);
      // Lal Kitab debts again
      const H = p => P[p].house, R = { pitri: ['Venus', 'Mercury', 'Rahu'].some(p => [2, 5, 9, 12].includes(H(p))), swayam: ['Venus', 'Saturn', 'Rahu', 'Ketu'].some(p => H(p) === 5), matri: H('Ketu') === 4, stri: ['Sun', 'Moon', 'Rahu'].some(p => [2, 7].includes(H(p))), sambandhi: ['Mercury', 'Ketu'].some(p => [1, 8].includes(H(p))), behan: [3, 6].includes(H('Moon')), zulm: ['Sun', 'Moon', 'Mars'].some(p => [10, 11].includes(H(p))), ajanma: ['Sun', 'Venus', 'Mars'].some(p => H(p) === 12), kudrati: ['Moon', 'Mars'].some(p => H(p) === 6) };
      const got = new Set(E('lkRins')(c).map(r => r[0])); for (const k in R) { if (R[k] !== got.has(k)) F('rin ' + k, id); } C('rins ' + got.size);
      // 5. ashtakavarga
      const sav = c.ashtakavarga.sav.reduce((a, b) => a + b, 0); if (sav !== 337) F('sav', id);
      // 6. words
      for (const l of (i < 40 ? langs : ['en'])) { const XX = E('ctx23')(l, c), T = [E('summary23')(XX), E('nowCards23')(XX), E('dosh23')(c).map(d => E('doshCard23')(XX, d)), E('upCards23')(XX, 'general', E('now23()')), E('varshaCards23')(XX, E('varsha')), E('QA23').map(q => E('ans23')(XX, q))]; const t = txt(T); const b = t.match(/undefined|NaN|\{\w+\}|\[object|null/); if (b) F('bad text ' + l, `${id} ${b[0]} ${t.slice(Math.max(0, b.index - 40), b.index + 40)}`); if (l === 'en') { const w = t.match(/\bdeath|\bdie\b|fatal|pandit|cancer(?! sign)|curse/i); if (w && !/Cancer/.test(w[0])) F('scary word', `${id} ${t.slice(Math.max(0, w.index - 40), w.index + 40)}`); } }
    } catch (e) { F('crash', id + ' ' + e.message + ' ' + (e.stack || '').split('\n')[1]); }
  }
  window.__c = save[0]; E('chart = window.__c');
  return { cnt, fail: Object.fromEntries(Object.entries(fail).map(([k, v]) => [k, [v.length, ...v.slice(0, 3)]])) };
}
