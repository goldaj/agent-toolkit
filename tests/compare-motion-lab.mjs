/** Optional cross-check against the benchmark in a trusted local Lab checkout. */
import assert from 'node:assert/strict';
import { resolve, join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { simulateHemAt } from '../skills/2d-physics-simulation/scripts/physics.mjs';
import { demoReplay, sampleReplay } from '../skills/2d-physics-simulation/scripts/replay.mjs';
import { inspect } from '../skills/animation-quality-testing/scripts/quality.mjs';

if (process.argv.length !== 3) throw new Error('Provide the trusted Lab checkout path');
const load = (name) => import(pathToFileURL(join(resolve(process.argv[2]), 'src', name)).href);
const { buildSyntheticGarmentReport } = await load('garment-benchmark.mjs');
const { bodyPose, garmentMesh } = await load('garment.mjs');
for (const [columns, intervalMs] of [
  [3, 200],
  [6, 317],
]) {
  const shape = { columns, rows: columns };
  const replay = demoReplay();
  const native = buildSyntheticGarmentReport({ ...shape, intervalMs });
  const reference = garmentMesh(bodyPose({ ParamAngleX: 0, ParamBreath: 0.5 }), { ...shape, hemSwing: 0 });
  const frames = [];
  for (let i = 0; i <= Math.ceil(replay.durationMs / intervalMs); i++) {
    const timeMs = Math.min(i * intervalMs, replay.durationMs);
    const pose = bodyPose(sampleReplay(replay, timeMs));
    frames.push({
      timeMs,
      anchors: [pose.shoulderLeft, pose.shoulderRight],
      mesh: garmentMesh(pose, { ...shape, hemSwing: simulateHemAt(replay, timeMs) }),
    });
  }
  const { provenance, ...expected } = native.metrics;
  const result = inspect({ format: 'mesh-2d/v1', unit: 'normalized', reference, frames });
  assert.deepEqual(result.metrics, expected);
  console.log('Lab parity', { columns, intervalMs, frames: frames.length, provenance });
}
