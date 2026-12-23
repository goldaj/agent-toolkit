"""Synthetic verdict comparison with one pinned Jade manifest test, no app import."""
import ast
import json
from pathlib import Path
import tempfile
import unittest
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pwa_manifest import manifest_contract,png_dimensions,check_png
from test_pwa_manifest import header

def historical(source,root,icon_png):
    tree=ast.parse(Path(source).read_text(encoding="utf-8"))
    cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=="BotanicalUIContract")
    method=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=="test_manifest_flower_palette_and_png_contract")
    env=dict(ROOT=root,json=json,icon_png=icon_png)
    exec(compile(ast.Module(body=[method],type_ignores=[]),source,"exec"),env)
    env[method.name](unittest.TestCase())

def generalized(root):
    data=json.loads((root/"manifest.webmanifest").read_text())
    manifest_contract(data,theme_color="#2f5d45",background_color="#fffdf7",
                      required_icons=[("/icon.svg","any"),("/icon-192.png",None)])
    png_dimensions(root/"splash-jade.png")
    for size in (192,512):
        check_png(root/f"icon-{size}.png",size,size)

def passes(call,*args):
    try:
        call(*args);return True
    except (AssertionError,ValueError,TypeError,KeyError):
        return False

if __name__=="__main__":
    source=sys.argv[1]
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        for variant in ("good","theme","missing","sizes","dimensions","signature"):
            data={"theme_color":"#2F5D45","background_color":"#fffdf7","icons":[{"src":"/icon.svg","sizes":"any"},{"src":"/icon-192.png"}]}
            if variant=="theme": data["theme_color"]="#abcdef"
            if variant=="missing": data["icons"].pop()
            if variant=="sizes": data["icons"][0]["sizes"]="192x192"
            (root/"manifest.webmanifest").write_text(json.dumps(data))
            (root/"splash-jade.png").write_bytes(b"bad" if variant=="signature" else header(64,64))
            for size in (192,512):
                (root/f"icon-{size}.png").write_bytes(header(size+1 if variant=="dimensions" else size,size))
            assert passes(historical,source,root,lambda n:(root/f"icon-{n}.png").read_bytes())==passes(generalized,root)
    print("PWA manifest parity: 6 synthetic contract verdicts")
