// Input already checked by inspectTrace. The targets are the posed host
// *before* secondary motion, in exactly the same coordinate system.
export function inspectStrands(candidate, baseline) {
  if (candidate.format !== 'motion-2d/v1' || !candidate.frames[0].targets) {
    throw new RangeError('Strands require motion-2d/v1 points with targets');
  }
  const pairs = new Map();
  candidate.pointIds.forEach((id, i) => {
    const m = /^(.+)\.(root|tip)$/.exec(id);
    if (!m || !m[1].trim()) throw new RangeError('Expected name.root and name.tip markers');
    if (!pairs.has(m[1])) pairs.set(m[1], {});
    pairs.get(m[1])[m[2]] = i;
  });
  const indices = [...pairs.values()];
  if (indices.some(({ root, tip }) => root === undefined || tip === undefined)) {
    throw new RangeError('Unpaired strand marker');
  }
  function measure({ frames }) {
    let maxRootSlip = 0,
      maxRelativeTipTravel = 0;
    let squared = 0,
      variance = 0;
    const tips = indices.map(() => ({ x: 0, y: 0 }));
    for (const { points, targets } of frames) {
      let x = 0,
        y = 0;
      for (let k = 0; k < indices.length; k++) {
        const { root, tip } = indices[k];
        const rx = points[root].x - targets[root].x;
        const ry = points[root].y - targets[root].y;
        maxRootSlip = Math.max(maxRootSlip, Math.hypot(rx, ry));
        const dx = points[tip].x - targets[tip].x - rx;
        const dy = points[tip].y - targets[tip].y - ry;
        maxRelativeTipTravel = Math.max(maxRelativeTipTravel, Math.hypot(dx, dy));
        squared += dx * dx + dy * dy;
        tips[k].x = dx;
        tips[k].y = dy;
        x += dx;
        y += dy;
      }
      x /= indices.length;
      y /= indices.length;
      for (const v of tips) variance += (v.x - x) ** 2 + (v.y - y) ** 2;
    }
    const n = indices.length * frames.length;
    return {
      maxRootSlip,
      maxRelativeTipTravel,
      rmsRelativeTipTravel: Math.sqrt(squared / n),
      rmsSpread: indices.length > 1 ? Math.sqrt(variance / n) : null,
    };
  }
  return {
    count: indices.length,
    candidate: measure(candidate),
    baseline: baseline === undefined ? null : measure(baseline),
  };
}
