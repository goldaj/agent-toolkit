"""Advisory feet/head/capsule checks for explicitly authored camera eye poses.
MIT License. Copyright (c) 2026 goldaj. No engine execution or validation.
"""
from __future__ import annotations
import argparse,json,math
from collections import defaultdict
from pathlib import Path
from capsule_route import GLB,decoded,bounds,segtri,vec,number,MAX_GRID_REFERENCES
from interior_audit import digest
from mesh_support_gap import projected_height
SCHEMA='view-feet-diagnostic/1'

def check(ok,msg):
    if not ok:raise ValueError(msg)

def config(cfg):
    check(isinstance(cfg,dict) and cfg.get('schema')==SCHEMA,'invalid view-feet schema')
    names=cfg['collision_meshes'];check(isinstance(names,list) and names and all(isinstance(s,str) and s for s in names) and len(names)==len(set(names)),'explicit unique collision meshes required')
    r=number(cfg['radius'],'radius',.0001);h=number(cfg['height'],'height',2*r)
    opts={k:number(cfg[k],k,lo,hi) for k,lo,hi in [('eye_height',.001,100),('eye_support_tolerance',0,10),('foot_ray_half',.0001,10),('head_ray',.0001,10),('max_downward',.01,10000),('minimum_eye_normal_y',.01,1),('minimum_foot_normal_y',.01,1),('capsule_lift',0,10),('grid_cell',.0001,1000)]}
    views=cfg['views'];check(isinstance(views,list) and 0<len(views)<=10000,'explicit view list required');rows={}
    for v in views:
        check(isinstance(v,dict) and set(v)=={'id','eye'} and isinstance(v['id'],str) and v['id'] and v['id'] not in rows,'unique view ids and eyes required; no bypass')
        rows[v['id']]=vec(v['eye'])
    return names,r,h,opts,rows

def ny(t):
    a,b,c=t;u=tuple(x-y for x,y in zip(b,a));v=tuple(x-y for x,y in zip(c,a));n=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]);d=math.sqrt(sum(x*x for x in n));return abs(n[1])/d if d else 0.

def audit(g,cfg):
    names,r,h,o,rows=config(cfg);entries=[]
    for name in names:
        for i,t in enumerate(decoded(g,name)):entries.append((name,i,t,*bounds(t),ny(t)))
    check(bool(entries),'empty collision selection');grid=defaultdict(list);refs=0;cell=o['grid_cell']
    for i,(_,_,_,lo,hi,_) in enumerate(entries):
        x0,x1=math.floor((lo[0]-r)/cell),math.floor((hi[0]+r)/cell);z0,z1=math.floor((lo[2]-r)/cell),math.floor((hi[2]+r)/cell);refs+=(x1-x0+1)*(z1-z0+1);check(refs<=MAX_GRID_REFERENCES,'grid budget exceeded')
        for a in range(x0,x1+1):
            for b in range(z0,z1+1):grid[a,b].append(i)
    def ray(x,z,y0,y1,ids):
        vals=[];mn,mx=sorted((y0,y1))
        for idx in ids:
            name,i,t,lo,hi,n=entries[idx]
            if not (lo[0]-1e-8<=x<=hi[0]+1e-8 and lo[2]-1e-8<=z<=hi[2]+1e-8 and hi[1]>=mn-1e-8 and lo[1]<=mx+1e-8):continue
            v=projected_height(t,x,z)
            if v is not None and mn-1e-8<=v<=mx+1e-8:vals.append((abs(v-y0),v,n,name,i))
        if not vals:return None
        vals.sort();best=vals[0];ties=[p for p in vals if abs(p[0]-best[0])<=1e-7];return {'height':best[1],'normal_y_abs_min':min(t[2] for t in ties),'normal_y_abs_max':max(t[2] for t in ties),'mesh':best[3],'triangle':best[4],'tied_ray_surfaces':len(ties)}
    results={}
    for id,eye in rows.items():
        x,y,z=eye;foot_y=y-o['eye_height'];ids=grid.get((math.floor(x/cell),math.floor(z/cell)),());issues=[]
        ground=ray(x,z,y,y-o['max_downward'],ids);delta=None
        if ground is None:issues.append('eye_support_absent')
        else:
            delta=y-ground['height']
            if ground['normal_y_abs_min']<o['minimum_eye_normal_y']:issues.append('eye_support_slope_or_tie')
            if abs(delta-o['eye_height'])>=o['eye_support_tolerance']:issues.append('eye_height_mismatch')
        foot=ray(x,z,foot_y+o['foot_ray_half'],foot_y-o['foot_ray_half'],ids)
        head=ray(x,z,y,y+o['head_ray'],ids)
        if head is not None:issues.append('head_ray_obstructed')
        contact=None
        if foot is None:issues.append('foot_support_absent')
        elif foot['normal_y_abs_min']<o['minimum_foot_normal_y']:issues.append('foot_slope_or_tie')
        else:
            slope=foot['normal_y_abs_min'];lift=o['capsule_lift']+r*(1./slope-1.);base=foot_y+lift;p=(x,base+r,z);q=(x,base+h-r,z);best=r*r
            for idx in ids:
                name,i,t,lo,hi,_=entries[idx]
                if hi[1]<=base-1e-9 or lo[1]>base+h:continue
                lower=max(lo[0]-x,0,x-hi[0])**2+max(lo[2]-z,0,z-hi[2])**2+max(lo[1]-q[1],0,p[1]-hi[1])**2
                if lower>best:continue
                dist=segtri(p,q,*t)
                if dist<best:best=dist;contact={'distance':math.sqrt(dist),'mesh':name,'triangle':i,'vertices':t}
            if contact is not None:issues.append('volume_surface_within_radius')
        results[id]={'eye':eye,'foot':[x,foot_y,z],'eye_support':ground,'eye_to_support':delta,'foot_support':foot,'head_hit':head,'capsule_crossing_witness':contact,'warnings':issues}
    return {'schema':SCHEMA,'parameters':dict(o,radius=r,height=h),'collision_meshes':names,'triangles':len(entries),'views':results,'warning_views':[k for k,v in results.items() if v['warnings']],'limitation':'Static embedded local GLB surfaces, Y up. Absolute normal used for two-sided ray diagnostic; edge ties conservative. No native collision masks/transforms/dynamics, no solid containment, path or framing certification. No bypass for elevated views. A warning needs native review; no-warning does not approve.'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('glb',type=Path);p.add_argument('contract',type=Path);p.add_argument('--out',type=Path);a=p.parse_args()
    try:
        cfg=json.loads(a.contract.read_bytes());result=audit(GLB(a.glb),cfg);result.update(asset_sha256=digest(a.glb),contract_sha256=digest(a.contract));s=json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
        if a.out:
            with a.out.open('x',encoding='utf8',newline='\n') as f:f.write(s)
        print(s,end='');return 0
    except (ValueError,TypeError,KeyError,IndexError,OSError) as exc:print(exc,file=__import__('sys').stderr);return 2
if __name__=='__main__':raise SystemExit(main())
