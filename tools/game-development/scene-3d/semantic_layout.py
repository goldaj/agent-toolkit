"""Deterministic spatial proposal, not scene generation or visual/physics QA.
MIT License. Copyright (c) 2026 goldaj.

Input: semantic modules with real footprint variants and declared anchor preferences,
room rectangle and reserved zones (door, stairs, circulation); output plan and signature.
All geometry in floor-plane x,z. Rotations limited to quadrants, reproducible by seed.
"""
from __future__ import annotations
import argparse, hashlib, itertools, json, math, random, re
from pathlib import Path

def finite_number(x):
    if not isinstance(x,(int,float)) or isinstance(x,bool) or not math.isfinite(x):raise ValueError("invalid numeric value")
    return float(x)

def rectangle(r):
    if len(r)!=4 or not all(isinstance(a,(int,float)) and not isinstance(a,bool) and math.isfinite(a) for a in r) or r[0]>=r[2] or r[1]>=r[3]:raise ValueError('invalid rectangle')
    return tuple(map(float,r))
def intersects(a,b,margin=0):
    return min(a[2],b[2]+margin)>max(a[0],b[0]-margin) and min(a[3],b[3]+margin)>max(a[1],b[1]-margin)
def contained(a,b,margin=0):return a[0]>=b[0]+margin and a[1]>=b[1]+margin and a[2]<=b[2]-margin and a[3]<=b[3]-margin
def center(r):return ((r[0]+r[2])/2,(r[1]+r[3])/2)
def dist(a,b):return math.hypot(a[0]-b[0],a[1]-b[1])
def rect_at(x,z,w,d,a):
    if a%2:w,d=d,w
    return x-w/2,z-d/2,x+w/2,z+d/2

def propose(contract,seed):
    if contract.get('schema')!='semantic-layout/1':raise ValueError('unsupported schema')
    room=rectangle(contract['room']);reserved=[rectangle(r) for r in contract.get('reserved',[])];zones={k:rectangle(v) for k,v in contract['zones'].items()}
    if not isinstance(seed,int) or isinstance(seed,bool):raise ValueError('seed must be an integer')
    gap=finite_number(contract.get('clearance',.15));step=finite_number(contract.get('grid_step',.50))
    wall_max=finite_number(contract.get('wall_max_distance',max(.60,gap)))
    if not math.isfinite(gap) or not math.isfinite(step) or gap<0 or step<=0 or wall_max<gap:raise ValueError('invalid spacing')
    mods=contract['modules'];names=[m['id'] for m in mods]
    if not names or len(names)>128 or not all(isinstance(n,str) and n for n in names) or len(set(names))!=len(names):raise ValueError('invalid number or identities of modules')
    if any(not m.get('variants') or not m.get('role') or m['zone'] not in zones for m in mods):raise ValueError('missing module semantics')
    for m in mods:
        if not isinstance(m.get('wall',False),bool):raise ValueError('wall must be boolean')
        if len({v['mesh'] for v in m['variants']})!=len(m['variants']):raise ValueError('variant mesh identities must be distinct')
        gs=[v.get('geometry_sha256') for v in m['variants']]
        if any(h is not None for h in gs) and (not all(isinstance(h,str) and re.fullmatch('[0-9a-f]{64}',h) for h in gs) or len(set(gs))!=len(gs)):raise ValueError('geometry witnesses must be complete and distinct')
    if any(not contained(r,room) for r in reserved) or any(not contained(r,room) for r in zones.values()):raise ValueError('zones outside room')
    nx=int((room[2]-room[0])/step);nz=int((room[3]-room[1])/step)
    if nx<1 or nz<1:raise ValueError('grid has no cell')
    orientation_count=0
    for mod in mods:
        for v in mod['variants']:
            rots=v.get('orientations',[0,1,2,3]);w,d=map(finite_number,v['footprint'])
            if not isinstance(v['mesh'],str) or not v['mesh'] or w<=0 or d<=0 or not isinstance(rots,list) or not rots or len(rots)>4 or any(type(a) is not int or a not in (0,1,2,3) for a in rots) or len(set(rots))!=len(rots):raise ValueError('invalid variant')
            orientation_count+=len(rots)
    if nx*nz*orientation_count>150000:raise ValueError('candidate budget exceeded')
    rng=random.Random(seed);candidate={}
    for mod in mods:
        zone=zones[mod['zone']];target=center(zone);cs=[]
        for v in mod['variants']:
            w,d=map(finite_number,v['footprint']);rots=v.get('orientations',[0,1,2,3]);mesh=v['mesh']
            # Select shape by seed, but maintain proper semantic anchor; not a color change.
            shape_bias=rng.random()*.50
            for i,j,a in itertools.product(range(nx),range(nz),rots):
                x=room[0]+(i+.5)*step;z=room[1]+(j+.5)*step;b=rect_at(x,z,w,d,a)
                if not contained(b,zone) or not contained(b,room,gap) or any(intersects(b,r,gap) for r in reserved):continue
                # Wall anchored modules should face into room rather than toward nearest wall.
                if mod.get('wall',False):
                    wall_distance=[room[3]-b[3],b[0]-room[0],b[1]-room[1],room[2]-b[2]]
                    # +Z front: toward interior from rear (a=0), from left with +X (a=3), etc.
                    # Accept any equally near wall with matching facing at a corner.
                    nearest=min(wall_distance)
                    if nearest>wall_max or not any(abs(v-nearest)<=1e-9 and a==[2,3,0,1][i] for i,v in enumerate(wall_distance)):continue
                score=dist((x,z),target)+shape_bias+rng.random()*.20
                cs.append((score,{'id':mod['id'],'role':mod['role'],'mesh':mesh,'geometry_sha256':v.get('geometry_sha256'),'x':round(x,6),'z':round(z,6),'quarter_turn':a,'bounds':list(b),'zone':mod['zone']}))
        cs.sort(key=lambda t:(t[0],t[1]['mesh'],t[1]['x'],t[1]['z'],t[1]['quarter_turn']))
        candidate[mod['id']]=[c for _,c in cs[:225]]
        if not cs:raise ValueError('no geometric candidate for '+mod['id'])
    order=sorted(names,key=lambda n:len(candidate[n]));selected=[];visits=0
    def solve(i):
        nonlocal visits
        if i==len(order):return True
        n=order[i]
        for c in candidate[n]:
            visits+=1
            if visits>30000:return False
            if any(intersects(c['bounds'],p['bounds'],gap) for p in selected):continue
            selected.append(c)
            if solve(i+1):return True
            selected.pop()
        return False
    if not solve(0):raise ValueError('proposal infeasible within bounded search')
    selected.sort(key=lambda p:p['id']);layout_signature=hashlib.sha256(json.dumps(selected,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    return {'schema':'semantic-layout-proposal/1','seed':seed,'placements':selected,'signature':layout_signature,'candidate_visits':visits,'candidate_budget':nx*nz*orientation_count,'grid_step':step,'clearance':gap,'wall_max_distance':wall_max,'scope':'2D footprint proposal only; real 3D assets, traversal, materials and manual review remain required'}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('contract',type=Path);ap.add_argument('--seed',type=int,required=True);a=ap.parse_args()
    try:
        raw=a.contract.read_bytes();result=propose(json.loads(raw),a.seed);result['contract_sha256']=hashlib.sha256(raw).hexdigest()
    except (OSError,ValueError,TypeError,KeyError,AttributeError,OverflowError) as e:
        print(json.dumps({'error':str(e)},ensure_ascii=False));return 2
    print(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False));return 0
if __name__=='__main__':raise SystemExit(main())
