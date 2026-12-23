"""Evaluate ranked, already observed retrieval outputs. No model or corpus calls."""
import math
import statistics

def distribution(samples):
    return {"median_ms": round(statistics.median(samples), 2),
            "p95_ms": round(sorted(samples)[(len(samples) * 95 + 99) // 100 - 1], 2)}


def score(rows, *, k=3):
    """Rows are (expected_id, ranked_ids, encoded_bytes, elapsed_ms).

    Empty expected_id means a negative query. Preserve historical Jade
    scoring: hit count in top-k, number of nonmatching top-k items on
    positive queries, and any returned item on a negative query.
    """
    if type(k) is not int or k<=0:
        raise ValueError("k must be a positive integer")
    correct=extras=unrelated=total_bytes=0
    times=[]
    for expected,items,size,elapsed in rows:
        if not isinstance(expected,str) or not isinstance(items,(list,tuple)) or any(not isinstance(s,str) for s in items):
            raise ValueError("expected and ranked items must be opaque string labels")
        if type(size) is not int or size<0:
            raise ValueError("encoded_bytes must be a nonnegative integer")
        if type(elapsed) not in (int,float) or not math.isfinite(elapsed) or elapsed<0:
            raise ValueError("elapsed_ms must be finite and nonnegative")
        # Score the observations, not the contents or provenance of the texts.
        if expected:
            correct += expected in items[:k]
            extras += len([s for s in items[:k] if s != expected])
        else:
            unrelated += bool(items)
        total_bytes += size
        times.append(elapsed)
    if not times:
        raise ValueError("At least one observed query is required")
    return {f"top{k}":correct, "extra":extras, "false_on_negative":unrelated,
            "bytes":total_bytes, **distribution(times)}
