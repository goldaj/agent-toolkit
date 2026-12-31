"""Propose small horizontal offsets for a rigid ceiling-mounted mesh.
Original MIT utility. Advisory only; no scene edit, contact/stability or art verdict.
Reuses the existing GLB triangle intersection and projected-height kernels.
"""
from __future__ import annotations
import argparse,json,math
from pathlib import Path
from mesh_intersections import GLB,Tree,bounds,overlaps,inside,crossings,decoded,digest
from mesh_support_gap import projected_height
from instance_support_gap import require,scalar,position,world_mesh,world_point

SCHEMA='ceiling-mount-probe/1'
MAX_TRIANGLES=1_000_000
MAX_CHECKS=10_000_000

class Budget:
    def __init__(self):self.used=0
    def charge(self,n=1):
        require(self.used+n<=MAX_CHECKS,'probe work budget exceeded; partition the declared surfaces')
        self.used+=n

def occurrence(spec,g,cache):
    require(isinstance(spec,dict) and set(spec)<={'id','mesh','translation','yaw'},'unknown rigid occurrence fields')
    ident=spec.get('id');mesh=spec.get('mesh');require(isinstance(ident,str) and ident and isinstance(mesh,str) and mesh,'missing rigid id/mesh')
    t=position(spec.get('translation',[0,0,0]),ident);yaw=scalar(spec.get('yaw',0),ident)
    if mesh not in cache:cache[mesh]=decoded(g,mesh)
    return ident,world_mesh(cache[mesh],t,yaw),t,yaw

def candidate_offsets(step,max_offset):
    n=int(math.floor(max_offset/step+1e-10));out=[(i*step,j*step) for i in range(-n,n+1) for j in range(-n,n+1) if math.hypot(i*step,j*step)<=max_offset+1e-10]
    return sorted(out,key=lambda q:(q[0]**2+q[1]**2,q[0],q[1]))

def find_support(samples,surfaces,support_ids,min_embed,max_embed,budget):
    """All declared cap anchors must hit the same selected surface id in the embed band."""
    choices=[]
    for ident,bb,tris,tree in surfaces:
        if ident not in support_ids:continue
        hits=[]
        for x,mount_y,z in samples:
            budget.charge()
            # Select projected triangles overlapping cap anchor and narrow vertical band.
            q=((x-1e-8,mount_y-max_embed-1e-8,z-1e-8),(x+1e-8,mount_y-min_embed+1e-8,z+1e-8));ys=[]
            if overlaps(bb,q):
                for t in tree.candidates(q):
                    budget.charge();h=projected_height(t,x,z)
                    if h is not None and min_embed-1e-8<=mount_y-h<=max_embed+1e-8:ys.append(h)
            if not ys:break
            h=max(ys);hits.append({'point':[x,mount_y,z],'support_y':h,'embed':mount_y-h})
        if len(hits)==len(samples):choices.append((ident,hits))
    return choices

