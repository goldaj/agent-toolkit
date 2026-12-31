"""Diagnostic inter-mesh surface crossings in an embedded static GLB.

MIT License. Copyright (c) 2026 goldaj.
No collision, containment, coplanar contact or artistic certification.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import struct

from interior_audit import GLB, digest


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def bounds(points):
    return tuple(min(p[i] for p in points) for i in range(3)), tuple(max(p[i] for p in points) for i in range(3))


def overlaps(a, b):
    return all(a[0][i] <= b[1][i] and b[0][i] <= a[1][i] for i in range(3))


def inside(p, box):
    return all(box[0][i] <= p[i] <= box[1][i] for i in range(3))


def crossings(a, b, eps=1e-7):
    """Yield strictly interior segment/triangle crossings in both directions.

    Relative determinant tolerance rejects parallel/coplanar or degenerate pairs.
    Contacts at triangle boundaries are intentionally excluded.
    """
    for t, u in ((a, b), (b, a)):
        e1, e2 = sub(u[1], u[0]), sub(u[2], u[0])
        for p, q in zip(t, (*t[1:], t[0])):
            d = sub(q, p)
            h = cross(d, e2)
            det = dot(e1, h)
            scale = math.sqrt(dot(d, d)*dot(e1, e1)*dot(e2, e2))
            if not scale or abs(det) <= eps*scale:
                continue
            inv = 1/det
            s = sub(p, u[0])
            x = inv*dot(s, h)
            if not eps < x < 1-eps:
                continue
            v = cross(s, e1)
            y = inv*dot(d, v)
            if y <= eps or x+y >= 1-eps:
                continue
            along = inv*dot(e2, v)
            if eps < along < 1-eps:
                yield tuple(p[i]+along*d[i] for i in range(3))


def components(triangles, weld):
    """Connected components by coordinate bins, with original positions retained."""
    ids, parents, indexed = {}, [], []
    def find(k):
        while parents[k] != k:
            parents[k] = parents[parents[k]]
            k = parents[k]
        return k
    for t in triangles:
        row = []
        for p in t:
            key = tuple(round(v/weld) for v in p)
            if key not in ids:
                ids[key] = len(parents)
                parents.append(len(parents))
            row.append(ids[key])
        a = find(row[0])
        for i in row[1:]:
            b = find(i)
            if a != b:
                parents[b] = a
        indexed.append((row[0], t))
    groups = defaultdict(list)
    for k, t in indexed:
        groups[find(k)].append(t)
    return [(bounds([v for t in ts for v in t]), ts) for ts in groups.values()]


def decoded(g, name):
    """Only a single identity-transformed root occurrence in selected scene."""
    mesh_index = next((i for i,m in enumerate(g.document["meshes"]) if m.get("name")==name), None)
    if mesh_index is None:
        raise ValueError(f"Unknown mesh {name}")
    nodes = g.document.get("nodes", [])
    matches = [i for i,n in enumerate(nodes) if n.get("mesh")==mesh_index]
    scene = g.document.get("scene", 0)
    root_nodes = g.document["scenes"][scene].get("nodes", [])
    if len(matches) != 1 or matches[0] not in root_nodes:
        raise ValueError(f"{name}: require one root instance in active scene")
    n=nodes[matches[0]]
    if any(k in n for k in ("matrix","translation","rotation","scale","skin","weights","extensions")):
        raise ValueError(f"{name}: require baked identity transform, no animation/skin/morph")
    if g.document.get("animations"):
        raise ValueError("Animated GLB unsupported")
    triangles=[]
    for p in g.meshes[name]["primitives"]:
        if p.get("mode",4)!=4 or p.get("extensions") or p.get("targets"):
            raise ValueError(f"{name}: unsupported primitive")
        pos=g.accessor(p["attributes"]["POSITION"],True)
        ix=[v[0] for v in g.accessor(p["indices"],False)] if "indices" in p else range(len(pos))
        if len(ix)%3 or any(not 0<=i<len(pos) for i in ix):
            raise ValueError(f"{name}: invalid triangle indices")
        if not all(math.isfinite(v) for pt in pos for v in pt):
            raise ValueError(f"{name}: nonfinite vertex")
        triangles.extend(tuple(pos[i] for i in ix[k:k+3]) for k in range(0,len(ix),3))
    if not triangles:
        raise ValueError(f"{name}: empty")
    return triangles


def box(value):
    if not isinstance(value,list) or len(value)!=2 or any(not isinstance(p,list) or len(p)!=3 for p in value):
        raise ValueError("Expected AABB [[minX,minY,minZ],[maxX,maxY,maxZ]]")
    if any(type(x) not in (int,float) or not math.isfinite(x) for p in value for x in p):
        raise ValueError("AABB nonfinite/invalid")
    if any(a>b for a,b in zip(*value)):
        raise ValueError("AABB reversed")
    return tuple(tuple(p) for p in value)


class Tree:
    """AABB tree over triangle indices; split along largest aggregate extent."""
    def __init__(self, rows):
        self.bbox=bounds([p for bb,_ in rows for p in bb])
        self.rows=None
        if len(rows)<=16:
            self.rows=rows
        else:
            axis=max(range(3),key=lambda i:self.bbox[1][i]-self.bbox[0][i])
            ordered=sorted(rows,key=lambda r:r[0][0][axis]+r[0][1][axis])
            mid=len(rows)//2
            self.children=(Tree(ordered[:mid]),Tree(ordered[mid:]))
    def candidates(self, bb):
        if not overlaps(self.bbox,bb):
            return
        if self.rows is not None:
            for tbb,t in self.rows:
                if overlaps(bb,tbb):
                    yield t
        else:
            for child in self.children:
                yield from child.candidates(bb)


def audit(g, config):
    if config.get("schema")!="mesh-intersections/1":
        raise ValueError("Unsupported schema")
    weld=config.get("weld",1e-5)
    limit=config.get("max_samples",100)
    if type(weld) not in (int,float) or not math.isfinite(weld) or weld<=0:
        raise ValueError("weld must be positive finite")
    if type(limit) is not int or not 1<=limit<=10000:
        raise ValueError("max_samples must be 1..10000")
    pairs=config.get("pairs")
    if not isinstance(pairs,list) or not pairs:
        raise ValueError("Need explicit nonempty mesh pairs")
    cache, seen, results = {}, set(), []
    for pair in pairs:
        name1,name2=pair["a"],pair["b"]
        if not isinstance(name1,str) or not isinstance(name2,str) or name1==name2 or frozenset((name1,name2)) in seen:
            raise ValueError("Require unique distinct mesh pairs")
        seen.add(frozenset((name1,name2)))
        roi=box(pair["region"]) if "region" in pair else None
        exceptions=[]
        for exclusion in pair.get("allowed",[]):
            reason=exclusion.get("reason")
            if not isinstance(reason,str) or not reason.strip():
                raise ValueError("Document reason for every allowed crossing")
            exceptions.append((box(exclusion["region"]),reason,0))
        for name in (name1,name2):
            if name not in cache:
                cache[name]=components(decoded(g,name),weld)
        A,B=cache[name1],cache[name2]
        if roi:
            A=[(bb,ts) for bb,ts in A if overlaps(bb,roi)]
            B=[(bb,ts) for bb,ts in B if overlaps(bb,roi)]
        # Two broad phases: component tree, then one cached triangle tree per component.
        component_tree=Tree([(bb,j) for j,(bb,_) in enumerate(B)]) if B else None
        trees={}
        count=allowed=comp_pairs=triangle_candidates=0
        samples=[]
        for ab,at in A:
            for j in component_tree.candidates(ab) if component_tree else ():
                bb,bt=B[j]
                comp_pairs+=1
                if j not in trees:
                    trees[j]=Tree([(bounds(t),t) for t in bt])
                for a in at:
                    for b in trees[j].candidates(bounds(a)):
                        triangle_candidates+=1
                        points=[p for p in crossings(a,b) if roi is None or inside(p,roi)]
                        if not points:
                            continue
                        # Count a triangle pair once. An exemption is valid only when
                        # all in-scope detected crossings lie in documented regions.
                        unmatched=[]; matched=set()
                        for point in points:
                            idx=next((i for i,(region,_,_) in enumerate(exceptions) if inside(point,region)),None)
                            if idx is None:
                                unmatched.append(point)
                            else:
                                matched.add(idx)
                        if not unmatched:
                            allowed+=1
                            for i in matched:
                                region,reason,n=exceptions[i]
                                exceptions[i]=(region,reason,n+1)
                            continue
                        count+=1
                        if len(samples)<limit:
                            samples.append({"point":unmatched[0],"component_aabb_a":ab,"component_aabb_b":bb})
        results.append({"a":name1,"b":name2,"region":roi,
                        "components_a":len(A),"components_b":len(B),"component_pairs":comp_pairs,
                        "candidate_triangle_pairs":triangle_candidates,"unexplained_crossings":count,
                        "allowed_crossings":allowed,"samples":samples,
                        "samples_truncated":count>len(samples),
                        "allowed":[{"region":r,"reason":s,"crossings":n} for r,s,n in exceptions]})
    return {"schema":"mesh-intersections/1","scope":"strict noncoplanar surface crossing diagnostic only",
            "weld":weld,"pairs":results,"unexplained_crossings":sum(r["unexplained_crossings"] for r in results),
            "allowed_crossings":sum(r["allowed_crossings"] for r in results)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb",type=Path)
    parser.add_argument("contract",type=Path)
    args=parser.parse_args()
    try:
        r=audit(GLB(args.glb),json.loads(args.contract.read_text(encoding="utf-8-sig")))
        r["asset_sha256"]=digest(args.glb)
    except (OSError,ValueError,TypeError,KeyError,IndexError,struct.error) as error:
        parser.error(str(error))
    print(json.dumps(r,sort_keys=True))
    raise SystemExit(1 if r["unexplained_crossings"] else 0)


if __name__=="__main__":
    main()
