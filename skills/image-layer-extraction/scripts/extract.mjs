/** Split visible PNG pixels into exact, non-overlapping components in source coordinates. */
import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { parseArgs } from 'node:util';
import { pathToFileURL } from 'node:url';
import { PNG } from 'pngjs';

const hash = (data) => createHash('sha256').update(data).digest('hex');
const ensure = (ok, message) => {
  if (!ok) throw new Error(message);
};
const usage =
  'node scripts/extract.mjs INPUT.png NEW_DIR [--alpha 1] [--min-pixels 1] [--neighbors 8] [--box X,Y,RIGHT,BOTTOM] [--rgb R,G,B,R,G,B]';

function parseInts(value, count) {
  const values = value.split(',');
  ensure(
    values.length === count && values.every((x) => /^\d+$/.test(x) && Number.isSafeInteger(+x)),
    'Expected ' + count + ' non-negative integer(s)',
  );
  return values.map(Number);
}

function decode(bytes) {
  ensure(
    bytes.length >= 33 &&
      bytes.toString('ascii', 12, 16) === 'IHDR' &&
      bytes.readUInt32BE(16) * bytes.readUInt32BE(20) <= 32_000_000 &&
      bytes[24] === 8,
    'Expected 8-bit PNG up to 32 million pixels',
  );
  for (let i = 8; i + 12 <= bytes.length; i += 12 + bytes.readUInt32BE(i)) {
    ensure(
      !['acTL', 'iCCP'].includes(bytes.toString('ascii', i + 4, i + 8)),
      'Export a static sRGB PNG without embedded ICC first',
    );
  }
  return PNG.sync.read(bytes);
}

// Label horizontal spans, joining adjacent rows. Preserve all spans of holes and thin loops.
function components(im, { box, rgb, alpha, neighbors, minimum }) {
  const { width, height, data } = im;
  const [x0, y0, x1, y1] = box ?? [0, 0, width, height];
  ensure(x0 < x1 && x1 <= width && y0 < y1 && y1 <= height, 'Invalid box');
  ensure([4, 8].includes(neighbors) && alpha >= 1 && alpha <= 255 && minimum >= 1, 'Invalid thresholds');
  ensure(!rgb || rgb.slice(0, 3).every((v, i) => v <= rgb[i + 3] && rgb[i + 3] <= 255), 'Invalid RGB bounds');
  function selected(x, y) {
    const p = 4 * (y * width + x);
    if (data[p + 3] < alpha) return false;
    if (rgb)
      for (let k = 0; k < 3; k++) {
        if (data[p + k] < rgb[k] || data[p + k] > rgb[k + 3]) return false;
      }
    return true;
  }
  const spans = [];
  function find(k) {
    while (spans[k].parent !== k) {
      spans[k].parent = spans[spans[k].parent].parent;
      k = spans[k].parent;
    }
    return k;
  }
  let prev = [];
  const gap = neighbors === 8 ? 1 : 0;
  for (let y = y0; y < y1; y++) {
    const row = [];
    let first = 0;
    for (let x = x0; x < x1; ) {
      if (!selected(x, y)) {
        x++;
        continue;
      }
      const left = x++;
      while (x < x1 && selected(x, y)) x++;
      ensure(spans.length < 500_000, 'Too many spans. Narrow the box or RGB filter.');
      const id = spans.length;
      spans.push({ left, end: x, y, parent: id });
      row.push(id);
      while (first < prev.length && spans[prev[first]].end + gap <= left) first++;
      for (let j = first; j < prev.length && spans[prev[j]].left < x + gap; j++) {
        spans[find(prev[j])].parent = id;
      }
    }
    prev = row;
  }
  const groups = new Map();
  for (let i = 0; i < spans.length; i++) {
    const id = find(i),
      span = spans[i];
    if (!groups.has(id))
      groups.set(id, { left: width, end: 0, top: span.y, spans: [], pixels: 0, splitRows: 0 });
    const g = groups.get(id);
    g.left = Math.min(g.left, span.left);
    g.end = Math.max(g.end, span.end);
    if (g.spans.at(-1)?.y === span.y) g.splitRows++;
    g.bottom = span.y + 1;
    g.pixels += span.end - span.left;
    g.spans.push(span);
  }
  return [...groups.values()]
    .filter((g) => g.pixels >= minimum)
    .sort((a, b) => b.pixels - a.pixels || a.left - b.left || a.top - b.top);
}

