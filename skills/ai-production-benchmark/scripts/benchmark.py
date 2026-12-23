"""Measure one AI production interval or compare two matched observations."""

import argparse
import hashlib
import json
import re
import sys
from datetime import UTC, datetime
from decimal import Decimal, localcontext
from pathlib import Path

MATCH = ("case", "scope", "environment", "quality_gate")
COUNTERS = ("input", "cached", "output", "total")
META = ("run_id", "variant", *MATCH)


def fields(obj, allowed, label):
    if not isinstance(obj, dict) or set(obj).difference(allowed):
        raise ValueError(f"{label}: objet attendu ou champ inconnu")


def label_of(obj, key):
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key}: chaîne non vide requise")
    return value


def instant(obj, key):
    value = label_of(obj, key)
    if not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:[0-5]\d)", value
    ):
        raise ValueError(f"{key}: horodatage ISO avec fuseau requis")
    stamp = datetime.fromisoformat(value)
    return stamp.astimezone(UTC)


def number(value, field):
    if not re.fullmatch(r"[0-9]{1,18}(?:\.[0-9]{1,12})?", str(value)):
        raise ValueError(f"{field}: nombre décimal positif ou nul requis")
    return Decimal(value)


def measure_tokens(start, end, problems):
    """Treat cache reads as a subset of input, including at the two bounds."""
    result = dict.fromkeys((*COUNTERS, "uncached_input", "excluding_cache", "cache_percent"))
    for sample in (start, end):
        for key in COUNTERS:
            value = sample.get(key)
            if value is not None and (type(value) is not int or not 0 <= value < 10**20):
                raise ValueError(f"{key}: entier positif ou nul requis (20 chiffres maximum)")
    if label_of(start, "meter_id") != label_of(end, "meter_id"):
        problems.append("different_meters")
        return result

    delta = {}
    for key in COUNTERS:
        if start.get(key) is None or end.get(key) is None:
            problems.append(f"missing_{key}")
        elif end[key] < start[key]:
            problems.append(f"reset_{key}")
        else:
            delta[key] = end[key] - start[key]

    for sample in (start, end, delta):
        complete = all(sample.get(k) is not None for k in ("input", "output", "total"))
        if complete and sample["input"] + sample["output"] != sample["total"]:
            problems.append("inconsistent_total")
            return result
    result.update(delta)
    if any(
        s.get("cached") is not None and s.get("input") is not None and s["cached"] > s["input"]
        for s in (start, end, delta)
    ):
        result["cached"] = None
        problems.append("cache_exceeds_input")
    if result["input"] is not None and result["cached"] is not None:
        result["uncached_input"] = result["input"] - result["cached"]
        if result["input"]:
            result["cache_percent"] = round(100 * result["cached"] / result["input"], 6)
        if result["output"] is not None:
            result["excluding_cache"] = result["uncached_input"] + result["output"]
    return result


def outside_window(offsets, duration):
    """Treat both intervals as half-open. A single bound can establish disjointness."""
    first, last = offsets
    return (first is not None and first >= duration) or (last is not None and last <= -duration)


def quota_difference(start, end, notes, offsets):
    readings = []
    for i, sample in enumerate((start, end)):
        quota = sample.get("quota")
        if quota is not None:
            fields(quota, {"period", "used_percent", "sampled_at"}, "quota")
            if quota.get("sampled_at") is not None:
                offsets[i] = (instant(quota, "sampled_at") - instant(sample, "at")).total_seconds()
            amount = number(quota.get("used_percent"), "used_percent")
            if amount > 100:
                raise ValueError("used_percent > 100")
            readings.append((label_of(quota, "period"), amount))
    if not readings:
        return None
    if None in offsets:
        notes.append("quota_time_unknown")
    elif instant(start["quota"], "sampled_at") >= instant(end["quota"], "sampled_at"):
        notes.append("quota_out_of_order")
        return None
    if any(offsets):
        notes.append("quota_offsets")
    if outside_window(offsets, (instant(end, "at") - instant(start, "at")).total_seconds()):
        notes.append("quota_outside_window")
        return None
    if len(readings) != 2 or readings[0][0] != readings[1][0] or readings[1][1] < readings[0][1]:
        notes.append("quota_missing_or_reset")
        return None
    return float(readings[1][1] - readings[0][1])


