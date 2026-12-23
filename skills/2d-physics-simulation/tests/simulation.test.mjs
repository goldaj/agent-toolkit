import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { simulate } from '../scripts/springs.mjs';
import { springStep, simulateHemAt } from '../scripts/physics.mjs';
import { demoReplay, sampleReplay } from '../scripts/replay.mjs';

const path = (relative) => fileURLToPath(new URL(relative, import.meta.url));
const example = () => JSON.parse(readFileSync(path('../assets/example.json'), 'utf8'));
const cli = (...args) =>
  spawnSync(process.execPath, [path('../scripts/simulate.mjs'), ...args], { encoding: 'utf8' });

test('Lab 9e200c0: native regression points without a checkout', () => {
  const values = [0, 31, 590, 1150, 1777, 3368, 7203, 8000].map((t) => simulateHemAt(demoReplay(), t));
  const reference = [
    0.0175, 0.017431615160747743, -0.0009041029805409127, -0.03850392913174973, -0.06372606433164316,
    0.054179108054763433, 0.04696685307747275, 0.02106130380396266,
  ];
  reference.forEach((v, i) => assert.ok(Math.abs(values[i] - v) < 1e-12));
});

test('generic solver follows the Lab zero-origin algorithm for every sample and axis', () => {
  const config = { ...example(), intervalMs: 37 };
  const trace = simulate(config);
  for (const { timeMs, points } of trace.frames) {
    for (const axis of ['x', 'y']) {
      const target = (t) => sampleReplay(config.replay, t)[config.points[0][axis]];
      const dt = 1000 / 120;
      let state = { x: target(0), v: 0 };
      const whole = Math.floor(timeMs / dt);
      for (let i = 1; i <= whole; i++) state = springStep(state, target(i * dt), dt / 1000);
      if (timeMs - whole * dt > 1e-7) state = springStep(state, target(timeMs), (timeMs - whole * dt) / 1000);
      assert.equal(points[0][axis], state.x);
    }
  }
  assert.equal(trace.frames.at(-1).timeMs, 1800);
});
test('identical positions at shared times and independent points', () => {
  const input = example();
  input.points.push({ id: 'reversed', x: 'drag.y', y: 'drag.x' });
  const slow = simulate({ ...input, intervalMs: 100 }),
    fast = simulate(input);
  for (const [i, frame] of slow.frames.entries()) {
    assert.deepEqual(frame, fast.frames[i * 5]);
    assert.equal(frame.points[0].x, frame.points[1].y);
  }
  assert.equal(slow.frames[0].points[0].y, 50);
  assert.notDeepEqual(slow.frames[1].points, slow.frames[1].targets);
});
test('a stiff case is substepped and settles at the terminal target', () => {
  const trace = simulate({ ...example(), frequencyHz: 10, dampingRatio: 3 });
  assert.equal(trace.simulation.solverHz, 240);
  assert.ok(Math.abs(trace.frames.at(-1).points[0].y - 50) < 0.01);
});
test('invalid inputs never yield a partial trace', () => {
  const data = example();
  for (const bad of [
    { intervalMs: 0 },
    { frequencyHz: 11 },
    { frequency: 3 },
    { dampingRatio: -1 },
    { unit: '' },
    { points: [{ id: 'p', x: 'missing', y: 'drag.x' }] },
    { points: [...data.points, ...data.points] },
    { intervalMs: 1, replay: { ...data.replay, durationMs: 600000 } },
  ]) {
    assert.throws(() => simulate({ ...data, ...bad }));
  }
  const extreme = example();
  Object.assign(extreme.replay.channels[0], {
    min: -1e308,
    max: 1e308,
    keys: [
      { t: 0, v: -1e308 },
      { t: 1, v: 1e308 },
    ],
  });
  assert.throws(() => simulate(extreme));
});
test('CLI round trip is deterministic with a content fingerprint', () => {
  const file = path('../assets/example.json');
  const first = cli(file);
  assert.equal(first.status, 0, first.stderr);
  assert.equal(first.stdout, cli(file).stdout);
  const trace = JSON.parse(first.stdout);
  assert.match(trace.simulation.inputSha256, /^[a-f0-9]{64}$/);
  assert.equal(trace.frames.length, 91);
  assert.equal(cli().status, 1);
});
