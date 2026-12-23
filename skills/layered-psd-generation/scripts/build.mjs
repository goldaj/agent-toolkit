/** Layer assembly derived from goldaj/vtube-physics-lab tools/wardrobe/layers.mjs (MIT). */
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { parseArgs } from 'node:util';
import { initializeCanvas, readPsd, writePsdBuffer } from 'ag-psd';
import { PNG } from 'pngjs';

const usage = 'node scripts/build.mjs LAYERS.json NEW_DIR [--sheet SHEET_ID]';
const check = (v, message) => {
  if (!v) throw new Error(message);
};
const hash = (data) => createHash('sha256').update(data).digest('hex');
const blank = (width, height) => ({ width, height, data: new Uint8ClampedArray(width * height * 4) });
initializeCanvas(() => {
  throw new Error('Canvas not supported');
}, blank);

// Normal blend, straight alpha. Round to eight bits after each layer, like the source Lab.
function composite(dst, src, x, y) {
  for (let j = 0; j < src.height; j++)
    for (let i = 0; i < src.width; i++) {
      const p = (j * src.width + i) * 4,
        q = ((y + j) * dst.width + x + i) * 4;
      const a = src.data[p + 3] / 255;
      if (a === 0) continue;
      const b = (dst.data[q + 3] / 255) * (1 - a);
      for (let c = 0; c < 3; c++) dst.data[q + c] = (a * src.data[p + c] + b * dst.data[q + c]) / (a + b);
      dst.data[q + 3] = 255 * (a + b);
    }
}

function readPng(root, { file, sha256 }, width, height) {
  check(
    typeof file === 'string' && !/[\\/:\0]/.test(file) && /\.png$/i.test(file),
    'Expected a local PNG filename',
  );
  const resolved = path.join(root, file);
  check(fs.lstatSync(resolved).isFile(), 'Expected a regular PNG file');
  const bytes = fs.readFileSync(resolved);
  const digest = hash(bytes);
  if (sha256 !== undefined) check(sha256 === digest, 'SHA-256 mismatch for ' + file);
  check(
    bytes.length >= 33 &&
      bytes.toString('ascii', 12, 16) === 'IHDR' &&
      bytes.readUInt32BE(16) === width &&
      bytes.readUInt32BE(20) === height &&
      bytes[24] === 8,
    'Wrong dimensions or bit depth for ' + file,
  );
  for (let i = 8; i + 12 <= bytes.length; i += 12 + bytes.readUInt32BE(i)) {
    check(
      !['acTL', 'iCCP'].includes(bytes.toString('ascii', i + 4, i + 8)),
      'Export a static sRGB PNG without embedded ICC first',
    );
  }
  const image = PNG.sync.read(bytes);
  check(image.width === width && image.height === height, 'Invalid PNG size');
  return { image, digest };
}

function normalize(spec, sheet) {
  if (!sheet) {
    check(spec.schema === 'goldaj.layers/v1', 'Expected goldaj.layers/v1 or --sheet for a Lab manifest');
    return spec;
  }
  check(spec.version === 1 && Array.isArray(spec.documents), 'Unsupported Lab manifest');
  const docs = spec.documents.filter((d) => d.id === sheet);
  check(docs.length === 1, 'Expected one matching sheet');
  const layers = spec.layers
    .filter((l) => l.sheet === sheet)
    .map(({ id, file, rect, sha256 }) => {
      check(typeof sha256 === 'string', 'Missing Lab layer digest');
      return { id, name: id, file, rect, sha256 };
    });
  return { size: docs[0].size, layers };
}

function verify(bytes, width, height, children, merged) {
  const reopened = readPsd(bytes, { useImageData: true, throwForMissingFeatures: true });
  check(
    reopened.width === width && reopened.height === height && reopened.children?.length === children.length,
    'PSD structure changed',
  );
  children.forEach(({ name, left, top, imageData }, i) => {
    const layer = reopened.children[i];
    check(
      name === layer.name &&
        left === layer.left &&
        top === layer.top &&
        imageData.width === layer.imageData?.width &&
        imageData.height === layer.imageData?.height &&
        imageData.data.equals(Buffer.from(layer.imageData.data)),
      'PSD layer mismatch for ' + name,
    );
  });
  // PSD stores partially transparent composite pixels over a white matte in 8-bit RGB.
  // Alpha is exact. Compare premultiplied colours to bound round-off after unmatting.
  let maxError = 0;
  const decoded = reopened.imageData.data;
  for (let i = 0; i < decoded.length; i += 4) {
    const alpha = merged.data[i + 3];
    check(decoded[i + 3] === alpha, 'PSD composite alpha mismatch');
    for (let c = 0; c < 3; c++) {
      maxError = Math.max(maxError, (Math.abs(decoded[i + c] - merged.data[i + c]) * alpha) / 255);
    }
  }
  check(maxError <= 1.5, 'PSD composite mismatch');
  return maxError;
}

