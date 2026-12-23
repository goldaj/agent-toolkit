/** Deterministic supersampled RGBA shapes with disconnected and translucent regions. */
const fs = require('fs');
const { PNG } = require('node:module').createRequire(
  require('node:path').resolve(__dirname, '../skills/image-layer-extraction/package.json'),
)('pngjs');
const out = process.argv[2];
const w = 480,
  h = 128,
  count = 16,
  im = new PNG({ width: w, height: h });
const dist = (x, y) => Math.hypot(x, y);
const line = (x, y, ax, ay, bx, by) => {
  let dx = bx - ax,
    dy = by - ay,
    k = Math.min(1, Math.max(0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)));
  return Math.hypot(x - ax - k * dx, y - ay - k * dy);
};
const parts = [
  [
    'Recherche',
    [97, 161, 255],
    [34, 75, 222],
    0,
    (x, y) => Math.abs(dist(x + 9, y + 9) - 24) < 5.4 || line(x, y, 8, 8, 32, 32) < 5.4,
  ],
  [
    'Lecture',
    [246, 152, 105],
    [208, 38, 77],
    1,
    (x, y) => dist(x, y) < 38 && !(x >= -10 && x <= 19 && Math.abs(y) < (19 - x) * 0.625),
  ],
  ['Sélection · contour', [55, 223, 187], [0, 132, 147], 2, (x, y) => Math.abs(dist(x, y) - 33) < 5.2],
  ['Sélection · centre', [55, 223, 187], [0, 132, 147], 2, (x, y) => dist(x, y) < 17.4],
  [
    'Favori',
    [190, 147, 252],
    [109, 51, 218],
    3,
    (x, y) => {
      let v = [
        [-25, 33],
        [-25, -32],
        [25, -32],
        [25, 33],
        [0, 17],
      ];
      return v.some(([a, b], i) => line(x, y, a, b, ...v[(i + 1) % 5]) < 5.4);
    },
  ],
];
const expected = [];
for (let [name, c1, c2, t, test] of parts) {
  let x0 = w,
    x1 = 0,
    y0 = h,
    y1 = 0,
    pixels = 0,
    partial = 0;
  for (let j = 16; j < 112; j++)
    for (let i = 12 + t * 120; i < 108 + t * 120; i++) {
      let v = 0;
      for (let jj = 0; jj < count; jj++)
        for (let ii = 0; ii < count; ii++)
          if (test(i - (t * 120 + 60) + (ii + 0.5) / count, j - 64 + (jj + 0.5) / count)) v++;
      let a = Math.round((255 * v) / (count * count));
      if (!a) continue;
      let off = (j * w + i) * 4;
      if (im.data[off + 3]) throw Error('overlap');
      let u = Math.min(1, Math.max(0, (j - 24) / 80));
      for (let k = 0; k < 3; k++) im.data[off + k] = Math.round(c1[k] * (1 - u) + c2[k] * u);
      im.data[off + 3] = a;
      if (a < 255) partial++;
      x0 = Math.min(x0, i);
      x1 = Math.max(x1, i);
      y0 = Math.min(y0, j);
      y1 = Math.max(y1, j);
      pixels++;
    }
  expected.push({ name, rect: [x0, y0, x1 - x0 + 1, y1 - y0 + 1], pixels, partial });
}
fs.writeFileSync(out + '/source.png', PNG.sync.write(im));
fs.writeFileSync(out + '/expected.json', JSON.stringify(expected, null, 2) + '\n');
