"""Parity on synthetic fixtures; pass the pinned upstream evaluate.py file."""
import ast
from collections import defaultdict
import hashlib
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from paired_evaluate import evaluate

path = Path(sys.argv[1])
raw = path.read_bytes()
assert hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == "14fa007816d084b975ef290345a95978c3b7531a"
tree = ast.parse(raw.decode("utf-8"))
nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "evaluate"]
assert len(nodes) == 1
scope = {"defaultdict": defaultdict}
exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), scope)
upstream = scope["evaluate"]

cases = {f"{t}-{v}": dict(task_id=t, variant=v)
         for t in ("one", "two", "three") for v in ("a", "b", "c")}
answers = dict.fromkeys(("one", "two", "three"), "yes")

def row(case, output, synthetic=True, run="run"):
    return dict(case_id=case, output=output, synthetic=synthetic, run_id=run, model="fixture")

full = [row(key, " yes " if i % 2 else "no") for i, key in enumerate(cases)]
for rows in (full, full[:4], full[:1], [],
             full + [dict(r, synthetic=False) for r in full],
             full + [dict(r, run_id="run2") for r in full[:4]]):
    assert upstream(rows, cases, answers) == evaluate(rows, cases, answers)
print("Prompt Lab parity: 6 complete/partial/empty/grouped fixtures")
