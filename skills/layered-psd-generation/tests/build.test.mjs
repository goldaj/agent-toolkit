import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
import { PNG } from 'pngjs';
import { readPsd } from 'ag-psd';
import { build } from '../scripts/build.mjs';

function fixture(t) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'psd-'));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  const manifest = path.join(dir, 'layers.json'),
    out = path.join(dir, 'new');
  const spec = { schema: 'goldaj.layers/v1', size: [4, 3], layers: [] };
  function add(id, name, left, top, values) {
    const file = id + '.png';
    const bytes = PNG.sync.write({ width: 2, height: 1, data: Buffer.from(values) });
    fs.writeFileSync(path.join(dir, file), bytes);
    spec.layers.push({
      id,
      name,
      file,
      rect: [left, top, 2, 1],
      sha256: createHash('sha256').update(bytes).digest('hex'),
    });
  }
  add('base', 'Étoile', 0, 1, [10, 20, 50, 1, 0, 0, 255, 255]);
  add('veil', '雲', 1, 1, [255, 0, 0, 128, 12, 14, 15, 0]);
  const save = (obj) => fs.writeFileSync(manifest, JSON.stringify(obj));
  save(spec);
  return { manifest, dir, out, spec, save, read: (name) => fs.readFileSync(path.join(out, name)) };
}

test('produit un PSD éditable, ordonné et reproductible avec couleurs et alpha conservés', (t) => {
  const f = fixture(t);
  const cli = spawnSync(process.execPath, [
    fileURLToPath(new URL('../scripts/build.mjs', import.meta.url)),
    f.manifest,
    f.out,
  ]);
  assert.equal(cli.status, 0, cli.stderr.toString());
  const digest = JSON.parse(cli.stdout).sha256;
  assert.equal(build([f.manifest, f.out + '-2']).sha256, digest);
  const psd = readPsd(f.read('document.psd'), { useImageData: true });
  assert.deepEqual(
    psd.children.map((l) => [l.name, l.left, l.top]),
    [
      ['Étoile', 0, 1],
      ['雲', 1, 1],
    ],
  );
  assert.deepEqual([...psd.children[1].imageData.data], [255, 0, 0, 128, 12, 14, 15, 0]);
  const preview = PNG.sync.read(f.read('preview.png'));
  assert.deepEqual([...preview.data.slice(16, 28)], [10, 20, 50, 1, 128, 0, 127, 255, 0, 0, 0, 0]);
  assert.equal(JSON.parse(f.read('report.json')).psdSha256, digest);
  assert.throws(() => build([f.manifest, f.out]), /EEXIST/);
});

test('accepte les panneaux d’une seule feuille du Lab en coordonnées source', (t) => {
  const f = fixture(t);
  f.save({
    version: 1,
    documents: [
      { id: 'A', size: [4, 3] },
      { id: 'B', size: [2, 1] },
    ],
    layers: f.spec.layers.map((l, i) => ({ ...l, sheet: i ? 'B' : 'A', rig: {}, atlas: [900, 12] })),
  });
  assert.throws(() => build([f.manifest, f.out]), /--sheet/);
  assert.throws(() => build([f.manifest, f.out, '--sheet', 'X']), /matching sheet/);
  assert.equal(build([f.manifest, f.out, '--sheet', 'A']).layers, 1);
  assert.deepEqual(JSON.parse(f.read('report.json')).layers[0].rect, [0, 1, 2, 1]);
});

test('rejette les fichiers modifiés et les changements silencieux de calques', (t) => {
  const f = fixture(t);
  for (const [change, message] of [
    [{ sha256: '00' }, /SHA-256/],
    [{ rect: [0, 0, 1, 1] }, /dimensions/],
    [{ rect: [3, 0, 2, 1] }, /outside/],
    [{ id: 'base' }, /duplicate/],
    [{ file: '../base.png' }, /local/],
    [{ file: 'C:\\photo.png' }, /local/],
    [{ opacity: 0 }, /Unknown/],
  ]) {
    const spec = structuredClone(f.spec);
    Object.assign(spec.layers[1], change);
    f.save(spec);
    assert.throws(() => build([f.manifest, f.out]), message);
    assert.equal(fs.existsSync(f.out), false);
  }
  const bytes = PNG.sync.write({ width: 4, height: 3, data: Buffer.alloc(48) });
  fs.writeFileSync(path.join(f.dir, 'false.png'), bytes);
  f.save({ ...f.spec, preview: { file: 'false.png' } });
  assert.throws(() => build([f.manifest, f.out]), /preview mismatch/);
});

test('autorise la création depuis un manifeste minimal sans extraction préalable', (t) => {
  const f = fixture(t);
  f.save({ ...f.spec, layers: [{ id: 'Basic', file: 'base.png', rect: [2, 2, 2, 1] }] });
  build([f.manifest, f.out]);
  const report = JSON.parse(f.read('report.json'));
  assert.equal(report.layers[0].name, 'Basic');
  assert.equal(report.layers[0].sha256, f.spec.layers[0].sha256);
});
