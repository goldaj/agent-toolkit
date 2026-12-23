import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { inspect } from '../scripts/quality.mjs';
import { inspectGarmentSequence } from '../scripts/garment-quality.mjs';

const path = (relative) => fileURLToPath(new URL(relative, import.meta.url));
const grid = () => JSON.parse(readFileSync(path('../assets/example.json'), 'utf8'));
const trace = () => ({
  format: 'motion-2d/v1',
  unit: 'px',
  pointIds: ['a', 'b'],
  frames: [
    {
      timeMs: 0,
      points: [
        { x: 0, y: 0 },
        { x: 1, y: 1 },
      ],
      targets: [
        { x: 0, y: 0 },
        { x: 1, y: 1 },
      ],
    },
    {
      timeMs: 500,
      points: [
        { x: 3, y: 4 },
        { x: 1, y: 1 },
      ],
      targets: [
        { x: 0, y: 0 },
        { x: 1, y: 1 },
      ],
    },
  ],
});
test('original engine and generic mesh report agree on every sample', () => {
  const input = grid();
  input.frames[1].mesh.points[0][0].x = 0.2;
  const { provenance, ...expected } = inspectGarmentSequence(
    input.frames.map((f) => ({
      ...f,
      pose: { shoulderLeft: f.anchors[0], shoulderRight: f.anchors[1] },
    })),
    input.reference,
  );
  const result = inspect(input, { baseline: grid(), gates: { maxAnchorSlip: 0.1 } });
  assert.deepEqual(result.metrics, expected);
  assert.equal(result.delta.maxPositionDelta, 0.2);
  assert.equal(result.evaluation.passed, false);
});
test('candidate, reference and synchronized Euclidean RMS have distinct meanings', () => {
  const baseline = trace();
  baseline.frames[1].points[0] = { x: 0, y: 0 };
  const result = inspect(trace(), {
    baseline,
    gates: { maxVertexSpeedPerSec: 10, maxPositionDelta: 5, rmsPositionDelta: 2.5 },
  });
  assert.equal(result.metrics.maxVertexSpeedPerSec, 10);
  assert.equal(result.referenceMetrics.maxVertexSpeedPerSec, 0);
  assert.equal(result.delta.rmsPositionDelta, 2.5);
  assert.equal(result.metrics.maxTargetError, 5);
  assert.equal(result.evaluation.passed, true);
  assert.equal(inspect(trace()).evaluation, null);
});
test('mismatched clocks, drivers, references, targets, point IDs and units are rejected', () => {
  for (const change of [
    (b) => b.frames[1].timeMs++,
    (b) => b.frames.pop(),
    (b) => b.pointIds.reverse(),
    (b) => (b.driverSha256 = 'other'),
    (b) => (b.unit = 'cm'),
    (b) => b.frames[0].targets[0].x++,
  ]) {
    const baseline = trace();
    change(baseline);
    assert.throws(() => inspect(trace(), { baseline }), /Mismatch/);
  }
  const baseline = grid();
  baseline.reference.points[0][0].x = 0.1;
  assert.throws(() => inspect(grid(), { baseline }), /reference/);
});
test('missing samples, impossible values and unavailable gates fail closed', () => {
  for (const change of [
    (b) => (b.frames[1].timeMs = 0),
    (b) => (b.frames = []),
    (b) => (b.pointIds[0] = 'b'),
    (b) => (b.frames[0].points[0].x = NaN),
    (b) => delete b.frames[0].targets,
    (b) => (b.frames[1].timeMs = Number.MIN_VALUE),
    (b) => (b.format = 'old'),
  ]) {
    const input = trace();
    change(input);
    assert.throws(() => inspect(input));
  }
  const one = trace();
  one.frames.pop();
  assert.equal(inspect(one).metrics.maxVertexSpeedPerSec, null);
  for (const gates of [
    {},
    { minAreaRatio: 1 },
    { maxVertexSpeedPerSec: 5 },
    { maxTargetError: -1 },
    { maxPositionDelta: 1 },
    { maxTargetError: Infinity },
    { unknown: 1 },
  ]) {
    assert.throws(() => inspect(one, { gates }));
  }
});
test('CLI distinguishes invalid files, passing checks and a failed limit retaining the report', (t) => {
  const dir = mkdtempSync(join(tmpdir(), 'anim-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const cli = (...args) =>
    spawnSync(process.execPath, [path('../scripts/inspect.mjs'), ...args], { encoding: 'utf8' });
  const file = path('../assets/example.json');
  const success = cli(file, '--compare', file, '--gates', path('../assets/gates.json'));
  assert.equal(success.status, 0, success.stderr);
  assert.equal(JSON.parse(success.stdout).delta.maxPositionDelta, 0);
  const limit = join(dir, 'limit.json');
  writeFileSync(limit, JSON.stringify({ maxEdgeStretch: 1 }));
  const failed = cli(file, '--gates', limit);
  assert.equal(failed.status, 2);
  assert.equal(JSON.parse(failed.stdout).evaluation.failures[0].metric, 'maxEdgeStretch');
  assert.equal(cli(file, '--unknown').status, 1);
});

test('offline viewer escapes units, refuses overwrite and advances both panels on the same clock', async (t) => {
  const { runInNewContext } = await import('node:vm');
  const dir = mkdtempSync(join(tmpdir(), 'anim-view-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const html = join(dir, 'pair.html');
  const file = join(dir, 'a.json');
  const candidate = trace();
  candidate.unit = '</script><script>unexpected()</script>';
  writeFileSync(file, JSON.stringify(candidate));
  const args = [path('../scripts/inspect.mjs'), file, '--compare', file, '--view', html];
  const result = spawnSync(process.execPath, args, { encoding: 'utf8' });
  assert.equal(result.status, 0, result.stderr);
  assert.equal(spawnSync(process.execPath, args).status, 1);
  const documentText = readFileSync(html, 'utf8');
  assert.ok(!documentText.includes(candidate.unit));
  const elements = {
    data: { textContent: documentText.match(/<script id="data"[^>]+>(.*?)<\/script>/s)[1] },
    speed: { value: '1' },
  };
  const calls = [0, 0],
    captions = [{}, {}];
  const document = {
    getElementById: (id) => (elements[id] ??= {}),
    querySelectorAll: (selector) =>
      selector === 'canvas'
        ? calls.map((_, i) => ({
            getContext: () => ({
              clearRect() {
                calls[i]++;
              },
              beginPath() {},
              arc() {},
              fill() {},
              stroke() {},
              moveTo() {},
              lineTo() {},
            }),
          }))
        : captions,
  };
  let tick;
  const js = documentText.match(/<script>(.*?)<\/script>/s)[1];
  runInNewContext(js, {
    document,
    performance: { now: () => 0 },
    requestAnimationFrame: (cb) => {
      tick = cb;
      return 1;
    },
    cancelAnimationFrame() {},
  });
  assert.equal(elements.time.textContent, '0 ms');
  elements.next.onclick();
  assert.equal(elements.time.textContent, '500 ms');
  elements.prev.onclick();
  assert.equal(elements.time.textContent, '0 ms');
  elements.play.onclick();
  tick(500);
  assert.equal(elements.time.textContent, '500 ms');
  assert.deepEqual(calls, [4, 4]);
  elements.reveal.onclick();
  assert.deepEqual(captions.map((c) => c.textContent).sort(), ['Candidate', 'Référence']);
});
