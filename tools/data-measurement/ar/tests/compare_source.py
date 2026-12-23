"""Parity on synthetic cases only. Extract reviewed pure functions using AST, not project imports."""
import ast
from bisect import bisect_left
import csv
import math
from pathlib import Path
import sys
import tempfile

base=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(base),str(base.parents[1]/"scientific-research/reproducibility")]
import pose_delay as pd
import optical_metrics as om
from compare_csv import compare_csv

def functions(path,names,namespace):
    tree=ast.parse(path.read_text(encoding="utf-8"))
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    assert set(names)=={n.name for n in nodes}
    namespace=dict(namespace)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),"exec"),namespace)
    return namespace

root=Path(sys.argv[1])
env={"bisect_left":bisect_left,"math":math,"MS":1_000_000,"finite":om.finite}
old=functions(root/"arpet/tools/check-delay.py",["measure"],env)
rows=[(i*100_000_000,i//4,(i*.01,0,0),(0,0,1)) for i in range(10)]
for delay in (1,100,145,300,600):
    assert old["measure"](rows,delay)==pd.measure(rows,delay)
opt=functions(root/"arpet/tools/check-motion.py",["overlap","calculate"],env)
a=[1,0,0,0,0,0,1,0,0,-1,0]
b=[1,0,0,0,0,1,0,0,0,0,1]
for v,w in (((a,1,1),(a,1,1)),((a,1,1),(b,1,1)),(None,(a,1,1))):
    assert opt["overlap"](v,w)==om.overlap(v,w)
rotation={0:[0,0,1],32_000_000:[1,0,0]}
for middle in (0,16_000_000,32_000_000):
    args=((10_000_000,100),rotation,sorted(rotation),middle,1)
    assert opt["calculate"](*args)==om.calculate(*args)
oldcsv=functions(root/"retro/tools/check_results.py",["read_csv","compare_csv"],{"csv":csv,"math":math,"REL_TOL":1e-10,"ABS_TOL":1e-9})
def passes(fn,a,b):
    try: fn(a,b,{"value"}); return True
    except ValueError: return False
with tempfile.TemporaryDirectory() as tmp:
    a=Path(tmp)/"a.csv";b=Path(tmp)/"b.csv";a.write_text("scenario,value\na,1.0\n")
    for s in ["scenario,value\na,1\n","scenario,value\na,1.00000000001\n","scenario,value\na,1.1\n","scenario,value\na,nan\n","scenario,value\nb,1\n"]:
        b.write_text(s);assert passes(oldcsv["compare_csv"],a,b)==passes(compare_csv,a,b)
print("Python parity: 5 delays, 3 overlaps, 3 smear cases, 5 CSV comparisons")
