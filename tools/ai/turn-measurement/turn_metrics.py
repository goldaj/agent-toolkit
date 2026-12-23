"""Local rolling latency/usage aggregation, extracted from Jade turn_metrics.

No network, inference, request binding, identities or text needed. Use known
numeric observations, coarse neutral group names and short-lived sample IDs.
"""
from __future__ import annotations

from collections import defaultdict, deque
import math
import time


def _percentile(values, q):
    if not values:
        return None
    ordered = sorted(values)
    pos = (len(ordered) - 1) * q
    left = int(pos)
    right = min(len(ordered) - 1, left + 1)
    return round(ordered[left] + (ordered[right] - ordered[left]) * (pos - left), 1)

class TurnMetrics:
    def __init__(self, *, max_samples=128, clock=time.monotonic,
                 phase_prefixes=("memory", "llm", "delivery"),
                 duration_stages=("stt_duration",)):
        if type(max_samples) is not int or max_samples <= 0:
            raise ValueError("max_samples must be a positive integer")
        self.max_samples = max_samples
        self.phase_prefixes = tuple(phase_prefixes)
        self.duration_stages = tuple(duration_stages)
        self.clock = clock
        self.pending = {}
        self.samples = defaultdict(lambda: deque(maxlen=self.max_samples))

    def begin(self, turn, platform, modality, queued_at):
        self.pending[turn] = {
            "key": (platform, modality),
            "queued_at": queued_at,
            "stages": {},
        }

    def mark(self, turn, stage):
        current = self.pending.get(turn)
        if current is None:
            return
        # Do not store contents, identities, participant names or channel IDs.
        current["stages"].setdefault(stage, round(
            (self.clock() - current["queued_at"]) * 1000, 1))

    def duration(self, turn, stage, milliseconds):
        """A known pre-runtime duration; not a pseudo wall-clock timestamp."""
        current = self.pending.get(turn)
        if (current is not None and stage in self.duration_stages
                and type(milliseconds) in (int, float)
                and math.isfinite(milliseconds) and milliseconds >= 0):
            current["stages"].setdefault(stage, round(milliseconds, 1))

    def add_tokens(self, turn, *, input_tokens, output_tokens):
        current = self.pending.get(turn)
        if current is None:
            return
        if (type(input_tokens) is not int or input_tokens < 0
                or type(output_tokens) is not int or output_tokens < 0):
            return  # Do not infer or aggregate unknown/invalid usage.
        current["input_tokens"] = current.get("input_tokens", 0) + input_tokens
        current["output_tokens"] = current.get("output_tokens", 0) + output_tokens

    def end(self, turn, outcome="complete"):
        current = self.pending.pop(turn, None)
        if current is None:
            return
        row = dict(current["stages"])
        if "input_tokens" in current:
            row["input_tokens"] = current["input_tokens"]
            row["output_tokens"] = current["output_tokens"]
        if outcome == "complete":
            if "turn_failed" in row:
                outcome = "failed"
            elif "turn_cancelled" in row:
                outcome = "cancelled"
        # Markers are times since queue admission, not individual phase durations.
        # Report explicit deltas too so operators do not mistake one for the other.
        for prefix in self.phase_prefixes:
            start = row.get(prefix + "_start")
            finish = row.get(prefix + "_end")
            if (isinstance(start, (int, float))
                    and isinstance(finish, (int, float)) and finish >= start):
                row[prefix + "_duration_ms"] = round(finish - start, 1)
        row["total_ms"] = round((self.clock() - current["queued_at"]) * 1000, 1)
        row["outcome"] = outcome
        self.samples[current["key"]].append(row)

    def summary(self):
        result = []
        for (platform, modality), samples in sorted(self.samples.items()):
            data = list(samples)
            points = {}
            stages = sorted({k for record in data for k in record
                             if k not in ("outcome", "input_tokens", "output_tokens")})
            for stage in stages:
                values = [record[stage] for record in data
                          if isinstance(record.get(stage), (int, float))
                          and math.isfinite(record[stage])]
                points[stage] = {"n": len(values), "p50_ms": _percentile(values, 0.5),
                                 "p95_ms": _percentile(values, 0.95)}
            result.append({"platform": platform, "modality": modality,
                           "samples": len(data), "latency": points,
                           "failed": sum(x["outcome"] != "complete" for x in data),
                           "usage": {
                               "n": sum("input_tokens" in item for item in data),
                               "input_tokens": sum(item.get("input_tokens", 0) for item in data),
                               "output_tokens": sum(item.get("output_tokens", 0) for item in data),
                           },
                           "first_audible_ms": None,  # device/OS cannot confirm ears
                           "cost_usd": None})  # no unverified unit-price estimate
        return result
