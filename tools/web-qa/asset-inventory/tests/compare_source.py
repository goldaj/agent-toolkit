"""Parity with reviewed pinned Jade source, not a scan of the real project."""
import ast
from collections import defaultdict
import hashlib
from pathlib import Path
import tempfile
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from asset_inventory import audit,EXTS,SKIP,MAX_HASH_BYTES

def source_audit(path):
    body=ast.parse(Path(path).read_text(encoding="utf-8")).body
    nodes=[n for n in body if isinstance(n,ast.FunctionDef) and n.name=="audit"]
    assert len(nodes)==1
    env=dict(Path=Path,defaultdict=defaultdict,hashlib=hashlib,EXTS=EXTS,SKIP=SKIP,MAX_HASH_BYTES=MAX_HASH_BYTES)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),path,"exec"),env)
    return env

if __name__=="__main__":
    env=source_audit(sys.argv[1])
    env["MAX_HASH_BYTES"]=8
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        sources=["jade-modeling","src/jade_runtime/mobile_web"]
        for directory in sources:
            (root/directory/"node_modules").mkdir(parents=True)
        cases=[
            {},
            {"jade-modeling/img.png": b"data", "src/jade_runtime/mobile_web/B.PNG": b"data"},
            {"jade-modeling/X.psd": b"long-content", "src/jade_runtime/mobile_web/x.webp": b"long-content",
             "src/jade_runtime/mobile_web/node_modules/extra.png":b"data",
             "src/jade_runtime/mobile_web/skip.txt":b"data"},
        ]
        for c in cases:
            for name,content in c.items(): (root/name).write_bytes(content)
            assert env["audit"](root)==audit(root,sources,max_hash_bytes=8)
    print("Asset inventory parity: 3 synthetic directory states")
