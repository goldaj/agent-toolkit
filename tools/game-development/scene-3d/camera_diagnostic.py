"""Geometric first-hit camera framing diagnostic for explicitly placed GLB meshes.

MIT License. Copyright (c) 2026 goldaj.
No rendering, lighting, transparency, clipping parity or artistic certification.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import statistics
import struct

from mesh_intersections import GLB, Tree, bounds, cross, decoded, digest, dot, sub

SCHEMA = "camera-diagnostic/1"
LIMIT = 50_000_000


def number(x, label):
    if type(x) not in (int, float) or not math.isfinite(x):
        raise ValueError(f"{label}: expected finite number")
    return float(x)


def vector(x, label):
    if not isinstance(x, list) or len(x) != 3:
        raise ValueError(f"{label}: expected three numbers")
    return tuple(number(v, label) for v in x)


def norm(v):
    length = math.sqrt(dot(v, v))
    if length <= 1e-10:
        raise ValueError("Degenerate camera orientation")
    return tuple(x/length for x in v)


def ray_box(origin, direction, box, lo, hi):
    for p,d,mn,mx in zip(origin,direction,*box):
        if abs(d)<1e-12:
            if p<mn or p>mx:
                return None
        else:
            a,b=(mn-p)/d,(mx-p)/d
            lo=max(lo,min(a,b)); hi=min(hi,max(a,b))
            if lo>hi:
                return None
    return lo


def ray_triangle(p,d,t,near,far):
    a,b=sub(t[1],t[0]),sub(t[2],t[0])
    h=cross(d,b);det=dot(a,h)
    scale=math.sqrt(dot(a,a)*dot(b,b))
    if scale==0 or abs(det)<=1e-10*scale:
        return None
    s=sub(p,t[0]); u=dot(s,h)/det
    if u<-1e-8 or u>1+1e-8:
        return None
    q=cross(s,a);v=dot(d,q)/det
    if v<-1e-8 or u+v>1+1e-8:
        return None
    distance=dot(b,q)/det
    return distance if near<=distance<=far else None


def first_hit(tree,p,d,near,far):
    if ray_box(p,d,tree.bbox,near,far) is None:
        return None
    best=None
    if tree.rows is not None:
        for bb,row in tree.rows:
            if ray_box(p,d,bb,near,far) is None:
                continue
            t,mat=row
            hit=ray_triangle(p,d,t,near,far)
            if hit is not None and (best is None or hit<best[0]):
                far=hit;best=(hit,mat)
    else:
        children=[(ray_box(p,d,c.bbox,near,far),c) for c in tree.children]
        for distance,c in sorted((x for x in children if x[0] is not None),key=lambda x:x[0]):
            if distance>far:
                continue
            hit=first_hit(c,p,d,near,far)
            if hit is not None and (best is None or hit[0]<best[0]):
                far=hit[0];best=hit
    return best


def local_ray(p,d,pos,angle):
    """Undo translation and right-handed rotation around +Y.

    Forward: world.x=cos*yaw*local.x + sin*yaw*local.z;
             world.z=-sin*yaw*local.x + cos*yaw*local.z.
    """
    c,s=math.cos(angle),math.sin(angle)
    def inverse(v):
        x,y,z=v
        return c*x-s*z,y,s*x+c*z
    return inverse(sub(p,pos)),inverse(d)


def mesh_tree(g,name):
    triangles=decoded(g,name)
    labels=[]
    for primitive in g.meshes[name]["primitives"]:
        idx=primitive.get("material")
        if idx is not None and (type(idx) is not int or not 0<=idx<len(g.document.get("materials",[]))):
            raise ValueError("Invalid material index")
        accessor=primitive.get("indices",primitive["attributes"]["POSITION"])
        count=g.document["accessors"][accessor]["count"]
        labels.extend([str(idx) if idx is not None else "unassigned"]*(count//3))
    if len(labels)!=len(triangles):
        raise ValueError("Triangle/material count mismatch")
    return Tree([(bounds(t),(t,mat)) for t,mat in zip(triangles,labels)])


def text(value,label):
    if not isinstance(value,str) or not value.strip():
        raise ValueError(f"{label}: expected nonempty string")
    return value


def audit(g,cfg):
    if not isinstance(cfg,dict) or cfg.get("schema")!=SCHEMA:
        raise ValueError("Unsupported schema")
    objects=cfg.get("objects")
    views=cfg.get("views")
    if not isinstance(objects,list) or not 1<=len(objects)<=20000 or not isinstance(views,list) or not 1<=len(views)<=128:
        raise ValueError("Require 1..20000 occurrences and 1..128 views")
    grid=cfg.get("grid",[33,19])
    if not isinstance(grid,list) or len(grid)!=2 or any(type(n) is not int or not 3<=n<=81 or n%2==0 for n in grid):
        raise ValueError("Grid dimensions must be odd integers 3..81")
    w,h=grid
    if len(objects)*len(views)*w*h>LIMIT:
        raise ValueError("Occurrence/ray budget exceeded")
    near=number(cfg.get("near",.05),"near")
    far=number(cfg.get("far",100),"far")
    close=number(cfg.get("close_distance",.6),"close_distance")
    if not 0<near<close<far:
        raise ValueError("Require 0 < near < close_distance < far")
    exclusions={}
    for e in cfg.get("excluded_meshes",[]):
        name=text(e["mesh"],"excluded mesh")
        if name in exclusions or name not in g.meshes:
            raise ValueError("Excluded mesh duplicate/unknown")
        exclusions[name]=text(e["reason"],"reason")
    ids=set();used=set();trees={};instances=[];facings={}
    for item in objects:
        ident=text(item["id"],"object id")
        name=text(item["mesh"],"mesh")
        role=text(item["role"],"role")
        if ident in ids or name not in g.meshes or name in exclusions:
            raise ValueError("Duplicate object ID, unknown or excluded mesh")
        ids.add(ident);used.add(name)
        p=vector(item.get("translation",[0,0,0]),"translation")
        a=number(item.get("yaw",0),"yaw")
        if name not in trees:
            trees[name]=mesh_tree(g,name)
        instances.append((ident,name,role,p,a,trees[name]))
        if "front" in item:
            face=item["front"]
            anchor=vector(face["point"],"front point")
            normal=norm(vector(face["normal"],"front normal"))
            facings[ident]=(p,a,anchor,normal)
    if set(g.meshes)!=used|set(exclusions):
        raise ValueError("All meshes must be explicitly placed or excluded with reason")
    # Stable tie resolution: object IDs, then GLB primitive/triangle order.
    instances.sort(key=lambda i:i[0])
    results={}; total=w*h
    for v in views:
        ident=text(v["id"],"view id")
        if ident in results:
            raise ValueError("Duplicate view id")
        eye=vector(v["eye"],"eye");target=vector(v["target"],"target")
        forward=norm(sub(target,eye))
        right=norm(cross(forward,vector(v.get("up",[0,1,0]),"up")))
        up=norm(cross(right,forward))
        fov=number(v["fov_vertical_deg"],"FOV")
        aspect=number(v["aspect"],"aspect")
        if not 1<=fov<179 or not .1<=aspect<=10:
            raise ValueError("Invalid FOV or aspect")
        focus=v.get("focus_ids",[])
        if not isinstance(focus,list) or any(not isinstance(x,str) or x not in ids for x in focus) or len(set(focus))!=len(focus):
            raise ValueError("Focus IDs must be unique known occurrence IDs")
        span=math.tan(math.radians(fov/2));cols=Counter();roles=Counter();mats=Counter();dists=[]
        grid_hits=[];center=None
        for y in range(h):
            row=[]
            for x in range(w):
                sx=((x+.5)/w*2-1)*span*aspect
                sy=(1-(y+.5)/h*2)*span
                d=norm(tuple(forward[i]+sx*right[i]+sy*up[i] for i in range(3)))
                best=None;limit=far
                for oid,name,role,pos,angle,tree in instances:
                    lp,ld=local_ray(eye,d,pos,angle)
                    hit=first_hit(tree,lp,ld,near,limit)
                    if hit is not None and (best is None or hit[0]<best[0]):
                        limit=hit[0];best=(hit[0],oid,role,hit[1])
                row.append(best[1] if best else None)
                if best:
                    distance,oid,role,mat=best
                    cols[oid]+=1;roles[role]+=1;mats[mat]+=1;dists.append(distance)
                if x==w//2 and y==h//2:
                    center={"distance":best[0],"object_id":best[1],"role":best[2],"material_index":best[3]} if best else None
            grid_hits.append(row)
        def share(counter):
            return {k:{"rays":n,"fraction":n/total} for k,n in sorted(counter.items())}
        facing={}
        for oid in focus:
            if oid not in facings:
                continue
            p,a,anchor,normal=facings[oid]
            local_eye,_=local_ray(eye,forward,p,a)
            delta=sub(local_eye,anchor)
            facing[oid]=dot(norm(delta),normal) if dot(delta,delta)>1e-20 else None
        results[ident]={
            "center":center,"hit_fraction":len(dists)/total,
            "near_fraction":sum(d<close for d in dists)/total,
            "distance_median":statistics.median(dists) if dists else None,
            "distance_min":min(dists) if dists else None,
            "objects":share(cols),"roles":share(roles),"materials":share(mats),
            "dominant_object_fraction":max(cols.values(),default=0)/total,
            "focus_fraction":sum(cols[x] for x in focus)/total if focus else None,
            "declared_focus_facing_cosine":facing,
            "first_hit_ids":grid_hits}
    return {"schema":SCHEMA,"scope":"Opaque two-sided first hits on declared rigid geometry; geometric proxy only, not a render, visibility certification, or artistic score.",
            "grid":grid,"near":near,"far":far,"close_distance":close,
            "excluded_meshes":exclusions,"material_note":"GLB primitive indices only; vertex colors and runtime material overrides are not analyzed.","declared_instances":len(instances),"views":results}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb",type=Path);parser.add_argument("contract",type=Path)
    args=parser.parse_args()
    try:
        g=GLB(args.glb)
        cfg=json.loads(args.contract.read_bytes())
        result=audit(g,cfg)
        result["asset_sha256"]=digest(args.glb);result["contract_sha256"]=digest(args.contract)
        print(json.dumps(result,sort_keys=True,allow_nan=False))
        return 0
    except (ValueError,TypeError,KeyError,IndexError,OSError,struct.error) as exc:
        print(json.dumps({"schema":SCHEMA,"error":str(exc)}))
        return 2


if __name__=="__main__":
    raise SystemExit(main())
