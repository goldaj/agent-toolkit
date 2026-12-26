import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { inspect } from '../scripts/quality.mjs';

const chain = ['shoulder', 'elbow', 'wrist'];
const trace = () => ({
  format: 'motion-2d/v1',
  unit: 'px',
  pointIds: ['wrist', 'shoulder', 'elbow'],
  frames: [
    { timeMs: 0, points: [{ x: 4, y: 0 }, { x: 0, y: 0 }, { x: 2, y: 0 }] },
    { timeMs: 100, points: [{ x: 3, y: 0 }, { x: 0, y: 0 }, { x: 2, y: 0 }] },
    { timeMs: 400, points: [{ x: 3, y: 6 }, { x: 0, y: 0 }, { x: 2, y: 6 }] },
  ],
});

test('named joints, uneven clocks, direction change and projected lengths', () => {
  const { chain: result } = inspect(trace(), { chain });
  assert.deepEqual(result.indices, [1, 2, 0]);
  assert.equal(result.baseline, null);
  const { root, tip, distal } = result.candidate;
  assert.equal(root.peakSpeedMs, null);
  assert.equal(tip.path, 7);
  assert.equal(tip.peakSpeedPerSec, 20);
  assert.equal(tip.peakSpeedMs, 250);
  assert.equal(tip.peakAccelerationPerSec2, Math.hypot(10, 20) / 0.2);
  assert.deepEqual(distal, { initial: 2, minRatio: 0.5, maxRatio: 1, minMs: 100 });
  const a = trace();
  a.frames.pop();
  assert.equal(inspect(a, { chain }).chain.candidate.tip.peakAccelerationPerSec2, null);
  assert.ok(!Object.hasOwn(inspect(a), 'chain'));
});

test('a folded projection is reported, but invalid origins and incompatible inputs fail', () => {
  const a = trace();
  a.frames[1].points[0].x = 2;
  const { candidate, baseline } = inspect(a, { chain, baseline: trace() }).chain;
  assert.equal(candidate.distal.minRatio, 0);
  assert.equal(baseline.distal.minRatio, 0.5);
  for (const ids of [[], ['wrist', 'elbow', 'wrist'], [...chain, 'other'], ['a', 'b', 'c']])
    assert.throws(() => inspect(a, { chain: ids }), /three distinct/);
  const grid = JSON.parse(readFileSync(new URL('../assets/example.json', import.meta.url)));
  assert.throws(() => inspect(grid, { chain }), /three distinct/);
  a.frames[0].points[0].x = 2;
  assert.throws(() => inspect(a, { chain }), /zero initial/);
  a.frames.length = 1;
  assert.throws(() => inspect(a, { chain }), /two frames/);
});

test('CLI pairs both traces and draws the indices in the offline viewer', (t) => {
  const dir = mkdtempSync(join(tmpdir(), 'motion-chain-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const cli = fileURLToPath(new URL('../scripts/inspect.mjs', import.meta.url));
  const file = join(dir, 'points.json');
  const view = join(dir, 'viewer.html');
  writeFileSync(file, JSON.stringify(trace()));
  const run = ids => spawnSync(process.execPath, [
    cli, file, '--chain', ids, '--compare', file, '--view', view,
  ], { encoding: 'utf8' });
  assert.equal(run('shoulder,wrist,unknown').status, 1);
  const result = run(chain.join(','));
  assert.equal(result.status, 0, result.stderr);
  const pair = JSON.parse(result.stdout).chain;
  assert.deepEqual(pair.candidate, pair.baseline);
  assert.match(readFileSync(view, 'utf8'), /"chain":\[1,2,0\]/);
  assert.equal(run(chain.join(',')).status, 1);
});
