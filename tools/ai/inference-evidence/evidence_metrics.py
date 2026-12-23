"""Read-only metrics from stored evidence, adapted from Inference Optimisation Lab.

No model/oracle execution, monitor, hardware measurements, or resource controls.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

MAX_INPUT_BYTES = 2_000_000
MAX_COUNT = 10**12
_ID = re.compile(r"^[a-zA-Z0-9_.:-]{1,80}$")
MAX_NS = 10**18
MAX_SAMPLES = 200_000
MAX_TOKEN_ID = 2**32-1
MAX_REQUESTS = 20_000
MAX_TOKENS = 200_000


class InvalidStudy(ValueError):
    """Malformed or internally contradictory evidence, not an experiment failure."""



def _int(value: Any, where: str, *, low: int = 0, high: int = MAX_COUNT) -> int:
    if type(value) is not int or not low <= value <= high:
        raise InvalidStudy(f"{where}: integer in [{low}, {high}] required")
    return value



def _id(value: Any, where: str) -> str:
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise InvalidStudy(f"{where}: restricted nonblank identifier required")
    return value



def latency_metrics(values: Any, duration_ns: int) -> dict:
    _int(duration_ns, "duration_ns", low=1, high=MAX_NS)
    if not isinstance(values, list) or not 1 <= len(values) <= MAX_SAMPLES:
        raise InvalidStudy("latencies_ns must be a nonempty bounded list")
    ordered = sorted(_int(x, "latency_ns", high=duration_ns) for x in values)
    n = len(ordered)
    def quantile(p: int) -> float:
        return ordered[(p*n + 99)//100 - 1] / 1_000_000
    return {"count": n, "p50_ms": quantile(50), "p95_ms": quantile(95),
            "p99_ms": quantile(99), "max_ms": ordered[-1] / 1_000_000,
            "sparse_p99_tail": n < 1000}


def token_map(obj: Any) -> dict[str, list[int]]:
    if not isinstance(obj, dict) or len(obj) > MAX_REQUESTS:
        raise InvalidStudy("token evidence must be a bounded request-to-token mapping")
    total = 0
    for request, tokens in obj.items():
        _id(request, "request ID")
        if not isinstance(tokens, list):
            raise InvalidStudy("token sequence must be a list")
        total += len(tokens)
        if total > MAX_TOKENS:
            raise InvalidStudy("token evidence exceeds offline count bound")
        for token in tokens:
            _int(token, "token ID", high=MAX_TOKEN_ID)
    return obj


def compare_tokens(candidate: Any, oracle: Any) -> tuple[bool, int]:
    """Compare prefixes per request: a run can end mid-generation at its deadline."""
    generated = token_map(candidate)
    reference = token_map(oracle)
    if not reference or not any(reference.values()):
        raise InvalidStudy("nonempty stored oracle sequences required")
    matched = 0
    ok = True
    for request, tokens in generated.items():
        expected = reference.get(request)
        if expected is None or tokens != expected[:len(tokens)]:
            ok = False
        else:
            matched += len(tokens)
    return ok, matched



def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InvalidStudy("duplicate JSON object key")
        result[key] = value
    return result


def _reject_constant(_):
    raise InvalidStudy("nonfinite JSON value")


def _load(path):
    with Path(path).open("rb") as file:
        raw = file.read(MAX_INPUT_BYTES + 1)
    if len(raw) > MAX_INPUT_BYTES:
        raise InvalidStudy("raw JSON exceeds offline size bound")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_pairs,
                      parse_constant=_reject_constant)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    latency = modes.add_parser("latency", help="Summarize previously recorded latency samples")
    latency.add_argument("samples", type=Path)
    latency.add_argument("--duration-ns", type=int, required=True)
    prefixes = modes.add_parser("prefixes", help="Compare stored token IDs to a separate stored reference")
    prefixes.add_argument("candidate", type=Path)
    prefixes.add_argument("reference", type=Path)
    args = parser.parse_args()
    try:
        if args.mode == "latency":
            result = latency_metrics(_load(args.samples), args.duration_ns)
        else:
            if args.candidate.resolve() == args.reference.resolve():
                raise InvalidStudy("candidate and reference must be separate local files")
            consistent, matched = compare_tokens(_load(args.candidate), _load(args.reference))
            result = {"stored_prefixes_match": consistent, "matched_token_count": matched,
                      "limitations": "Stored prefix consistency only; no proof of authenticity, completeness, reference independence or model fidelity."}
    except (ValueError, OSError, TypeError, UnicodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
