import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { PNG } from 'pngjs';
import { extract } from '../scripts/extract.mjs';

function fixture(t, rows) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'parts-'));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  const colors = { '.': [0, 0, 0, 0], R: [200, 0, 0, 255], G: [0, 255, 0, 150], b: [0, 0, 240, 1] };
  const data = Buffer.from([...rows.join('')].flatMap((c) => colors[c]));
  const input = path.join(dir, 'icons.png'),
    out = path.join(dir, 'new');
  const bytes = PNG.sync.write({ width: rows[0].length, height: rows.length, data });
  fs.writeFileSync(input, bytes);
  return {
    input,
    out,
    bytes,
    read: (name) => fs.readFileSync(path.join(out, name)),
    manifest: () => JSON.parse(fs.readFileSync(path.join(out, 'layers.json'))),
  };
}

test('recompose un anneau, son îlot isolé et un bord à alpha 1 sans doublon', (t) => {
  const f = fixture(t, ['RRRRR', 'R...R', 'R.G.R', 'R...R', 'RRRRb']);
  const cli = spawnSync(process.execPath, [
    fileURLToPath(new URL('../scripts/extract.mjs', import.meta.url)),
    f.input,
    f.out,
  ]);
  assert.equal(cli.status, 0, cli.stderr.toString());
  assert.equal(JSON.parse(cli.stdout).components, 2);
  assert.deepEqual(
    f.manifest().layers.map((l) => [l.rect, l.pixels]),
    [
      [[0, 0, 5, 5], 16],
      [[2, 2, 1, 1], 1],
    ],
  );
  assert.equal(PNG.sync.read(f.read('part-0001.png')).data[51], 0);
  assert.deepEqual(PNG.sync.read(f.read('preview.png')).data, PNG.sync.read(f.bytes).data);
});

test('fusionne les rangées reliées et distingue les contacts diagonaux', (t) => {
  const f = fixture(t, ['R.R..', 'RRR..', '...G.']);
  assert.equal(extract([f.input, f.out]).components, 1);
  assert.equal(extract([f.input, f.out + '-4', '--neighbors', '4']).components, 2);
});

test('conserve les petits fragments, la transparence et les zones hors sélection', (t) => {
  const f = fixture(t, ['GG...b', '...RR.', 'G....G']);
  const options = ['--alpha', '2', '--min-pixels', '2', '--rgb', '0,180,0,12,255,1', '--box', '0,0,5,3'];
  const result = extract([f.input, f.out, ...options]);
  assert.equal(result.remainderPixels, 5);
  assert.deepEqual(
    f.manifest().layers.map((l) => l.id),
    ['part-0001', 'remainder'],
  );
  assert.equal(f.manifest().layers[0].pixels, 2);
  assert.deepEqual(PNG.sync.read(f.read('preview.png')).data, PNG.sync.read(f.bytes).data);
  extract([f.input, f.out + '-2', ...options]);
  assert.deepEqual(f.read('layers.json'), fs.readFileSync(path.join(f.out + '-2', 'layers.json')));
});

test('rejette une sélection vide, les paramètres invalides et le remplacement du résultat', (t) => {
  const f = fixture(t, ['b.']);
  for (const arg of [
    ['--alpha', '2'],
    ['--neighbors', '6'],
    ['--min-pixels', '0'],
    ['--box', '1,0,0,1'],
    ['--rgb', '12,0,0,11,0,0'],
    ['--box', '0,0,3,1'],
    ['--nonsense', '1'],
  ]) {
    assert.throws(() => extract([f.input, f.out, ...arg]));
    assert.equal(fs.existsSync(f.out), false);
  }
  extract([f.input, f.out]);
  assert.throws(() => extract([f.input, f.out]), /EEXIST/);
  assert.deepEqual(fs.readFileSync(f.input), f.bytes);
});
