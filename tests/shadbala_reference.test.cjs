// Shadbala against PyJHora on 200 random charts: every value either agrees or has a checked, named reason
// (tools/audit/jhora_shadbala_compare.cjs). The check must also fail when the app goes wrong, and the largest Chesta
// difference (PyJHora averaging two longitudes straight across 0° Aries) is worked out here by hand.
// Run with: node --test tests/
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path'), { spawnSync } = require('child_process');
const root = path.join(__dirname, '..'), script = path.join(root, 'tools', 'audit', 'jhora_shadbala_compare.cjs');
const run = env => spawnSync(process.execPath, [script, '--strict'], { env: Object.assign({}, process.env, env), encoding: 'utf8', timeout: 300000 });

test('every Shadbala difference from PyJHora is explained (200 charts, 16 parts, 7 planets)', () => {
  const r = run({ KRM_MUTATE: '' });
  assert.strictEqual(r.status, 0, r.stdout + r.stderr);
  assert.match(r.stdout, /Every difference explained/);
});

test('the check fails when the app is made wrong on purpose', () => {
  const r = run({ KRM_MUTATE: '1' });
  assert.strictEqual(r.status, 1, 'a wrong app must not pass');
  assert.match(r.stdout, /UNEXPLAINED/);
});

test('Chesta: the largest difference is PyJHora averaging straight across 0° Aries (2028-04-22, Mars)', () => {
  const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
  const cut = (a, b) => { const i = html.indexOf(a), j = html.indexOf(b, i); return html.slice(i, j); };
  const A = new Function(cut('const Astro = (() => {', "if (typeof module !== 'undefined') module.exports = Astro;") + '; return Astro;')();
  const ref = JSON.parse(fs.readFileSync(path.join(root, 'tools', 'audit', 'logs', 'jhora_shadbala.json'), 'utf8'));
  const row = ref.find(r => r.in.join(',') === '2028,4,22,22,4,7.95,-166.77,-11'), x = row.x;
  const rev = v => ((v % 360) + 360) % 360, angd = (a, b) => { const d = rev(a - b); return d > 180 ? d - 360 : d; };
  // PyJHora's inputs for Mars: seeghrochcha = mean Sun, mean = mean Mars, true = true Mars
  const seeg = x.sunMean, mean = x.mean[2], tru = x.pos[2];
  assert.ok(Math.abs(tru - mean) > 180, 'the two longitudes lie on both sides of 0° Aries');
  const pyj = Math.round(Math.abs(seeg - (tru + mean) / 2) / 3 * 100) / 100;          // PyJHora: straight average
  assert.strictEqual(pyj, row.chesta[2]); assert.ok(Math.abs(pyj - 55.86) < 0.005);
  const avg = rev(mean + angd(tru, mean) / 2); let k = rev(seeg - avg); if (k > 180) k = 360 - k;  // along the shorter arc
  const classical = k / 3;
  assert.ok(Math.abs(classical - 4.14) < 0.01, `classical from PyJHora's own inputs ${classical}`);
  const c = A.makeChart({ y: 2028, m: 4, d: 22, hh: 22, mm: 4, ss: 0, tz: -11, lat: 7.95, lon: -166.77, name: 'x' });
  const app = A.shadbala(c).planets.Mars.chesta;
  assert.ok(Math.abs(app - 3.84) < 0.01, `app ${app}`);
  // what is left (0.3) comes from PyJHora's mean longitude of the Sun and Mars, 0.3° and 2-3° away from the modern values
  assert.ok(Math.abs(app - classical) < 0.35);
});
