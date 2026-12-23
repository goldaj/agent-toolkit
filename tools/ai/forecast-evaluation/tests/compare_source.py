"""Parity with selected immutable pure source functions on neutral fixtures only."""
import argparse
import ast
import math
import statistics
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from paired_block import moving_block_interval
from ensemble_scores import empirical_crps,score_ensemble,mc_replicate_crps
from binary_scores import binary_scores

def extract(path,names,extra=None):
    tree=ast.parse(path.read_text(encoding="utf-8"))
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    assert set(names)=={n.name for n in nodes}
    namespace={"np":np,"math":math,"statistics":statistics,**(extra or {})}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),"exec"),namespace)
    return namespace

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_root",type=Path)
    root=parser.parse_args().source_root
    t=root/"trame/research"
    old=extract(t/"benchmark_synthetic/bootstrap.py",{"moving_block_interval"})
    for gains,block,seed in [([1.2]*40,5,20),([math.sin(i) for i in range(48)],6,123),([0,-1]*40,8,7)]:
        kw={"block":block,"seed":seed,"resamples":300}
        assert old["moving_block_interval"](gains,**kw)==moving_block_interval(gains,**kw)
    cr=extract(t/"p1b0_numerics/rollout.py",{"empirical_crps"})["empirical_crps"]
    cal=extract(t/"p1b0_numerics/calibration.py",{"score_ensemble","mc_replicate_crps"},{"empirical_crps":cr})
    cases=[([1,2,3,4,5],3,2), ([100,120,125,140],110,105), ([1.2,1.3,1.5],10,1.5)]
    for x,y,a in cases:
        assert cr(x,y)==empirical_crps(x,y)
        prev=cal["score_ensemble"](x,y,a)
        prev["crps_native_units"]=prev.pop("crps_price_units")
        assert prev==score_ensemble(x,y,a)
    groups=[[1,2,3],[2,3,4],[1,3,5]]
    prev=cal["mc_replicate_crps"](groups,3)
    prev.pop("warning")
    result=mc_replicate_crps(groups,3); result.pop("warning")
    assert result==prev
    old_binary=extract(root/"arpet/tools/train-forecast.py",{"performance"})["performance"]
    for rows in [[(.1,0),(.9,1)],[(.8,0),(.2,1)],[(.5,0),(.5,1)],[(.1,0),(.3,1),(.2,0),(.3,0)],[(.2,0),(.7,0)]]:
        brier,auc=old_binary(rows,lambda x:x)
        curr=binary_scores(rows)
        assert curr["brier"]==brier
        assert curr["roc_auc"]==(auc if curr["positive_count"] and curr["negative_count"] else None)
    print("Forecast parity: 3 seeded intervals, 3 CRPS/ensemble pairs, 1 MC replicate, 5 Brier/AUC fixtures")
if __name__=="__main__": main()
