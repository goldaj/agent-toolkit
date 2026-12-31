"""Report suspicious numeric literals in specified Python call arguments.

MIT License. Copyright (c) 2026 goldaj. No source execution or type inference.
"""
import argparse
import ast
import json
import math
from pathlib import Path


def literal(node):
    if isinstance(node,ast.Constant) and type(node.value) in (int,float):
        return node.value
    if isinstance(node,ast.UnaryOp) and isinstance(node.op,(ast.UAdd,ast.USub)):
        v=literal(node.operand)
        if v is not None:
            return -v if isinstance(node.op,ast.USub) else v
    return None


def inspect(source, call, position, keyword, threshold):
    """Match a bare name or final attribute; position is 1-based."""
    if type(position) is not int or position<1 or not math.isfinite(threshold):
        raise ValueError("Invalid position or threshold")
    tree=ast.parse(source)
    warnings=[]
    for node in ast.walk(tree):
        if not isinstance(node,ast.Call):
            continue
        name=node.func.id if isinstance(node.func,ast.Name) else node.func.attr if isinstance(node.func,ast.Attribute) else None
        if name!=call:
            continue
        chosen=[kw.value for kw in node.keywords if kw.arg==keyword]
        if len(node.args)>=position and not any(isinstance(a,ast.Starred) for a in node.args[:position]):
            chosen.append(node.args[position-1])
        for arg in chosen:
            v=literal(arg)
            if v is not None and abs(v)>=threshold:
                warnings.append({"line":arg.lineno,"column":arg.col_offset+1,"call":call,"value":v,
                                 "warning":"Literal magnitude reaches configured threshold; verify the API units and argument meaning."})
    return sorted(warnings,key=lambda r:(r["line"],r["column"]))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--call",required=True)
    p.add_argument("--position",type=int,required=True)
    p.add_argument("--keyword",required=True)
    p.add_argument("--at-least",type=float,required=True)
    p.add_argument("sources",nargs="+",type=Path)
    a=p.parse_args()
    if a.at_least<=0 or not math.isfinite(a.at_least):
        p.error("--at-least must be finite and positive")
    report=[]
    for path in a.sources:
        try:
            rows=inspect(path.read_text(encoding="utf-8-sig"),a.call,a.position,a.keyword,a.at_least)
        except (OSError,SyntaxError,ValueError) as error:
            p.error(str(error))
        report.append({"source":str(path),"warnings":rows})
    print(json.dumps({"scope":"literal warnings only; no source execution","files":report},sort_keys=True))


if __name__=="__main__":
    main()
