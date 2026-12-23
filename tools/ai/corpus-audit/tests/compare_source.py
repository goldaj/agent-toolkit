"""Parity against reviewed corpus functions. Argument: tutorial checkout directory."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unicodedata

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import corpus_audit as target
from test_corpus_audit import doc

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
env = dict(hashlib=hashlib,json=json,unicodedata=unicodedata,Path=Path,
           ALLOWED_LICENSES=frozenset({"CC0-1.0","CC-BY-4.0","PDM-1.0"}),
           REQUIRED_FIELDS=("id","text","license","source","family"))
pinned_functions(root/"mini_llm/corpus.py", "39ab65d2b1c102f180b8fd6512030c3319ffb020",
                 ["validate_record","summary","normalized","shingles","check_overlap","load","family_rank","split"],env)
count = 0
for text in ("ÉTÉ","  E\u0301te\u0301\n  ", "un deux trois quatre cinq six", "a b", ""):
    assert env["normalized"](text) == target.normalized(text)
    assert env["shingles"](text) == target.shingles(text)
    count += 2
rows = [doc(i) for i in range(20)] + [doc(21,text="  TEXTE 1 ",family="1")]
with tempfile.TemporaryDirectory() as temp_dir:
    p=Path(temp_dir)/"corpus.jsonl"
    p.write_text("\n".join(map(json.dumps,rows)),encoding="utf-8")
    a,b=env["load"](p), target.load(p)
    assert a==b
    count+=1
    for seed in (0,7,23):
        assert env["split"](a,seed) == target.split(b,seed)
        assert env["summary"](env["split"](a,seed))==target.summary(target.split(b,seed))
        count += 2
def outcome(fn, groups):
    try:
        return fn(groups)
    except ValueError as exc:
        return str(exc)
text = "un deux trois quatre cinq six sept huit neuf dix"
for b in (text+" onze","autre exemple de document bien distinct","a b"):
    groups=[[doc(1,text=text)],[doc(2,text=b)]]
    assert outcome(env["check_overlap"],groups) == outcome(target.check_overlap,groups)
    count += 1
print(f"Corpus audit parity: {count} cases")