export function build(args) {
  const { positionals, values } = parseArgs({
    args,
    allowPositionals: true,
    options: { sheet: { type: 'string' } },
  });
  check(positionals.length === 2, usage);
  const [file, out] = positionals;
  const input = fs.readFileSync(file);
  const { size, layers, preview } = normalize(JSON.parse(input.toString('utf8')), values.sheet);
  check(
    Array.isArray(size) &&
      size.length === 2 &&
      size.every((x) => Number.isInteger(x) && x > 0 && x <= 30000) &&
      size[0] * size[1] <= 32_000_000,
    'Invalid canvas size',
  );
  check(Array.isArray(layers) && layers.length && layers.length <= 2049, 'Invalid layer count');
  const [width, height] = size;
  const root = path.dirname(file),
    merged = blank(width, height),
    children = [],
    inputs = [],
    seen = new Set();
  let total = 0;
  for (const layer of layers) {
    const { id, name = id, rect } = layer;
    check(typeof id === 'string' && id.trim() && !seen.has(id), 'Missing or duplicate layer id');
    seen.add(id);
    check(
      typeof name === 'string' && name.trim() && name.length <= 255 && !name.includes('\0'),
      'Invalid layer name',
    );
    check(
      Object.keys(layer).every((k) =>
        ['file', 'name', 'rect', 'sha256', 'id', 'pixels', 'review'].includes(k),
      ),
      'Unknown layer fields. Only visible normal pixel layers are supported.',
    );
    check(
      Array.isArray(rect) && rect.length === 4 && rect.every(Number.isSafeInteger),
      'Expected rect [x,y,w,h]',
    );
    const [left, top, w, h] = rect;
    check(
      left >= 0 && top >= 0 && w > 0 && h > 0 && left + w <= width && top + h <= height,
      'Layer outside canvas: ' + id,
    );
    total += w * h;
    check(total <= 96_000_000, 'Excessive total crop area');
    const { image, digest } = readPng(root, layer, w, h);
    children.push({ name, left, top, imageData: image });
    composite(merged, image, left, top);
    inputs.push({ id, name, rect, file: layer.file, sha256: digest });
  }
  if (preview !== undefined) {
    const { image } = readPng(root, preview, width, height);
    check(image.data.equals(Buffer.from(merged.data)), 'Reference preview mismatch');
  }
  const psd = writePsdBuffer(
    { width, height, imageData: merged, children },
    { generateThumbnail: false, noBackground: true },
  );
  const maxPremultipliedError = verify(psd, width, height, children, merged);
  const png = PNG.sync.write({ width, height, data: Buffer.from(merged.data) });
  const report = {
    size,
    manifestSha256: hash(input),
    sheet: values.sheet,
    layers: inputs,
    psdSha256: hash(psd),
    previewSha256: hash(png),
    maxPremultipliedError,
    verified: true,
  };
  fs.mkdirSync(out);
  try {
    for (const [filename, value] of [
      ['document.psd', psd],
      ['preview.png', png],
      ['report.json', JSON.stringify(report, null, 2) + '\n'],
    ]) {
      fs.writeFileSync(path.join(out, filename), value, { flag: 'wx' });
    }
  } catch (error) {
    fs.rmSync(out, { recursive: true, force: true });
    throw error;
  }
  return {
    file: path.join(out, 'document.psd'),
    layers: children.length,
    sha256: report.psdSha256,
    verified: true,
  };
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  if (process.argv[2] === '--help') console.log(usage);
  else
    try {
      console.log(JSON.stringify(build(process.argv.slice(2))));
    } catch (error) {
      console.error(error.message);
      process.exitCode = 1;
    }
}
