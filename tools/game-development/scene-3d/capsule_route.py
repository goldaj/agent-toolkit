"""Sample a vertical capsule against explicitly selected static GLB surfaces.

MIT License. Copyright (c) 2026 goldaj.
Advisory: no solid containment, pathfinding, swept-volume or gameplay certification.
"""
from __future__ import annotations
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import struct
from mesh_intersections import GLB, decoded, bounds
from interior_audit import digest

SCHEMA="capsule-route-diagnostic/1"
MAX_GRID_REFERENCES=2_000_000
MAX_SAMPLES=100_000

def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,t):return tuple(x*t for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm2(a):return dot(a,a)
def clamp(t):return max(0.,min(1.,t))
def ptseg(p,a,b):
 v=sub(b,a);t=clamp(dot(sub(p,a),v)/max(1e-20,norm2(v)));return norm2(sub(p,add(a,mul(v,t))))
def pttri(p,a,b,c):
 ab,ac,ap=sub(b,a),sub(c,a),sub(p,a)
 if norm2(cross(ab,ac))<=1e-24*max(norm2(ab)*norm2(ac),1e-32):return min(ptseg(p,a,b),ptseg(p,b,c),ptseg(p,c,a))
 d1,d2=dot(ab,ap),dot(ac,ap)
 if d1<=0 and d2<=0:return norm2(ap)
 bp=sub(p,b);d3,d4=dot(ab,bp),dot(ac,bp)
 if d3>=0 and d4<=d3:return norm2(bp)
 vc=d1*d4-d3*d2
 if vc<=0 and d1>=0 and d3<=0:return norm2(sub(p,add(a,mul(ab,d1/max(1e-20,d1-d3)))))
 cp=sub(p,c);d5,d6=dot(ab,cp),dot(ac,cp)
 if d6>=0 and d5<=d6:return norm2(cp)
 vb=d5*d2-d1*d6
 if vb<=0 and d2>=0 and d6<=0:return norm2(sub(p,add(a,mul(ac,d2/max(1e-20,d2-d6)))))
 va=d3*d6-d5*d4
 if va<=0 and d4-d3>=0 and d5-d6>=0:return norm2(sub(p,add(b,mul(sub(c,b),(d4-d3)/max(1e-20,(d4-d3)+(d5-d6))))))
 den=va+vb+vc
 if abs(den)<1e-20:return min(ptseg(p,a,b),ptseg(p,b,c),ptseg(p,c,a))
 return norm2(sub(p,add(a,add(mul(ab,vb/den),mul(ac,vc/den)))))
def segseg(p,q,a,b):
 d1,d2,r=sub(q,p),sub(b,a),sub(p,a);A,E,F=norm2(d1),norm2(d2),dot(d2,r)
 if A<1e-20:return ptseg(p,a,b)
 if E<1e-20:return ptseg(a,p,q)
 C,B=dot(d1,r),dot(d1,d2);den=A*E-B*B
 s=clamp((B*F-C*E)/den) if abs(den)>1e-20 else 0
 t=(B*s+F)/E
 if t<0:t=0;s=clamp(-C/A)
 elif t>1:t=1;s=clamp((B-C)/A)
 return norm2(sub(add(p,mul(d1,s)),add(a,mul(d2,t))))
def segtri(p,q,a,b,c):
 d=sub(q,p);e1,e2=sub(b,a),sub(c,a);h=cross(d,e2);det=dot(e1,h)
 if abs(det)>1e-12*math.sqrt(norm2(d)*norm2(e1)*norm2(e2)):
  f=1/det;s=sub(p,a);u=f*dot(s,h)
  if 0<=u<=1:
   qq=cross(s,e1);v=f*dot(d,qq);t=f*dot(e2,qq)
   if v>=0 and u+v<=1 and 0<=t<=1:return 0.
 return min(pttri(p,a,b,c),pttri(q,a,b,c),segseg(p,q,a,b),segseg(p,q,b,c),segseg(p,q,c,a))

def number(v, name, minimum=0, maximum=100000):
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not minimum<=v<=maximum:
        raise ValueError(f"{name}: expected finite number in [{minimum}, {maximum}]")
    return float(v)


def vec(v):
    if not isinstance(v,list) or len(v)!=3:
        raise ValueError("Foot point: expected XYZ vector")
    return tuple(number(x,"coordinate",-1e5,1e5) for x in v)


def contract_info(cfg):
    if not isinstance(cfg,dict) or cfg.get("schema")!=SCHEMA:
        raise ValueError("Unknown schema")
    mesh_names=cfg["collision_meshes"]
    if not isinstance(mesh_names,list) or not mesh_names or any(not isinstance(s,str) or not s for s in mesh_names):
        raise ValueError("Explicit nonempty collision_meshes required")
    if len(set(mesh_names))!=len(mesh_names): raise ValueError("Duplicate collision mesh")
    r=number(cfg["radius"],"radius",1e-4)
    h=number(cfg["height"],"height",2*r)
    margin=number(cfg.get("probe_radius",r),"probe_radius",r)
    step=number(cfg.get("step",r/6),"step",1e-5)
    cell=number(cfg.get("grid_cell",2*margin),"grid_cell",1e-5)
    tol=number(cfg.get("support_tolerance",0),"support_tolerance",0,r)
    stations=cfg.get("stations",[])
    route=cfg.get("route",[])
    if not isinstance(stations,list) or not isinstance(route,list):raise ValueError("Stations/route lists required")
    ids=set(); points=[]
    for s in stations:
        if not isinstance(s,dict) or not isinstance(s.get("id"),str) or not s["id"] or s["id"] in ids:
            raise ValueError("Unique station id required")
        ids.add(s["id"]);points.append((s["id"],vec(s["foot"])))
    path=[vec(p) for p in route]
    if not points and not path:raise ValueError("At least one station or route point required")
    return mesh_names,r,h,margin,step,cell,tol,points,path


def audit(g,cfg):
    names,r,h,margin,step,cell,tol,stations,path=contract_info(cfg)
    # Exact same-level sampling only: never flatten a ramp implicitly.
    n_samples=len(stations)+len(path)
    for a,b in zip(path,path[1:]):
        if a[1]==b[1]:n_samples+=max(1,math.ceil(math.dist(a,b)/step))+1
    if n_samples>MAX_SAMPLES:raise ValueError("Sample budget exceeded")
    entries=[]
    for name in names:
        for i,t in enumerate(decoded(g,name)):
            entries.append((name,i,t,*bounds(t)))
    if not entries:raise ValueError("No collision triangles")
    grid=defaultdict(list);refs=0
    for i,(_,_,t,lo,hi) in enumerate(entries):
        x0,x1=math.floor((lo[0]-margin)/cell),math.floor((hi[0]+margin)/cell)
        z0,z1=math.floor((lo[2]-margin)/cell),math.floor((hi[2]+margin)/cell)
        refs+=(x1-x0+1)*(z1-z0+1)
        if refs>MAX_GRID_REFERENCES:raise ValueError("Grid reference budget exceeded; adjust cell size")
        for gx in range(x0,x1+1):
            for gz in range(z0,z1+1):grid[gx,gz].append(i)

    def clearance(foot):
        x,y,z=foot;p=(x,y+r,z);q=(x,y+h-r,z);best=margin*margin;who=None;ignored=0
        for i in grid.get((math.floor(x/cell),math.floor(z/cell)),()):
            name,ti,t,lo,hi=entries[i]
            if hi[1]<=y+tol:
                ignored+=1;continue
            dd=(max(lo[0]-x,0,x-hi[0])**2+max(lo[2]-z,0,z-hi[2])**2+max(lo[1]-q[1],0,p[1]-hi[1])**2)
            if dd>best:continue
            dd=segtri(p,q,*t)
            if dd<=best and (who is None or dd<best):
                best=dd;who=(name,ti,t)
        if who is None:return {"foot":foot,"measure":"no_surface_within_probe","distance":None,"ignored_support_candidates":ignored}
        return {"foot":foot,"distance":math.sqrt(best),"measure":"within_capsule_radius" if best<r*r else "at_radius_or_probe_margin",
                "triangle":{"mesh":who[0],"index":who[1],"vertices":who[2]},"ignored_support_candidates":ignored}

    station_results={name:clearance(p) for name,p in stations}
    route_vertices=[clearance(p) for p in path]
    edges=[]
    for i,(a,b) in enumerate(zip(path,path[1:])):
        if a[1]!=b[1]:
            edges.append({"index":i,"from":a,"to":b,"measure":"skipped_height_transition"})
            continue
        n=max(1,math.ceil(math.dist(a,b)/step))
        witness=None;ignored=0
        for j in range(n+1):
            pt=tuple(x+(yy-x)*j/n for x,yy in zip(a,b))
            d=clearance(pt);ignored+=d["ignored_support_candidates"]
            if d["distance"] is not None and (witness is None or d["distance"]<witness["distance"]):witness=d
        edges.append({"index":i,"from":a,"to":b,"samples":n+1,"measure":witness["measure"] if witness else "no_surface_within_probe",
                      "witness":witness,"ignored_support_candidates":ignored})
    return {"schema":SCHEMA,"scope":"Selected triangle surfaces; vertical capsule at explicit foot points and sampled horizontal route, not a continuous sweep, solid containment or motor simulation.",
            "parameters":{"radius":r,"height":h,"probe_radius":margin,"step":step,"grid_cell":cell,"support_tolerance":tol},
            "collision_meshes":names,"triangles":len(entries),"sample_budget_used":n_samples,
            "station_results":station_results,"route_vertices":route_vertices,"edges":edges}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb",type=Path);parser.add_argument("contract",type=Path)
    args=parser.parse_args()
    try:
        g=GLB(args.glb);cfg=json.loads(args.contract.read_bytes())
        out=audit(g,cfg);out["asset_sha256"]=digest(args.glb);out["contract_sha256"]=digest(args.contract)
        print(json.dumps(out,sort_keys=True,allow_nan=False));return 0
    except (ValueError,TypeError,KeyError,IndexError,OSError,struct.error,OverflowError) as exc:
        print(json.dumps({"schema":SCHEMA,"error":str(exc)}));return 2

if __name__=="__main__":raise SystemExit(main())
