import { test } from 'node:test';
import assert from 'node:assert/strict';
import { inspect } from '../scripts/quality.mjs';

function series(slip, a, b) {
  return {
    format: 'motion-2d/v1',
    unit: 'px',
    pointIds: ['left.root', 'right.tip', 'left.tip', 'right.root'],
    frames: [0, 30].map((timeMs, i) => {
      const targets = [0, 1, 2, 3].map((v) => ({ x: i * 120 + v, y: v * (i + 1) }));
      const points = targets.map(({ x, y }, j) => ({
        x: x + i * (slip + [0, b, a, 0][j]),
        y,
      }));
      return { timeMs, points, targets };
    }),
  };
}
const report = (trace) => inspect(trace, { strands: true }).strands;

test('a moving parent and root slip are independent from bending', () => {
  const trace = series(6, 0, 0);
  assert.deepEqual(report(trace).candidate, {
    maxRootSlip: 6,
    maxRelativeTipTravel: 0,
    rmsRelativeTipTravel: 0,
    rmsSpread: 0,
  });
  assert.equal(report(trace).baseline, null);
  assert.ok(!Object.hasOwn(inspect(trace), 'strands'));
});
test('opposing tips separate, identical offsets stay together, even with shuffled pairs', () => {
  const pair = inspect(series(4, 3, -3), { strands: true, baseline: series(0, 3, 3) }).strands;
  assert.equal(pair.count, 2);
  assert.equal(pair.candidate.maxRelativeTipTravel, 3);
  assert.equal(pair.candidate.rmsSpread, Math.sqrt(4.5));
  assert.equal(pair.candidate.rmsRelativeTipTravel, pair.baseline.rmsRelativeTipTravel);
  assert.equal(pair.baseline.rmsSpread, 0);
});
test('one strand has no cross-strand measurement', () => {
  const trace = series(0, 4, 0);
  trace.pointIds.splice(1, 1);
  trace.pointIds.pop();
  for (const frame of trace.frames)
    for (const a of [frame.points, frame.targets]) {
      a.splice(1, 1);
      a.pop();
    }
  assert.equal(report(trace).candidate.rmsSpread, null);
});
test('refuse missing targets, unmatched pairs and geometry-only points', () => {
  const trace = series(0, 0, 0);
  trace.pointIds[0] = 'orphan.root';
  assert.throws(() => report(trace), /Unpaired/);
  trace.pointIds[0] = 'plain';
  assert.throws(() => report(trace), /name.root/);
  for (const f of trace.frames) delete f.targets;
  assert.throws(() => report(trace), /targets/);
});
