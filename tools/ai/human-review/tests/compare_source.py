"""Parity against reviewed, immutable source functions only. Argument: tutoriel checkout directory."""
import ast
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import statistics
import sys
import copy

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import human_review as target
from test_human_review import pair

def pinned_functions(path, expected_blob, names, namespace):
    data = path.read_bytes()
    blob = hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
    if blob != expected_blob:
        raise ValueError(f"Unexpected source blob: {path}")
    tree = ast.parse(data.decode("utf-8"), filename=str(path))
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    if set(names) != {node.name for node in nodes}:
        raise ValueError("Missing source function")
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), namespace)


root = Path(sys.argv[1])
env = dict(defaultdict=defaultdict, hashlib=hashlib, json=json, statistics=statistics,
           CRITERIA=("pertinence","fluidite","coherence","style"), MIN_SCENARIOS=100, PASS_MEAN=1.5)
pinned_functions(root/"mini_llm/evaluation.py", "7d6ff56659a3c69c8ada40f769cea576d5952ebf",
                 ["response_digest","diagnostics","score"], env)
pinned_functions(root/"pretrained_llm/assessment.py", "b7b5e9c1ecc5536ea5d19b95df8a5e8acbb3a0ac",
                 ["paired_report"], env)
scenarios, key = pair()
count = 0
for row in scenarios:
    assert env["response_digest"](row) == target.response_digest(row)
    count += 1
for value in ("", "a a", "Été\ufffd", "  ", "bonjour monde"):
    assert env["diagnostics"](value)==target.diagnostics(value)
    count += 1
for minimum in (1, 2, 100):
    assert env["score"](scenarios,key,minimum) == target.score(scenarios,key,minimum)
    assert env["paired_report"](scenarios,key,"base","candidate",minimum) == target.paired_report(scenarios,key,"base","candidate",minimum)
    count += 2
def outcome(fn, rows, key):
    try:
        return fn(rows,key)
    except ValueError as exc:
        return str(exc)
for mutate in ("answer", "rating", "family", "unpaired"):
    rows = copy.deepcopy(scenarios)
    mapping = copy.deepcopy(key)
    if mutate == "answer": rows[0]["answer"] = "modified"
    if mutate == "rating": rows[0]["style"] = None
    if mutate == "family": mapping[0]["family"] = "different"
    if mutate == "unpaired": rows.pop(); mapping.pop()
    assert outcome(env["score"],rows,mapping) == outcome(target.score,rows,mapping)
    count += 1
print(f"Human review parity: {count} cases")