export function extract(args) {
  const { positionals, values } = parseArgs({
    args,
    allowPositionals: true,
    options: Object.fromEntries(
      ['box', 'rgb', 'alpha', 'neighbors', 'min-pixels'].map((k) => [k, { type: 'string' }]),
    ),
  });
  ensure(positionals.length === 2, usage);
  const [input, out] = positionals;
  const settings = {
    box: values.box && parseInts(values.box, 4),
    rgb: values.rgb && parseInts(values.rgb, 6),
    alpha: parseInts(values.alpha ?? '1', 1)[0],
    minimum: parseInts(values['min-pixels'] ?? '1', 1)[0],
    neighbors: parseInts(values.neighbors ?? '8', 1)[0],
  };
  const bytes = fs.readFileSync(input);
  const { width, height, data } = decode(bytes);
  const groups = components({ width, height, data }, settings);
  ensure(groups.length, 'No component matches the selection');
  ensure(groups.length <= 2048, 'More than 2048 components. Increase --min-pixels.');
  const area = groups.reduce((s, g) => s + (g.end - g.left) * (g.bottom - g.top), 0);
  ensure(area + width * height <= 96_000_000, 'Excessive total crop area');
  const rebuilt = Buffer.alloc(data.length),
    remaining = Buffer.from(data),
    layers = [];
  fs.mkdirSync(out);
  const write = (file, value) => fs.writeFileSync(path.join(out, file), value, { flag: 'wx' });
  function save(id, rect, pixels, count, review) {
    const [x, y, w, h] = rect;
    const encoded = PNG.sync.write({ width: w, height: h, data: pixels });
    const decoded = PNG.sync.read(encoded);
    for (let j = 0; j < h; j++)
      for (let i = 0; i < w; i++) {
        const p = 4 * (j * w + i),
          q = 4 * ((y + j) * width + x + i);
        if (!decoded.data[p + 3]) continue;
        ensure(!rebuilt[q + 3], 'Unexpected overlap');
        rebuilt.writeUInt32BE(decoded.data.readUInt32BE(p), q);
      }
    write(id + '.png', encoded);
    layers.push({ id, name: id, file: id + '.png', rect, sha256: hash(encoded), pixels: count, review });
  }
  try {
    groups.forEach((g, index) => {
      const w = g.end - g.left,
        h = g.bottom - g.top;
      const pixels = Buffer.alloc(4 * w * h);
      for (const { y, left, end } of g.spans) {
        const a = 4 * (y * width + left),
          b = 4 * (y * width + end);
        data.copy(pixels, 4 * ((y - g.top) * w + left - g.left), a, b);
        remaining.fill(0, a, b);
      }
      save(
        'part-' + String(index + 1).padStart(4, '0'),
        [g.left, g.top, w, h],
        pixels,
        g.pixels,
        g.splitRows > 0 || h === 1 || (w === width && h === height),
      );
    });
    let count = 0;
    for (let p = 3; p < remaining.length; p += 4) if (remaining[p]) count++;
    if (count) save('remainder', [0, 0, width, height], remaining, count, true);
    for (let p = 0; p < data.length; p += 4) {
      ensure(
        data[p + 3] === rebuilt[p + 3] && (!data[p + 3] || data.readUInt32BE(p) === rebuilt.readUInt32BE(p)),
        'Recomposition mismatch',
      );
    }
    const preview = PNG.sync.write({ width, height, data: rebuilt });
    write('preview.png', preview);
    const manifest = {
      schema: 'goldaj.layers/v1',
      size: [width, height],
      sourceSha256: hash(bytes),
      settings,
      layers,
      preview: { file: 'preview.png', sha256: hash(preview) },
    };
    write('layers.json', JSON.stringify(manifest, null, 2) + '\n');
    return {
      components: groups.length,
      remainderPixels: count,
      review: layers.filter((l) => l.review).map((l) => l.id),
      manifest: path.join(out, 'layers.json'),
      verified: true,
    };
  } catch (error) {
    fs.rmSync(out, { recursive: true, force: true });
    throw error;
  }
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  if (process.argv[2] === '--help') console.log(usage);
  else
    try {
      console.log(JSON.stringify(extract(process.argv.slice(2))));
    } catch (error) {
      console.error(error.message);
      process.exitCode = 1;
    }
}