def audit(g,contract):
    require(isinstance(contract,dict) and contract.get('schema')==SCHEMA and set(contract)<={'schema','mount','surfaces','support_ids','cap_anchor','cap_samples','parameters'},'unknown schema/contract fields')
    cache={};mid,mount,t,yaw=occurrence(contract.get('mount'),g,cache)
    require(mount,'empty mount mesh')
    specs=contract.get('surfaces');require(isinstance(specs,list) and 0<len(specs)<=500,'surfaces required (limit 500)');surfaces=[];seen={mid};ntris=len(mount)
    for spec in specs:
        ident,tris,_,_=occurrence(spec,g,cache);require(ident not in seen and tris,'duplicate/empty surface');seen.add(ident);ntris+=len(tris);require(ntris<=MAX_TRIANGLES,'transformed triangle budget exceeded');surfaces.append((ident,bounds([q for tri in tris for q in tri]),tris,Tree([(bounds(q),q) for q in tris])))
    support_ids=contract.get('support_ids');require(isinstance(support_ids,list) and support_ids and all(isinstance(s,str) and s in seen and s!=mid for s in support_ids) and len(set(support_ids))==len(support_ids),'unknown or duplicate support id')
    default={'step':.10,'max_offset':.70,'min_embed':.0,'max_embed':.0041,'cap_radius':.145,'cap_depth':.0045,'cap_upper_margin':.001}
    params=contract.get('parameters',{});require(isinstance(params,dict) and set(params)<=set(default),'unknown parameters');kw={k:scalar(v,k) for k,v in {**default,**params}.items()};require(0<kw['step']<=kw['max_offset']<=2 and kw['step']>=.01 and 0<=kw['min_embed']<=kw['max_embed']<=kw['cap_depth']<=.10 and 0<kw['cap_radius']<=1 and 0<=kw['cap_upper_margin']<=.05,'invalid bounded search parameters')
    require(kw['max_offset']/kw['step']<=30,'candidate grid exceeds bound')
    def xy(v,label):
        require(isinstance(v,list) and len(v)==2,'cap anchor/sample needs [x,z] in mount local units');return tuple(scalar(q,label) for q in v)
    anchor=xy(contract.get('cap_anchor',[0,0]),'cap_anchor');sample_specs=contract.get('cap_samples',[list(anchor)]);require(isinstance(sample_specs,list) and 0<len(sample_specs)<=25,'cap_samples must be 1..25');samples=[xy(v,'cap_samples') for v in sample_specs]
    require(all(math.hypot(x-anchor[0],z-anchor[1])<=kw['cap_radius'] for x,z in samples),'cap sample outside declared mount radius')
    A=world_point((anchor[0],0,anchor[1]),t,yaw);S=[world_point((x,0,z),t,yaw) for x,z in samples];top=max(q[1] for tri in mount for q in tri);basebb=bounds([q for tri in mount for q in tri]);budget=Budget();attempts=[];result=None
    # The declared cap samples must actually intersect the top band of the mount mesh, not empty space.
    mtree=Tree([(bounds(q),q) for q in mount]);cap_witness=[]
    for x,_,z in S:
        box=((x-1e-8,top-kw['cap_depth']-1e-8,z-1e-8),(x+1e-8,top+1e-8,z+1e-8));ys=[]
        for tri in mtree.candidates(box):
            budget.charge();h=projected_height(tri,x,z)
            if h is not None and top-kw['cap_depth']-1e-8<=h<=top+1e-8:ys.append(h)
        require(bool(ys),'declared cap sample has no mount surface in top band')
        cap_witness.append({'point':[x,top,z],'mount_y':max(ys)})
    for dx,dz in candidate_offsets(kw['step'],kw['max_offset']):
        moved_anchor=(A[0]+dx,A[2]+dz);moved_samples=[(q['point'][0]+dx,q['mount_y'],q['point'][2]+dz) for q in cap_witness];support_options=find_support(moved_samples,surfaces,support_ids,kw['min_embed'],kw['max_embed'],budget)
        row={'offset':[dx,dz],'matching_supports':[k for k,_ in support_options]};attempts.append(row)
        if not support_options:row['status']='no_declared_support_in_embed_band';continue
        moved=[tuple((x+dx,y,z+dz) for x,y,z in tri) for tri in mount];bb=((basebb[0][0]+dx,basebb[0][1],basebb[0][2]+dz),(basebb[1][0]+dx,basebb[1][1],basebb[1][2]+dz));rad=kw['cap_radius'];cx,cz=moved_anchor;roi=((cx-rad,top-kw['cap_depth'],cz-rad),(cx+rad,top+kw['cap_upper_margin'],cz+rad));all_cross={}
        # Compute strict intersections once. Cap mounting is allowed only with chosen support and within precise ROI.
        for ident,sbb,_,tree in surfaces:
            budget.charge()
            if not overlaps(bb,sbb):continue
            cap=other=0;witness=[]
            for tri in moved:
                budget.charge()
                for st in tree.candidates(bounds(tri)):
                    budget.charge();hit=list(crossings(tri,st))
                    if not hit:continue
                    if all(inside(q,roi) for q in hit):cap+=1
                    else:
                        other+=1
                        if len(witness)<4:witness.append(list(next(q for q in hit if not inside(q,roi))))
            if cap or other:all_cross[ident]={'inside_cap':cap,'outside_cap':other,'outside_samples':witness}
        row['crossings']=all_cross;row['status']='strict_crossing_outside_mount'
        for sid,hits in support_options:
            if any(v['outside_cap'] or (k!=sid and v['inside_cap']) for k,v in all_cross.items()):continue
            row['status']='candidate_found';result={'offset':[dx,dz],'translation':[t[0]+dx,t[1],t[2]+dz],'yaw':yaw,'support_id':sid,'cap_top':top,'cap_region':roi,'anchor_support':hits,'allowed_cap_crossings':all_cross.get(sid,{}).get('inside_cap',0),'unexplained_crossings':0};break
        if result is not None:break
    return {'schema':SCHEMA,'mount_id':mid,'parameters':kw,'candidate':result,'attempts':attempts,'mount_cap_witnesses':cap_witness,'transformed_triangles':ntris,'probe_checks':budget.used,'scope':'First admissible grid offset by Euclidean distance among explicitly declared rigid static surfaces; center or declared cap samples only, strict noncoplanar triangle crossing only. May miss containment, attachments, other objects, hidden supports, stability and native render/collision. No automatic pose edits.'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('glb',type=Path);p.add_argument('contract',type=Path);p.add_argument('--out',type=Path);a=p.parse_args()
    try:
        result=audit(GLB(a.glb),json.loads(a.contract.read_text('utf-8-sig')));result['asset_sha256']=digest(a.glb);result['contract_sha256']=digest(a.contract);s=json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
        if a.out:
            with a.out.open('x',encoding='utf-8',newline='\n') as f:f.write(s)
        print(s,end='');return 0
    except (OSError,ValueError,TypeError,KeyError,IndexError) as e:print(e);return 2
if __name__=='__main__':raise SystemExit(main())
