"""Parity on stored synthetic values; pass pinned verify_run.py and audit_experiment.py."""
import ast
import hashlib
from pathlib import Path
import re
import sys
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evidence_metrics import latency_metrics, compare_tokens

def extract(path, expected, names, scope):
    path = Path(path)
    raw = path.read_bytes()
    assert hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == expected
    tree = ast.parse(raw.decode("utf-8"))
    nodes = []
    actual = set()
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
        elif isinstance(node, (ast.ClassDef, ast.FunctionDef)):
            name = node.name
        else:
            continue
        if name in names:
            nodes.append(node)
            actual.add(name)
    assert actual == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), scope)

scope = {"Any": Any, "re": re}
extract(sys.argv[2], "37c4bb7942d2b5ccd304172897bd9dd91694bbf6",
        ("MAX_COUNT", "_ID", "InvalidStudy", "_int", "_id"), scope)
extract(sys.argv[1], "df8e5dc49a0ae17d40262762de863f0ed8d222e4",
        ("MAX_SAMPLES", "MAX_TOKEN_ID", "MAX_REQUESTS", "MAX_TOKENS",
         "latency_metrics", "token_map", "compare_tokens"), scope)
for rows, duration in (([3_000_000, 1_000_000, 2_000_000], 10**9),
                       (list(range(1, 101)), 100), ([0], 1),
                       ([1] * 1000, 1000)):
    assert scope["latency_metrics"](rows, duration) == latency_metrics(rows, duration)
for generated, reference in (
    ({"a": [1, 2]}, {"a": [1, 2, 3]}),
    ({"a": [1, 9], "b": [6]}, {"a": [1, 2], "b": [6]}),
    ({}, {"a": [1]}),
    ({"unknown": []}, {"a": [1]}),
    ({"a": [1, 2]}, {"a": [1]}),
):
    assert scope["compare_tokens"](generated, reference) == compare_tokens(generated, reference)
print("Inference Lab parity: 4 latency and 5 token-prefix fixtures")