def estimate(data, tokens, notes):
    tariff = data.get("tariff")
    if tariff is None:
        if data.get("extra_cost") is not None:
            raise ValueError("extra_cost requiert tariff et sa devise")
        return None
    fields(tariff, {"source", "currency", "input", "cached", "output"}, "tariff")
    currency = label_of(tariff, "currency")
    if not re.fullmatch("[A-Z]{3}", currency):
        raise ValueError("currency: trois lettres majuscules requises")
    rates = {k: number(tariff.get(k), k) for k in ("input", "cached", "output")}
    extra = data.get("extra_cost")
    if extra is None:
        notes.append("extra_cost_unknown")
    else:
        extra = number(extra, "extra_cost")
    cost = {
        "source": label_of(tariff, "source"),
        "currency": currency,
        "tokens": None,
        "including_extras": None,
    }
    counts = {**tokens, "input": tokens["uncached_input"]}
    if all(counts[k] is not None for k in rates):
        with localcontext() as ctx:
            ctx.prec = 64
            subtotal = sum(rates[k] * counts[k] for k in rates) / 1_000_000
            cost["tokens"] = format(subtotal, "f")
            if extra is not None:
                cost["including_extras"] = format(subtotal + extra, "f")
    return cost


def measure(data):
    fields(
        data, {*META, "accepted", "start", "end", "pause_seconds", "tariff", "extra_cost"}, "run"
    )
    report = {k: label_of(data, k) for k in META}
    if type(data.get("accepted")) is not bool:
        raise ValueError("accepted: booléen requis")
    report["accepted"] = data["accepted"]
    notes, problems = [], []
    left, right = data.get("start"), data.get("end")
    times, samples = [], []
    for snapshot in (left, right):
        fields(snapshot, {"at", "meter_id", "sampled_at", "quota", *COUNTERS}, "snapshot")
        times.append(instant(snapshot, "at"))
        samples.append(
            instant(snapshot, "sampled_at") if snapshot.get("sampled_at") is not None else None
        )
    if times[1] <= times[0]:
        raise ValueError("durée nulle ou négative")
    if None not in samples and samples[1] <= samples[0]:
        raise ValueError("relevés non chronologiques")
    offsets = [(s - t).total_seconds() if s else None for t, s in zip(times, samples)]
    if None in offsets:
        notes.append("sample_time_unknown")
    if any(offsets):
        notes.append("sample_offsets")
    elapsed = (times[1] - times[0]).total_seconds()
    active = None
    if data.get("pause_seconds") is not None:
        pause = number(data["pause_seconds"], "pause_seconds")
        if pause > Decimal(str(elapsed)):
            raise ValueError("pauses plus longues que la durée du lot")
        active = float(Decimal(str(elapsed)) - pause)
    tokens = measure_tokens(left, right, problems)
    if outside_window(offsets, elapsed):
        problems.append("samples_outside_window")
        tokens = dict.fromkeys(tokens)
    quota_offsets = [None, None]
    report.update(
        elapsed_seconds=elapsed,
        active_seconds=active,
        sample_offsets_seconds=offsets,
        tokens=tokens,
        quota_points=quota_difference(left, right, notes, quota_offsets),
        quota_offsets_seconds=quota_offsets,
        estimated_cost=estimate(data, tokens, notes),
        notes=notes,
        problems=problems,
    )
    return report


def compare(run, baseline):
    blocked = [key for key in MATCH if run[key] != baseline[key]]
    if run["run_id"] == baseline["run_id"]:
        blocked.append("same_run")
    if not run["accepted"] or not baseline["accepted"]:
        blocked.append("quality_not_accepted")
    if blocked:
        return {"blocked": blocked, "difference": None}

    def subtract(a, b):
        return None if a is None or b is None else a - b

    diff = {k: subtract(run[k], baseline[k]) for k in ("elapsed_seconds", "active_seconds")}
    diff["tokens"] = {
        k: subtract(run["tokens"][k], baseline["tokens"][k])
        for k in (*COUNTERS, "uncached_input", "excluding_cache")
    }
    a, b = run["estimated_cost"], baseline["estimated_cost"]
    diff["estimated_cost"] = None
    if a and b and a["currency"] == b["currency"]:
        money = {"currency": a["currency"]}
        with localcontext() as ctx:
            ctx.prec = 64
            for key in ("tokens", "including_extras"):
                money[key] = (
                    format(Decimal(a[key]) - Decimal(b[key]), "f")
                    if None not in (a[key], b[key])
                    else None
                )
        diff["estimated_cost"] = money
    return {"blocked": [], "difference": diff}


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("clé JSON dupliquée")
    return dict(pairs)


def load(path):
    raw = path.read_bytes()
    report = measure(json.loads(raw.decode("utf-8"), parse_float=Decimal, object_pairs_hook=unique))
    report["sha256"] = hashlib.sha256(raw).hexdigest()
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--baseline", type=Path)
    args = parser.parse_args()
    try:
        run = load(args.run)
        result = {"format": "ai-production-benchmark/v1", "run": run}
        partial = bool(run["problems"])
        if args.baseline:
            baseline = load(args.baseline)
            comparison = compare(run, baseline)
            result.update(baseline=baseline, comparison=comparison)
            partial |= bool(baseline["problems"] or comparison["blocked"])
        print(json.dumps(result, ensure_ascii=False, allow_nan=False, sort_keys=True))
        return 3 if partial else 0
    except (ValueError, OSError, OverflowError, RecursionError) as error:
        print(str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
