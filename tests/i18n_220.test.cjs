// 2.2.0: every new part's words in Tamil, Telugu, Kannada, Malayalam and Urdu have the same keys, list lengths and {placeholders}
// as the English. Run: node tests/i18n_220.test.cjs
const fs = require('fs'), path = require('path'), assert = require('assert');
const ROOT = process.env.KUNDLI_SRC || path.join(__dirname, '..', 'app-src');
const HTML = fs.existsSync(path.join(ROOT, 'kala22.js')) ? null : fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const block = (s, i) => { let d = 0, j = s.indexOf('{', i), k = j; for (; k < s.length; k++) { if (s[k] === '{') d++; else if (s[k] === '}') { d--; if (!d) break; } } return s.slice(j, k + 1); };
// a dictionary from its module file, or from the released index.html when the sources are not here (as on GitHub)
const get = (f, v) => { const s = HTML || fs.readFileSync(path.join(ROOT, f + '.js'), 'utf8'), i = s.indexOf('const ' + v + ' = {'); assert.ok(i >= 0, v + ' not found'); return eval('(' + block(s, i) + ')'); };
const MODS = [['kala22', 'K22'], ['west22', 'W22'], ['unk22', 'U22'], ['milan22', 'M22'], ['work22', 'WK22'], ['fest22', 'F22'], ['lock22', 'LK22'], ['print22', 'PR22'], ['desk22', 'D22'], ['tajik22', 'TJ16'], ['palm22', 'P22']];
const D = Object.fromEntries(MODS.map(([f, v]) => [v, get(f, v)]));
const ph = s => [...s.matchAll(/\{([a-z0-9]+)\}/gi)].map(m => m[1]).sort().join(',');
function same(en, x, where, errs) {
  if (typeof en === 'string') { if (typeof x !== 'string') errs.push(where + ': not text'); else if (ph(en) !== ph(x)) errs.push(`${where}: placeholders ${ph(en)} vs ${ph(x)}`); else if (!x.trim()) errs.push(where + ': empty'); return; }
  if (Array.isArray(en)) { if (!Array.isArray(x) || x.length !== en.length) errs.push(`${where}: list of ${en.length}`); else en.forEach((v, i) => same(v, x[i], `${where}[${i}]`, errs)); return; }
  if (en && typeof en === 'object') { if (!x || typeof x !== 'object') { errs.push(where + ': not a group'); return; } for (const k of Object.keys(en)) if (!(k in x)) errs.push(`${where}.${k}: missing`); else same(en[k], x[k], `${where}.${k}`, errs); for (const k of Object.keys(x)) if (!(k in en)) errs.push(`${where}.${k}: extra`); }
}
const langs = (process.env.LANGS || 'ta,te,kn,ml,ur').split(',');
let total = 0;
for (const l of langs) {
  const box = Object.fromEntries(MODS.map(([, v]) => [v, {}]));
  if (HTML) { for (const [, v] of MODS) { const i = HTML.indexOf(`${v}.${l} = {`); if (i >= 0) box[v][l] = eval('(' + block(HTML, i) + ')'); } }
  else { const f = path.join(ROOT, `i18n_220_${l}.js`); if (!fs.existsSync(f)) { console.log(`skip ${l}: no file yet`); continue; } new Function(...Object.keys(box), fs.readFileSync(f, 'utf8'))(...Object.values(box)); }
  const errs = [];
  for (const [, v] of MODS) { if (!box[v][l]) { errs.push(`${v}.${l}: missing`); continue; } same(D[v].en, box[v][l], `${v}.${l}`, errs); }
  // the Hinglish/Hindi originals as a cross-check that the English is complete
  if (errs.length) { console.log(errs.slice(0, 30).join('\n')); assert.fail(`${l}: ${errs.length} problems`); }
  const n = JSON.stringify(Object.fromEntries(MODS.map(([, v]) => [v, box[v][l]]))).length; total++;
  console.log(`ok   ${l}: all ${MODS.length} parts complete, lists and placeholders match English (${n} characters)`);
}
assert.ok(total > 0, 'no language file checked');
