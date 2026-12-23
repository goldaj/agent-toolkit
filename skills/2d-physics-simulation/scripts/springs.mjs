/** A fixed-step integrator for independent 2D followers driven by a versioned replay.
 * Preserve the reference Lab modules unchanged. Intermediate display samples must
 * never feed the next fixed step or alter the trajectory. */
import { sampleReplay, validateReplay } from './replay.mjs';
import { springStep } from './physics.mjs';

function checkFields(value, allowed) {
  if (!value || typeof value !== 'object' || Array.isArray(value)) {
    throw new TypeError('Expected a settings object');
  }
  for (const key of Object.keys(value)) {
    if (!allowed.includes(key)) throw new TypeError('Unknown setting: ' + key);
  }
}

function finite(value) {
  if (!Number.isFinite(value)) throw new RangeError('Numerical overflow');
  return value;
}

function advance(states, target, dt, settings) {
  return states.map((state, index) => {
    const next = springStep(state, target[index], dt, settings);
    finite(next.x);
    finite(next.v);
    return next;
  });
}

// For a semi-implicit Euler oscillator q = omega * dt. Stay inside the
// stability boundary q² + 4 * damping * q < 4, including at the largest step.
function rate(settings) {
  springStep({ x: 0, v: 0 }, 0, 0, settings); // validate even on very short traces
  let hz = 120;
  while (true) {
    const q = (2 * Math.PI * settings.frequency) / hz;
    if (q * q + 4 * settings.damping * q < 4) return hz;
    hz *= 2;
  }
}

export function simulate(config) {
  checkFields(config, ['format', 'unit', 'points', 'intervalMs', 'frequencyHz', 'dampingRatio', 'replay']);
  const { format, unit, points, intervalMs, frequencyHz = 2.4, dampingRatio = 0.74 } = config;
  if (
    format !== 'spring-2d/v1' ||
    typeof unit !== 'string' ||
    !unit.trim() ||
    unit.length > 64 ||
    !Number.isInteger(intervalMs) ||
    intervalMs < 1 ||
    !Array.isArray(points) ||
    !points.length ||
    points.length > 32
  ) {
    throw new RangeError('Invalid format, unit, capture interval or point count');
  }
  const replay = validateReplay(config.replay);
  const channelIds = new Set(replay.channels.map((c) => c.id));
  const names = new Set();
  for (const point of points) {
    checkFields(point, ['id', 'x', 'y']);
    if (
      typeof point.id !== 'string' ||
      !point.id.trim() ||
      point.id.length > 80 ||
      names.has(point.id) ||
      !channelIds.has(point.x) ||
      !channelIds.has(point.y)
    ) {
      throw new RangeError('Missing channel or invalid/duplicate point ID');
    }
    names.add(point.id);
  }
  const count = 1 + Math.ceil(replay.durationMs / intervalMs);
  if (count > 10000 || count * points.length > 100000) {
    throw new RangeError('Too many samples, increase intervalMs');
  }
  const settings = { frequency: frequencyHz, damping: dampingRatio };
  const solverHz = rate(settings);
  const step = 1000 / solverHz;
  const axes = points.flatMap((p) => [p.x, p.y]);
  const targetAt = (timeMs) => {
    const values = sampleReplay(replay, timeMs);
    return axes.map((axis) => finite(values[axis]));
  };
  const toPoints = (coords) => points.map((_, i) => ({ x: coords[2 * i], y: coords[2 * i + 1] }));
  const frames = [];
  let states = targetAt(0).map((x) => ({ x, v: 0 }));
  let tick = 0;
  for (let index = 0; index < count; index++) {
    const timeMs = Math.min(replay.durationMs, index * intervalMs);
    const whole = Math.floor(timeMs / step);
    while (tick < whole) {
      tick++;
      states = advance(states, targetAt(tick * step), step / 1000, settings);
    }
    const target = targetAt(timeMs);
    const remain = timeMs - tick * step;
    const displayed = remain > 1e-7 ? advance(states, target, remain / 1000, settings) : states;
    frames.push({ timeMs, points: toPoints(displayed.map((s) => s.x)), targets: toPoints(target) });
  }
  return {
    format: 'motion-2d/v1',
    unit,
    pointIds: [...names],
    simulation: { solverHz, frequencyHz, dampingRatio, intervalMs, durationMs: replay.durationMs },
    frames,
  };
}
