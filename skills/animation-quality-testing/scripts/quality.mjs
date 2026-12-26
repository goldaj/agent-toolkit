// Wrap the unchanged geometry kernel. Accept both standalone point traces
// and rectangular meshes from any renderer using indexed, stable UVs.
import { inspectStrands } from './strands.mjs';
import { inspectChain } from './chain.mjs';
import { isDeepStrictEqual } from 'node:util';
import { inspectGarmentSequence } from './garment-quality.mjs';

const distance = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const peak = (values) => Math.max(...values);
const same = (a, b, label) => {
  if (!isDeepStrictEqual(a, b)) throw new RangeError('Mismatch: ' + label);
};
function checkPoints(points, count) {
  if (
    !Array.isArray(points) ||
    points.length !== count ||
    points.some((p) => !Number.isFinite(p?.x) || !Number.isFinite(p?.y))
  ) {
    throw new RangeError('Invalid or missing 2D coordinates');
  }
}
function maxDistance(a, b) {
  let worst = 0;
  for (let i = 0; i < a.length; i++) worst = Math.max(worst, distance(a[i], b[i]));
  return worst;
}
function motion({ pointIds, frames }) {
  if (
    !Array.isArray(pointIds) ||
    !pointIds.length ||
    pointIds.length > 20000 ||
    pointIds.length !== new Set(pointIds).size ||
    pointIds.some((id) => typeof id !== 'string' || !id.trim() || id.length > 80)
  ) {
    throw new RangeError('Invalid or duplicate pointIds');
  }
  const tracked = Object.hasOwn(frames[0], 'targets');
  let previous;
  const samples = frames.map(({ timeMs, points, targets }) => {
    checkPoints(points, pointIds.length);
    if (tracked) checkPoints(targets, pointIds.length);
    else if (targets !== undefined) throw new RangeError('Inconsistent targets');
    if (!Number.isFinite(timeMs) || timeMs < 0 || (previous && timeMs <= previous.timeMs)) {
      throw new RangeError('Expected strictly increasing timestamps in milliseconds');
    }
    const speed = previous
      ? maxDistance(points, previous.points) / ((timeMs - previous.timeMs) / 1000)
      : null;
    previous = { timeMs, points };
    return {
      timeMs,
      maxVertexSpeedPerSec: speed,
      maxTargetError: tracked ? maxDistance(points, targets) : null,
    };
  });
  return {
    sampleCount: frames.length,
    pointCount: pointIds.length,
    maxVertexSpeedPerSec:
      frames.length === 1 ? null : peak(samples.slice(1).map((s) => s.maxVertexSpeedPerSec)),
    maxTargetError: tracked ? peak(samples.map((s) => s.maxTargetError)) : null,
    samples,
  };
}
function inspectTrace(input) {
  const { format, unit, frames, reference } = input;
  if (
    typeof unit !== 'string' ||
    !unit.trim() ||
    unit.length > 64 ||
    !Array.isArray(frames) ||
    !frames.length ||
    frames.length > 10000
  ) {
    throw new RangeError('Expected a unit and 1..10000 frames');
  }
  if (format === 'motion-2d/v1') return motion(input);
  if (format !== 'mesh-2d/v1') throw new RangeError('Unknown format');
  const native = frames.map(({ timeMs, mesh, anchors }) => {
    if (anchors === undefined) return { timeMs, mesh };
    checkPoints(anchors, 2);
    return { timeMs, mesh, pose: { shoulderLeft: anchors[0], shoulderRight: anchors[1] } };
  });
  const { provenance, ...metrics } = inspectGarmentSequence(native, reference);
  return metrics;
}

function compare(candidate, baseline) {
  for (const key of ['format', 'unit', 'driverSha256', 'pointIds', 'reference']) {
    same(candidate[key], baseline[key], key);
  }
  same(candidate.frames.length, baseline.frames.length, 'sample count');
  const grid = candidate.format === 'mesh-2d/v1';
  const vertices = (f) => (grid ? f.mesh.points.flat() : f.points);
  let maxPositionDelta = 0,
    sumSquared = 0,
    count = 0;
  const samples = candidate.frames.map((a, i) => {
    const b = baseline.frames[i];
    same(a.timeMs, b.timeMs, 'timestamps');
    if (grid) same(a.anchors, b.anchors, 'anchors');
    else same(a.targets, b.targets, 'targets');
    const left = vertices(a),
      right = vertices(b);
    let delta = 0;
    for (let j = 0; j < left.length; j++) {
      const d = distance(left[j], right[j]);
      delta = Math.max(delta, d);
      sumSquared += d * d;
      count++;
    }
    maxPositionDelta = Math.max(maxPositionDelta, delta);
    return { timeMs: a.timeMs, maxPositionDelta: delta };
  });
  return { maxPositionDelta, rmsPositionDelta: Math.sqrt(sumSquared / count), samples };
}

function evaluate(metrics, delta, gates) {
  if (!gates || typeof gates !== 'object' || Array.isArray(gates) || !Object.keys(gates).length) {
    throw new RangeError('Expected explicit nonempty gates');
  }
  const failures = [];
  const available = { ...metrics, ...delta };
  for (const [metric, threshold] of Object.entries(gates)) {
    if (
      !/^(?:minAreaRatio|maxAreaRatio|minEdgeStretch|maxEdgeStretch|maxAnchorSlip|maxVertexSpeedPerSec|invertedTriangles|collapsedTriangles|maxTargetError|maxPositionDelta|rmsPositionDelta)$/.test(
        metric,
      ) ||
      !Number.isFinite(threshold) ||
      threshold < 0
    )
      throw new RangeError('Invalid gate: ' + metric);
    const observed = available[metric];
    if (!Number.isFinite(observed)) throw new RangeError('Unavailable metric: ' + metric);
    if (metric.startsWith('min') ? observed < threshold : observed > threshold) {
      failures.push({ metric, observed, threshold });
    }
  }
  return { passed: !failures.length, failures, gates };
}

function ensureFinite(obj) {
  if (typeof obj === 'number' && !Number.isFinite(obj)) throw new RangeError('Numerical overflow');
  if (obj && typeof obj === 'object') Object.values(obj).forEach(ensureFinite);
}
export function inspect(candidate, { baseline, gates, chain, strands } = {}) {
  const metrics = inspectTrace(candidate);
  const referenceMetrics = baseline === undefined ? null : inspectTrace(baseline);
  const delta = baseline === undefined ? null : compare(candidate, baseline);
  const report = {
    format: 'animation-quality/v1',
    unit: candidate.unit,
    scope: 'geometry-only',
    metrics,
    referenceMetrics,
    delta,
    evaluation: gates === undefined ? null : evaluate(metrics, delta, gates),
  };
  if (chain !== undefined) report.chain = inspectChain(candidate, baseline, chain);
  if (strands) report.strands = inspectStrands(candidate, baseline);
  ensureFinite(report);
  return report;
}
