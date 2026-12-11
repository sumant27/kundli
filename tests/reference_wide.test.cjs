// The app against PyJHora on 240 charts (200 random, 40 at nakshatra and sign edges): divisional charts, six dasha systems,
// panchang, Ashtakavarga, karakas and arudhas, every difference with a checked reason (tools/audit/jhora_wide_compare.cjs),
// and the check must fail when the app is made wrong on purpose.
// Run with: node --test tests/
const test = require('node:test'), assert = require('node:assert'), path = require('path'), { spawnSync } = require('child_process');
const script = path.join(__dirname, '..', 'tools', 'audit', 'jhora_wide_compare.cjs');
const run = env => spawnSync(process.execPath, [script, '--strict'], { env: Object.assign({}, process.env, env), encoding: 'utf8', timeout: 600000 });

test('240 charts against PyJHora: every difference explained', () => {
  const r = run({ KRM_MUTATE: '', KRM_LIMIT: '' });
  assert.strictEqual(r.status, 0, r.stdout.slice(-3000) + r.stderr);
  assert.match(r.stdout, /Every difference explained/);
});
test('the wide check fails when a divisional chart is made wrong on purpose', () => {
  const r = run({ KRM_MUTATE: '1', KRM_LIMIT: '40' });
  assert.strictEqual(r.status, 1, 'a wrong app must not pass');
  assert.match(r.stdout, /UNEXPLAINED/);
});
