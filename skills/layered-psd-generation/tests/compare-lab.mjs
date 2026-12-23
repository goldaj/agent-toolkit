/** Optional cross-project regression. Supply the trusted path to the Lab's layers.mjs. */
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { PNG } from 'pngjs';
import { build } from '../scripts/build.mjs';

if (process.argv.length !== 3)
  throw new Error('node tests/compare-lab.mjs PATH_TO_LAB/tools/wardrobe/layers.mjs');
const lab = await import(pathToFileURL(path.resolve(process.argv[2])).href);
const extract = fileURLToPath(new URL('../../image-layer-extraction/scripts/extract.mjs', import.meta.url));
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'compare-psd-'));
try {
  const data = Buffer.alloc(64 * 64 * 4);
  for (let y = 0; y < 64; y++)
    for (let x = 0; x < 64; x++) {
      const radius2 = (x - 48) ** 2 + (y - 48) ** 2;
      if ((x - 20) ** 2 + (y - 20) ** 2 < 16 ** 2 || (radius2 < 14 ** 2 && radius2 > 6 ** 2)) {
        data.set([4 * x, 4 * y, x + y, 1 + ((x * 91 + y * 14) % 255)], (64 * y + x) * 4);
      }
    }
  const input = PNG.sync.write({ width: 64, height: 64, data });
  const file = path.join(dir, 'icons.png');
  fs.writeFileSync(file, input);
  const split = spawnSync(process.execPath, [extract, file, path.join(dir, 'split')]);
  assert.equal(split.status, 0, split.stderr.toString());
  const portable = build([path.join(dir, 'split/layers.json'), path.join(dir, 'portable')]);
  assert.equal(portable.layers, 2);
  assert.deepEqual(fs.readFileSync(path.join(dir, 'portable/preview.png')), input);
  const sheet = {
    id: 'Icons',
    file: 'icons.png',
    size: [64, 64],
    transform: [1, 1, 1, 1],
    pieces: [
      {
        id: 'Coin',
        rows: [
          [0, 1, 38],
          [38, 1, 38],
        ],
        holes: [
          [
            [9, 8, 19],
            [22, 9, 20],
          ],
        ],
      },
      {
        id: 'Ring',
        rows: [
          [32, 31, 63],
          [63, 31, 63],
        ],
      },
    ],
  };
  lab.build(
    { version: 1, rig: { selector: { id: 'ParamLook' } }, atlasSize: 256, sheets: [sheet] },
    dir,
    path.join(dir, 'lab'),
  );
  const reconstructed = build([
    path.join(dir, 'lab/layers.json'),
    path.join(dir, 'rebuilt'),
    '--sheet',
    'Icons',
  ]);
  for (const [original, result] of [
    ['Icons.psd', 'document.psd'],
    ['Icons.preview.png', 'preview.png'],
  ]) {
    assert.deepEqual(
      fs.readFileSync(path.join(dir, 'lab', original)),
      fs.readFileSync(path.join(dir, 'rebuilt', result)),
    );
  }
  console.log(
    JSON.stringify({
      verified: true,
      source: lab.hash(input),
      portable: portable.sha256,
      lab: reconstructed.sha256,
    }),
  );
} finally {
  fs.rmSync(dir, { recursive: true, force: true });
}
