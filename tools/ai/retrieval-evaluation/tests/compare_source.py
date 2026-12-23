"""Compare exact score-loop statements from a reviewed pinned Jade source."""
import ast
from pathlib import Path
import statistics
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from retrieval_metrics import score

def historical(path,rows):
    tree=ast.parse(Path(path).read_text(encoding="utf-8"))
    d=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="distribution"]
    assert len(d)==1
    loop=next(n for n in ast.walk(tree) if isinstance(n,ast.For)
              and isinstance(n.target,ast.Tuple) and [getattr(x,"id",None) for x in n.target.elts]==["expected","text"] and ast.unparse(n.iter)=="questions")
    cond=[n for n in loop.body if isinstance(n,ast.If) and ast.unparse(n.test)=="expected"]
    size=[n for n in loop.body if isinstance(n,ast.AugAssign) and ast.unparse(n.target)=="total_bytes"]
    assert len(cond)==len(size)==1
    env=dict(statistics=statistics,correct=0,extras=0,unrelated=0,total_bytes=0)
    exec(compile(ast.Module(body=d,type_ignores=[]),path,"exec"),env)
    code=compile(ast.Module(body=cond+size,type_ignores=[]),path,"exec")
    times=[]
    for expected,items,num_bytes,elapsed in rows:
        class Result:
            def encode(self): return bytes(num_bytes)
        env.update(expected=expected,items=items,result=Result())
        exec(code,env)
        times.append(elapsed)
    return dict(top3=env["correct"], extra=env["extras"], false_on_negative=env["unrelated"],
                bytes=env["total_bytes"], **env["distribution"](times))

if __name__=="__main__":
    samples=[[("id1",["id1","id2"],9,1),("id3",[],0,3),("",["id9"],4,2),("",[],0,8)],
             [("a",["b","c","d","a"],5,3.8)],
             [("",["a"],2,2.1),("",[],0,2.2)],
             [("a",["b","a","a"],5,1.2)]]
    for rows in samples:
        assert score(rows)==historical(sys.argv[1],rows)
    print("Retrieval metrics parity: 4 synthetic ranked-output cases")
