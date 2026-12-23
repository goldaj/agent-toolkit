#!/usr/bin/env python3
"""Compare already generated local CSV results semantically; no experiment launched."""
import argparse
import csv
import math
from pathlib import Path

REL_TOL = 1e-10
ABS_TOL = 1e-9

def read_csv(path):
    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.reader(file, strict=True)
        header = next(reader, [])
        rows = list(reader)
    if not header or len(header) != len(set(header)):
        raise ValueError(f"{path}: invalid header")
    if not rows or any(len(row) != len(header) for row in rows):
        raise ValueError(f"{path}: missing or malformed rows")
    return header, rows


def compare_csv(expected, actual, numerical, *, rel_tol=REL_TOL, abs_tol=ABS_TOL):
    if not all(math.isfinite(t) and t >= 0 for t in (rel_tol, abs_tol)):
        raise ValueError("Tolerances must be finite and non-negative")
    expected, actual = Path(expected), Path(actual)
    numerical = set(numerical)
    fields, left = read_csv(expected)
    actual_fields, right = read_csv(actual)
    if fields != actual_fields or not numerical <= set(fields):
        raise ValueError(f"{expected.name}: columns differ")
    if len(left) != len(right):
        raise ValueError(f"{expected.name}: row count {len(left)} != {len(right)}")
    for number, (a, b) in enumerate(zip(left, right), start=2):
        for field, x, y in zip(fields, a, b):
            if field in numerical:
                x, y = float(x), float(y)
                same = (math.isfinite(x) and math.isfinite(y)
                        and math.isclose(x, y, rel_tol=rel_tol, abs_tol=abs_tol))
            else:
                same = x == y
            if not same:
                raise ValueError(f"{expected.name}:{number}:{field}: {x!r} != {y!r}")



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("expected", type=Path)
    parser.add_argument("actual", type=Path)
    parser.add_argument("--numeric", nargs="*", default=[], metavar="COLUMN")
    parser.add_argument("--rel-tol", type=float, default=REL_TOL)
    parser.add_argument("--abs-tol", type=float, default=ABS_TOL)
    args = parser.parse_args()
    try:
        compare_csv(args.expected, args.actual, args.numeric, rel_tol=args.rel_tol, abs_tol=args.abs_tol)
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
    print("OK: semantic CSV equality")


if __name__ == "__main__":
    main()
