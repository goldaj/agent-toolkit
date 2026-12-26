import { readFileSync, statSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { parseArgs } from 'node:util';
import { inspect } from './quality.mjs';

try {
  const { values, positionals } = parseArgs({
    options: {
      compare: { type: 'string' }, gates: { type: 'string' },
      strands: { type: 'boolean' },
      view: { type: 'string' }, chain: { type: 'string' },
    },
    allowPositionals: true,
  });
  if (positionals.length !== 1)
    throw new Error(
      'Usage: node inspect.mjs trace.json [--compare baseline.json] [--gates limits.json] [--chain root,joint,tip] [--strands] [--view new.html]',
    );
  const inputs = {};
  function load(path, key) {
    if (path === undefined) return undefined;
    if (statSync(path).size > 64 * 1024 * 1024) throw new Error('Each input is limited to 64 MiB');
    const bytes = readFileSync(path);
    inputs[key] = createHash('sha256').update(bytes).digest('hex');
    return JSON.parse(bytes.toString('utf8'));
  }
  const candidate = load(positionals[0], 'candidate');
  const baseline = load(values.compare, 'baseline');
  const chain = values.chain?.split(',').map(id => id.trim());
  const report = inspect(candidate, { baseline, chain, strands: values.strands, gates: load(values.gates, 'gates') });
  if (values.view !== undefined) {
    if (!baseline || !/\.html?$/i.test(values.view))
      throw new Error('--view requires --compare and a new HTML path');
    const template = readFileSync(new URL('../assets/view.html', import.meta.url), 'utf8');
    const grid = candidate.format === 'mesh-2d/v1';
    const xy = ({ x, y }) => ({ x, y });
    const traces = [candidate, baseline].map((trace) =>
      trace.frames.map((frame) => ({
        timeMs: frame.timeMs,
        points: (grid ? frame.mesh.points.flat() : frame.points).map(xy),
        targets: grid ? undefined : frame.targets?.map(xy),
      })),
    );
    const columns = grid ? candidate.reference.columns : null;
    const data = JSON.stringify({ traces, columns, unit: candidate.unit, chain: report.chain?.indices }).replaceAll('<', '\\u003c');
    writeFileSync(
      values.view,
      template.replace('__TRACES__', () => data),
      { flag: 'wx' },
    );
  }
  console.log(JSON.stringify({ ...report, inputsSha256: inputs }));
  if (report.evaluation?.passed === false) process.exitCode = 2;
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
