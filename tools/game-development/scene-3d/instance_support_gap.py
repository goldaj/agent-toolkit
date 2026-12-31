"""Advisory support contacts between explicitly transformed GLB mesh instances.

MIT License. Copyright (c) 2026 goldaj. Complements mesh_support_gap.py:
that tool detects intra-mesh component gaps; this one targets inter-instance
supports declared by the caller. No physics, solid containment or art verdict.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import statistics
from mesh_intersections import GLB, bounds, decoded, digest
from mesh_support_gap import bottom_samples, projected_height

SCHEMA = 'instance-support-gap/1'
MAX_TRIANGLES = 2_000_000
MAX_PROBE_CHECKS = 100_000_000
MAX_OBJECTS = 20_000


class ProbeBudget:
    """Count actual candidate AABB visits before expensive triangle projections."""
    def __init__(self,limit=MAX_PROBE_CHECKS):
        self.limit=limit;self.used=0
    def charge(self,n):
        require(self.used+n<=self.limit,'probe work budget exceeded; partition the contract')
        self.used+=n


def require(ok,message):
    if not ok: raise ValueError(message)


def scalar(v,label):
    require(type(v) in (float,int) and math.isfinite(v),f'{label}: finite number required')
    return float(v)


def position(v,label):
    require(isinstance(v,list) and len(v)==3,f'{label}: three coordinates required')
    return tuple(scalar(a,label) for a in v)


def world_point(p,t,yaw):
    """Right-handed yaw around +Y, same semantics as camera-diagnostic/1.
    Caller adapters for a different rotation convention must negate/reframe yaw.
    """
    c,s=math.cos(yaw),math.sin(yaw);x,y,z=p
    return (t[0]+c*x+s*z,t[1]+y,t[2]-s*x+c*z)


def world_mesh(tris,t,yaw):
    return [tuple(world_point(p,t,yaw) for p in tri) for tri in tris]


def support_sample(sample,candidates,below,above,budget=None):
    """Highest selected support surface near this bottom point, with triangle witness."""
    x,y,z=sample;best=None
    for sid,bb,triangles in candidates:
        if budget is not None:budget.charge(1)
        lo,hi=bb
        if not (lo[0]-1e-8<=x<=hi[0]+1e-8 and lo[2]-1e-8<=z<=hi[2]+1e-8 and hi[1]>=y-below and lo[1]<=y+above):continue
        if budget is not None:budget.charge(len(triangles))
        for k,lim0,lim1,tri in triangles:
            if not (lim0[0]-1e-8<=x<=lim1[0]+1e-8 and lim0[2]-1e-8<=z<=lim1[2]+1e-8 and lim1[1]>=y-below and lim0[1]<=y+above):continue
            h=projected_height(tri,x,z)
            if h is None or h<y-below-1e-8 or h>y+above+1e-8:continue
            if best is None or h>best['support_y']:
                best={'support_id':sid,'triangle_index':k,'support_y':h,'gap':y-h}
    return {'point':list(sample),'hit':best}


def classify(hits,n,threshold,penetration,coverage):
    if not hits:return 'no_sampled_support_within_probe'
    if len(hits)/n<coverage:return 'partial_sample_coverage'
    if min(hits)<-penetration:return 'sampled_negative_offset'
    if min(hits)>threshold:return 'sampled_gap'
    return 'near_contact_observed'


def audit_target(target,supports,*,budget=None,max_samples=24,base_band=.002,contact_gap=.004,penetration=.003,below=.08,above=.03,min_coverage=.5):
    lo,hi=bounds([p for tri in target for p in tri]);y=lo[1]
    # Center is an independent witness; it may be empty space between legs and does not influence semelle coverage.
    center=((lo[0]+hi[0])/2,y,(lo[2]+hi[2])/2)
    center_hit=support_sample(center,supports,below,above,budget)
    pts=bottom_samples(target,y,base_band,max_samples)
    require(len(pts)>0,'target has no bottom samples')
    samples=[support_sample(p,supports,below,above,budget) for p in pts]
    hits=[q['hit']['gap'] for q in samples if q['hit'] is not None]
    return {'bounds':[list(lo),list(hi)],'base_y':y,'center':center_hit,'sample_count':len(pts),'hit_count':len(hits),'coverage':len(hits)/len(pts),'min_gap':min(hits,default=None),'median_gap':statistics.median(hits) if hits else None,'max_gap':max(hits,default=None),'classification':classify(hits,len(pts),contact_gap,penetration,min_coverage),'sampled_negative_offset_count':sum(h< -penetration for h in hits),'sampled_gap_count':sum(h>contact_gap for h in hits),'samples':samples}


def audit(g,contract):
    require(isinstance(contract,dict) and contract.get('schema')==SCHEMA,'unsupported contract schema')
    require(set(contract)<={'schema','objects','targets','support_ids','target_support_ids','parameters'},'unknown contract fields')
    default={'max_samples':24,'base_band':.002,'contact_gap':.004,'penetration':.003,'below':.08,'above':.03,'min_coverage':.5}
    params=contract.get('parameters',{});require(isinstance(params,dict) and set(params)<=set(default),'unknown parameters');kw={**default,**params}
    require(type(kw['max_samples']) is int and 3<=kw['max_samples']<=128,'max_samples must be 3..128')
    for k in set(default)-{'max_samples'}:kw[k]=scalar(kw[k],k);require(kw[k]>0,f'{k} must be positive')
    require(kw['contact_gap']<kw['below'] and kw['penetration']<kw['above'] and kw['min_coverage']<=1,'invalid probe/coverage')
    objects=contract.get('objects');require(isinstance(objects,list) and 0<len(objects)<=MAX_OBJECTS,'objects required (maximum 20,000)')
    specs={};cache={};transformed={};ntris=0
    for o in objects:
        require(isinstance(o,dict),'object entry must be an object');require(set(o)<={'id','mesh','translation','yaw','role'},'unknown object fields: only translation and Y yaw are supported')
        require('role' not in o or isinstance(o['role'],str),'role metadata must be text');oid=o.get('id');mesh=o.get('mesh')
        require(isinstance(oid,str) and oid and oid not in specs and isinstance(mesh,str) and mesh,'missing/duplicate object id or mesh')
        pos=position(o.get('translation',[0,0,0]),oid);yaw=scalar(o.get('yaw',0),oid)
        specs[oid]=(mesh,pos,yaw)
    targets=contract.get('targets');support_ids=contract.get('support_ids');require(isinstance(targets,list) and targets and isinstance(support_ids,list) and support_ids,'targets and support_ids required')
    require(all(isinstance(x,str) and x in specs for x in targets+support_ids),'unknown target/support id');require(len(set(targets))==len(targets) and len(set(support_ids))==len(support_ids),'duplicate target/support id')
    overrides=contract.get('target_support_ids',{});require(isinstance(overrides,dict) and set(overrides)<=set(targets),'invalid override target ids')
    require(all(isinstance(v,list) and v and len(set(v))==len(v) and all(isinstance(x,str) and x in specs for x in v) for v in overrides.values()),'unknown/duplicate override support ids')
    selected=set(targets)|set(support_ids)|{x for v in overrides.values() for x in v}
    for oid in sorted(selected):
        mesh,pos,yaw=specs[oid]
        if mesh not in cache:cache[mesh]=decoded(g,mesh)
        ntris+=len(cache[mesh]);require(ntris<=MAX_TRIANGLES,'transformed triangle budget exceeded');tris=world_mesh(cache[mesh],pos,yaw);require(tris,f'{oid}: empty geometry')
        transformed[oid]=(bounds([p for tri in tris for p in tri]),tris,[(k,*bounds(tri),tri) for k,tri in enumerate(tris)])
    rows={};budget=ProbeBudget()
    for oid in targets:
        other=overrides.get(oid,support_ids);budget.charge(len(other));require(any(x!=oid for x in other),f'{oid}: no support other than itself')
        candidates=[(x,transformed[x][0],transformed[x][2]) for x in other if x!=oid]
        rows[oid]=audit_target(transformed[oid][1],candidates,budget=budget,**kw)
    return {'schema':SCHEMA,'parameters':kw,'target_count':len(targets),'support_count':len(set(support_ids)|{x for v in overrides.values() for x in v}),'triangles_transformed':ntris,'probe_checks':budget.used,'probe_check_limit':budget.limit,'targets':rows,'scope':'Advisory vertical samples of declared rigid instances only. Center is independent, not sole verdict. Semelle uses low vertices/face centroids; missing supports, negative offsets or gaps may be intentional or undersampled. No physical collision, stability, full containment or artistic approval.'}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('glb',type=Path);p.add_argument('contract',type=Path);p.add_argument('--out',type=Path);a=p.parse_args()
    try:
        contract=json.loads(a.contract.read_text(encoding='utf-8-sig'));result=audit(GLB(a.glb),contract);result['glb_sha256']=digest(a.glb);result['contract_sha256']=digest(a.contract);s=json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
        if a.out:
            with a.out.open('x',encoding='utf8',newline='\n') as f:f.write(s)
        print(s,end='');return 0
    except (OSError,ValueError,TypeError,KeyError,IndexError) as e:print(e);return 2
if __name__=='__main__':raise SystemExit(main())
