// Receives already validated, time-aligned motion traces from inspect().
const distance = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);

function travel(frames, index) {
  let path = 0, speed = 0, peakMs = null;
  let previousVelocity;
  let acceleration = 0;
  for (let i = 1; i < frames.length; ++i) {
    const from = frames[i - 1], to = frames[i];
    const a = from.points[index], b = to.points[index];
    const seconds = (to.timeMs - from.timeMs) / 1000;
    const timeMs = from.timeMs + seconds * 500;
    const displacement = distance(a, b);
    path += displacement;
    if (displacement / seconds > speed) {
      speed = displacement / seconds;
      peakMs = timeMs;
    }
    const velocity = { x: (b.x - a.x) / seconds, y: (b.y - a.y) / seconds, timeMs };
    if (previousVelocity) {
      acceleration = Math.max(acceleration,
        distance(velocity, previousVelocity) * 1000 / (timeMs - previousVelocity.timeMs));
    }
    previousVelocity = velocity;
  }
  return { path, peakSpeedPerSec: speed, peakSpeedMs: peakMs,
    peakAccelerationPerSec2: frames.length > 2 ? acceleration : null };
}

function length(frames, i, j) {
  const values = frames.map(({ points }) => distance(points[i], points[j]));
  const first = values[0];
  if (!first) throw new RangeError('Chain segment has zero initial projected length');
  const min = Math.min(...values);
  return { initial: first, minRatio: min / first, maxRatio: Math.max(...values) / first,
    minMs: frames[values.indexOf(min)].timeMs };
}

export function inspectChain(candidate, baseline, ids) {
  if (candidate.format !== 'motion-2d/v1' || !Array.isArray(ids) || ids.length !== 3 ||
      new Set(ids).size !== 3 || ids.some(id => !candidate.pointIds.includes(id))) {
    throw new RangeError('Expected three distinct motion pointIds in root,joint,tip order');
  }
  const indices = ids.map(id => candidate.pointIds.indexOf(id));
  function measure({ frames }) {
    if (frames.length < 2) throw new RangeError('Chain needs at least two frames');
    const [root, joint, tip] = indices;
    return {
      root: travel(frames, root),
      joint: travel(frames, joint),
      tip: travel(frames, tip),
      proximal: length(frames, root, joint),
      distal: length(frames, joint, tip),
    };
  }
  return { ids, indices, candidate: measure(candidate),
    baseline: baseline === undefined ? null : measure(baseline) };
}
