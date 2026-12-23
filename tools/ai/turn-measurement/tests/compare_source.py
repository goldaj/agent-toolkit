"""Parity with reviewed Jade source at a pinned revision; no project imports."""
import ast
from collections import defaultdict,deque
from pathlib import Path
import math
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from turn_metrics import TurnMetrics

class Clock:
    t=0
    def __call__(self): return self.t

def original(path):
    body=ast.parse(Path(path).read_text(encoding="utf-8")).body
    nodes=[n for n in body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name in ("TurnMetrics","_percentile")]
    assert len(nodes)==2
    env=dict(defaultdict=defaultdict,deque=deque,math=math,time=time)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),path,"exec"),env)
    return env["TurnMetrics"]

def measure(C,limit):
    c=Clock()
    m=C(clock=c,max_samples=limit)
    for t in range(7):
        m.begin(t,"local","audio" if t%2 else "text",c.t)
        c.t+=.03; m.mark(t,"memory_start"); c.t+=.02; m.mark(t,"memory_end")
        m.duration(t,"stt_duration",8.5)
        c.t+=.05; m.mark(t,"llm_start"); c.t+=(t+1)/100; m.mark(t,"llm_end")
        m.mark(t,"llm_end")
        if t!=2: m.add_tokens(t,input_tokens=20+t,output_tokens=t)
        if t==3: m.mark(t,"turn_failed")
        outcome="cancelled" if t==5 else "complete"
        c.t+=.04; m.end(t,outcome)
    return m.summary()

if __name__=="__main__":
    Old=original(sys.argv[1])
    for n in (1,2,128):
        assert measure(Old,n)==measure(TurnMetrics,n),n
    print("Turn metrics parity: 7 synthetic turns, 3 rolling-window sizes")
