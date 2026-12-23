/** End-to-end smoke tests from an unrelated working directory. No Lab checkout. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const skills = fileURLToPath(new URL('../skills/', import.meta.url));
const { PNG } = createRequire(join(skills, 'image-layer-extraction/package.json'))('pngjs');

function workspace(t) {
  const cwd = mkdtempSync(join(tmpdir(), 'portable skills '));
  t.after(() => rmSync(cwd, { force: true, recursive: true }));
  const path = (name) => join(cwd, name);
  const run = (tool, ...args) =>
    JSON.parse(execFileSync(process.execPath, [join(skills, tool), ...args], { cwd, encoding: 'utf8' }));
  return { path, run };
}

test('layer extraction feeds the PSD assembler, including filtered pixels and Unicode names', (t) => {
  const { path, run } = workspace(t);
  const data = Buffer.alloc(12 * 8 * 4);
  for (let i = 0; i < data.length; i += 4) {
    const x = (i / 4) % 12,
      y = Math.floor(i / 48);
    if ((x - 3) ** 2 + (y - 3) ** 2 <= 5 || x === 9) data.set([x * 12, y, 92, 198], i);
  }
  data.set([48, 3, 111, 1], data.length - 4);
  writeFileSync(path('pièces.png'), PNG.sync.write({ width: 12, height: 8, data }));
  const split = run('image-layer-extraction/scripts/extract.mjs', 'pièces.png', 'split', '--alpha', '2');
  assert.equal(split.components, 2);
  assert.equal(split.remainderPixels, 1);
  const file = path('split/layers.json');
  const spec = JSON.parse(readFileSync(file));
  spec.layers[0].name = 'Bouton 円';
  writeFileSync(file, JSON.stringify(spec));
  const result = run('layered-psd-generation/scripts/build.mjs', file, 'PSD export');
  assert.equal(result.verified, true);
  assert.equal(result.layers, 3);
  assert.deepEqual(PNG.sync.read(readFileSync(path('PSD export/preview.png'))).data, data);
  assert.equal(JSON.parse(readFileSync(path('PSD export/report.json'))).layers[0].name, 'Bouton 円');
});

test('same gesture, independent damping, synchronous samples and offline view', (t) => {
  const { path, run } = workspace(t);
  const example = join(skills, '2d-physics-simulation/assets/example.json');
  const config = JSON.parse(readFileSync(example));
  const simulate = '2d-physics-simulation/scripts/simulate.mjs';
  writeFileSync(path('base.json'), JSON.stringify(run(simulate, example)));
  writeFileSync(path('settings.json'), JSON.stringify({ ...config, dampingRatio: 0.41 }));
  writeFileSync(path('test.json'), JSON.stringify(run(simulate, 'settings.json')));
  const report = run(
    'animation-quality-testing/scripts/inspect.mjs',
    'test.json',
    '--compare',
    'base.json',
    '--view',
    'paire.html',
  );
  assert.equal(report.metrics.sampleCount, 91);
  assert.equal(report.delta.samples.at(-1).timeMs, 1800);
  assert.ok(Math.abs(report.delta.maxPositionDelta - 16.7352) < 0.0001);
  assert.ok(Math.abs(report.delta.rmsPositionDelta - 9.6695) < 0.0001);
  assert.equal(report.evaluation, null);
  assert.ok(!readFileSync(path('paire.html'), 'utf8').includes('__TRACES__'));
});
