#!/usr/bin/env python3
"""Measure estimated local motion during hypothetical delay, not actual latency or ground truth."""
import argparse
from bisect import bisect_left
import json
import math
from pathlib import Path
from statistics import median

MS = 1_000_000


def load_poses(path):
    """JSON array of [timestamp_ns, segment_id, xyz_m, optical_axis_unit]."""
    with Path(path).open(encoding="utf-8") as handle:
        rows = json.load(handle)
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a non-empty array of poses")
    last_time, last_segment = -1, -1
    for row in rows:
        if not isinstance(row, list) or len(row) != 4:
            raise ValueError("Expected [timestamp_ns, segment_id, xyz_m, optical_axis_unit]")
        t, segment, xyz, axis = row
        if type(t) is not int or t <= last_time or type(segment) is not int or segment < 0 or segment < last_segment:
            raise ValueError("Timestamps must increase; non-negative segment IDs must not decrease")
        for value in (xyz, axis):
            if not isinstance(value, list) or len(value) != 3 or not all(type(v) in (float,int) and math.isfinite(v) for v in value):
                raise ValueError("Expected finite 3D vectors")
        if not math.isclose(math.hypot(*axis), 1.0, abs_tol=0.001):
            raise ValueError("Optical axis must be a unit vector")
        last_time, last_segment = t, segment
    return rows


def measure(poses, delay_ms, tolerance_ms=55):
    """Validated poses in SI units; return distance in cm and angular change in degrees."""
    if type(delay_ms) is not int or delay_ms <= 0 or type(tolerance_ms) is not int or tolerance_ms < 0:
        raise ValueError("Delay must be a positive integer and tolerance a non-negative integer")
    times = [p[0] for p in poses]
    travel, angle = [], []
    for t, group, xyz, axis in poses:
        arrival = t+delay_ms*MS
        j = bisect_left(times, arrival)
        if j == len(times):
            break
        later, next_group, now, new_axis = poses[j]
        if group != next_group or later-arrival > tolerance_ms*MS:
            continue
        travel.append(100*math.dist(xyz, now))
        cosine = sum(a*b for a, b in zip(axis, new_axis))
        angle.append(math.degrees(math.acos(max(-1., min(1., cosine)))))
    return travel, angle



def summary(samples):
    if not samples:
        return {"count": 0, "median": None, "p95": None}
    return {"count": len(samples), "median": median(samples),
            "p95": sorted(samples)[math.ceil(.95*len(samples))-1]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--delay", type=int, nargs="+", default=[100, 300, 600])
    parser.add_argument("--tolerance", type=int, default=55, help="maximum additional sampling delay in ms")
    args = parser.parse_args()
    try:
        poses = load_poses(args.path)
        results = []
        for delay in args.delay:
            travel, angle = measure(poses, delay, args.tolerance)
            results.append({"delay_ms": delay, "travel_cm": summary(travel), "look_rotation_deg": summary(angle)})
        print(json.dumps(results, indent=2, allow_nan=False))
    except (ValueError, OSError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
