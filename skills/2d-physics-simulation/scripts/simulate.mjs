import { readFileSync, statSync } from 'node:fs';
import { simulate } from './springs.mjs';
import { createHash } from 'node:crypto';

try {
  const [path, ...extra] = process.argv.slice(2);
  if (!path || extra.length) throw new Error('Usage: node simulate.mjs config.json');
  if (statSync(path).size > 512000) throw new Error('Configuration exceeds 512000 bytes');
  const bytes = readFileSync(path);
  const config = JSON.parse(bytes.toString('utf8'));
  const trace = simulate(config);
  const hash = (data) => createHash('sha256').update(data).digest('hex');
  trace.simulation.inputSha256 = hash(bytes);
  trace.driverSha256 = hash(JSON.stringify([config.points, config.replay]));
  console.log(JSON.stringify(trace));
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
