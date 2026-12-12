// Kundli milan against PyJHora for all 11,664 groom/bride nakshatra-pada pairs (tools/audit/jhora_milan_compare.cjs): every
// difference must be one of the documented table differences; a deliberate slip must be caught.
const test = require('node:test'), assert = require('node:assert/strict'), { spawnSync } = require('node:child_process'), path = require('node:path');
const tool = path.join(__dirname, '..', 'tools', 'audit', 'jhora_milan_compare.cjs');
test('Milan: all 11,664 pairs agree with PyJHora or differ only by a documented table', () => {
  const r = spawnSync(process.execPath, [tool, '--strict'], { encoding: 'utf8' });
  assert.equal(r.status, 0, r.stderr + r.stdout);
  assert.match(r.stdout, /add up to the total \(11664\/11664\)/);
  for (const k of ['maitri', 'gana', 'nadi']) assert.match(r.stdout, new RegExp(`${k}\\s+11664 / 0`));
  for (const k of ['mahendra', 'vasya']) assert.match(r.stdout, new RegExp(`${k}\\s+11664 / 0 / 0`));
});
test('Milan: a deliberate slip in one yoni cell is caught', () => {
  const r = spawnSync(process.execPath, [tool, '--strict'], { encoding: 'utf8', env: { ...process.env, KRM_MUTATE: '1' } });
  assert.notEqual(r.status, 0);
});
