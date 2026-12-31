"""Advisory projected topography and occupied footprint of declared local GLB regions.
MIT License. Copyright (c) 2026 goldaj.
No semantic classification, textile simulation, material, contact, visibility or art verdict.
"""
from __future__ import annotations
import argparse,json,math,statistics,re,hashlib,struct
from pathlib import Path
from interior_audit import GLB,digest
from mesh_intersections import decoded
from mesh_support_gap import projected_height
SCHEMA='mesh-region-topography/2'
MAX_REGIONS,MAX_PAIRS,MAX_SAMPLES,MAX_TRIANGLE_SCANS,MAX_PROBES=64,64,65536,6_000_000,20_000_000
MAX_LOADED_TRIANGLES=1_000_000
MAX_LOADED_POSITIONS=3_000_000
MAX_GLB_BYTES=512*1024*1024
MAX_CONTRACT_BYTES=1024*1024

def require(ok,message):
    if not ok: raise ValueError(message)

def num(x):
    if type(x) not in (int,float):return False
    try:return math.isfinite(x)
    except OverflowError:return False
def string(x):return type(x) is str and 0<len(x)<=200

def quantile(values,q):
    if not values:return None
    a=sorted(values);t=(len(a)-1)*q;i=math.floor(t);j=math.ceil(t);return a[i]+(a[j]-a[i])*(t-i)

def validate(contract):
    require(type(contract) is dict and set(contract)<= {'schema','asset_sha256','regions','pairs'},'unsupported top-level fields')
    require(contract.get('schema')==SCHEMA,'schema mismatch')
    require(type(contract.get('asset_sha256')) is str and re.fullmatch(r'[0-9a-f]{64}',contract['asset_sha256']) is not None,'asset_sha256 required (lowercase hexadecimal)')
    regions=contract.get('regions');pairs=contract.get('pairs',[])
    require(type(regions) is list and 0<len(regions)<=MAX_REGIONS,'invalid region count')
    require(type(pairs) is list and len(pairs)<=MAX_PAIRS,'invalid pair count')
    ids={};count=0
    for r in regions:
        require(type(r) is dict and set(r)<= {'id','mesh','bounds','grid','label'},'unknown region fields')
        require(string(r.get('id')) and string(r.get('mesh')),'invalid id/mesh')
        require('label' not in r or string(r['label']),'invalid label')
        require(r['id'] not in ids,'duplicate id')
        b=r.get('bounds');g=r.get('grid')
        require(type(b) is list and len(b)==2 and all(type(v) is list and len(v)==3 and all(num(x) and abs(x)<=1e5 for x in v) for v in b),'invalid bounds')
        require(all(1e-5<=b[1][k]-b[0][k]<=1e5 for k in range(3)),'non-positive/extreme extent')
        require(type(g) is list and len(g)==2 and all(type(n) is int and 3<=n<=65 for n in g),'grid must be 3..65 integer X,Z')
        count+=g[0]*g[1];require(count<=MAX_SAMPLES,'sample budget exceeded')
        ids[r['id']]=r
    seen=set()
    for p in pairs:
        require(type(p) is list and len(p)==2 and all(string(x) and x in ids for x in p),'unknown pair')
        require(p[0]!=p[1] and tuple(sorted(p)) not in seen,'duplicate or self pair')
        require(ids[p[0]]['grid']==ids[p[1]]['grid'],'pair grids must match')
        seen.add(tuple(sorted(p)))
    return regions,pairs

def probe(triangles,bounds,grid,budget):
    """Grid centers in local XZ. Highest intersection within explicit Y slice."""
    lo,hi=bounds;nx,nz=grid;dx=(hi[0]-lo[0])/nx;dz=(hi[2]-lo[2])/nz
    xs=[lo[0]+(i+.5)*dx for i in range(nx)];zs=[lo[2]+(j+.5)*dz for j in range(nz)]
    result=[[None]*nx for _ in range(nz)]
    budget['triangle_scans']+=len(triangles);require(budget['triangle_scans']<=MAX_TRIANGLE_SCANS,'triangle scan budget exceeded')
    for tri in triangles:
        if not all(num(v) and abs(v)<=1e6 for p in tri for v in p):raise ValueError('invalid triangle coordinate')
        qlo=[min(p[k] for p in tri) for k in range(3)];qhi=[max(p[k] for p in tri) for k in range(3)]
        if any(qhi[k]<lo[k] or qlo[k]>hi[k] for k in range(3)):continue
        ia=max(0,math.ceil((qlo[0]-lo[0])/dx-.5-1e-8));ib=min(nx-1,math.floor((qhi[0]-lo[0])/dx-.5+1e-8))
        ja=max(0,math.ceil((qlo[2]-lo[2])/dz-.5-1e-8));jb=min(nz-1,math.floor((qhi[2]-lo[2])/dz-.5+1e-8))
        if ia>ib or ja>jb:continue
        budget['probe_checks']+=(ib-ia+1)*(jb-ja+1);require(budget['probe_checks']<=MAX_PROBES,'projected probe budget exceeded')
        for j in range(ja,jb+1):
            for i in range(ia,ib+1):
                y=projected_height(tri,xs[i],zs[j]);old=result[j][i]
                if y is not None and lo[1]<=y<=hi[1] and (old is None or y>old):result[j][i]=y
    vals=[v for row in result for v in row if v is not None];n=nx*nz
    center=[];border=[];grad=[]
    for j,row in enumerate(result):
        for i,v in enumerate(row):
            if v is None:continue
            (center if .25<=(i+.5)/nx<=.75 and .25<=(j+.5)/nz<=.75 else border).append(v)
            if i+1<nx and row[i+1] is not None:grad.append(abs(row[i+1]-v)/dx)
            if j+1<nz and result[j+1][i] is not None:grad.append(abs(result[j+1][i]-v)/dz)
    y5=quantile(vals,.05);y95=quantile(vals,.95);c50=quantile(center,.5);b50=quantile(border,.5)
    return {'sample_count':n,'hit_count':len(vals),'hit_fraction':len(vals)/n,'height_p05':y5,'height_p50':quantile(vals,.5),'height_p95':y95,'height_relief_p95_minus_p05':None if y5 is None else y95-y5,'center_count':len(center),'border_count':len(border),'center_median_minus_border_median':None if c50 is None or b50 is None else c50-b50,'adjacent_height_gradient_count':len(grad),'adjacent_height_gradient_p50':quantile(grad,.5),'adjacent_height_gradient_p95':quantile(grad,.95),'height_grid':result}

def compare(a,b,ar,br):
    aa=a['height_grid'];bb=b['height_grid'];alo,ahi=ar['bounds'];blo,bhi=br['bounds'];pa=pb=common=union=0;ds=[]
    for u,v in zip(aa,bb):
        for x,y in zip(u,v):
            pa+=x is not None;pb+=y is not None;union+=x is not None or y is not None
            if x is not None and y is not None:
                common+=1;ds.append(abs((x-alo[1])/(ahi[1]-alo[1])-(y-blo[1])/(bhi[1]-blo[1])))
    return {'a':ar['id'],'b':br['id'],'common_hit_count':common,'union_hit_count':union,'footprint_jaccard':common/union if union else None,'normalized_top_height_mean_abs_difference':statistics.fmean(ds) if ds else None,'normalized_top_height_p95_abs_difference':quantile(ds,.95),'hit_fraction_difference':abs(a['hit_fraction']-b['hit_fraction'])}

def declared_triangles(g, name):
    """Conservative selected triangle count, before triangle tuple allocation.
    Still not a hard bound on whole GLB file or accessor vertex memory.
    """
    require(name in g.meshes,'unknown mesh')
    total=0
    for p in g.meshes[name]['primitives']:
        require(p.get('mode',4)==4,'only triangle primitives supported')
        idx=p['indices'] if 'indices' in p else p['attributes']['POSITION']
        require(type(idx) is int and 0<=idx<len(g.document['accessors']),'invalid accessor index')
        n=g.document['accessors'][idx]['count'];require(type(n) is int and n>0 and n%3==0,'invalid declared triangle count')
        total+=n//3
        require(total<=MAX_LOADED_TRIANGLES,'selected mesh triangle load budget exceeded')
    return total


def canonical_hash(contract):
    return hashlib.sha256(json.dumps(contract,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode('ascii')).hexdigest()

def unique_object(items):
    out={}
    for key,value in items:
        require(key not in out,f'duplicate JSON key: {key}')
        out[key]=value
    return out

def load_contract(path):
    path=Path(path);require(path.stat().st_size<=MAX_CONTRACT_BYTES,'contract byte budget exceeded')
    raw=path.read_bytes();require(len(raw)<=MAX_CONTRACT_BYTES,'contract byte budget exceeded')
    return json.loads(raw.decode('utf-8'),object_pairs_hook=unique_object),hashlib.sha256(raw).hexdigest()

def declared_positions(g,name):
    require(name in g.meshes,'unknown mesh')
    total=0
    for p in g.meshes[name]['primitives']:
        idx=p['attributes']['POSITION'];require(type(idx) is int and 0<=idx<len(g.document['accessors']),'invalid position accessor index')
        a=g.document['accessors'][idx];n=a['count'];require(type(n) is int and n>0 and a.get('type')=='VEC3' and a.get('componentType')==5126,'invalid declared position accessor')
        total+=n;require(total<=MAX_LOADED_POSITIONS,'selected mesh position load budget exceeded')
    return total

def analyze(glb,contract):
    regions,pairs=validate(contract);glb=Path(glb)
    require(glb.stat().st_size<=MAX_GLB_BYTES,'GLB byte budget exceeded')
    asset_hash=digest(glb);require(asset_hash==contract['asset_sha256'],'GLB digest mismatch')
    g=GLB(glb);cache={};out={};rmap={r['id']:r for r in regions};budget={'triangle_scans':0,'probe_checks':0};loaded=0;loaded_positions=0
    for r in regions:
        if r['mesh'] not in cache:
            n=declared_triangles(g,r['mesh']);loaded+=n;require(loaded<=MAX_LOADED_TRIANGLES,'total selected mesh triangle load budget exceeded')
            loaded_positions+=declared_positions(g,r['mesh']);require(loaded_positions<=MAX_LOADED_POSITIONS,'total selected mesh position load budget exceeded')
            cache[r['mesh']]=decoded(g,r['mesh']);require(len(cache[r['mesh']])==n,'decoded triangle count mismatch')
        out[r['id']]={**r,**probe(cache[r['mesh']],r['bounds'],r['grid'],budget)}
    require(glb.stat().st_size<=MAX_GLB_BYTES and digest(glb)==asset_hash,'GLB changed during analysis')
    return {'schema':SCHEMA,'glb_sha256':asset_hash,'canonical_contract_sha256':canonical_hash(contract),'regions':out,'comparisons':[compare(out[a],out[b],rmap[a],rmap[b]) for a,b in pairs],'budget':budget,'scope':'Baked local identity GLB mesh, Y-up, same axes. Top intersection only inside declared Y slice; miss=unsampled or no intersection. Vertical faces may be missed, lower layers occluded, no depth/volume or collision. Pair normalization uses caller bounds and matching XZ grid, neither rotation nor scale alignment inferred. Labels are author-supplied, no semantic or artistic verdict.'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('glb',type=Path);p.add_argument('contract',type=Path);p.add_argument('--out',type=Path);a=p.parse_args()
    try:
        c,raw_hash=load_contract(a.contract);r=analyze(a.glb,c);r['contract_sha256']=raw_hash;data=json.dumps(r,allow_nan=False,indent=2,ensure_ascii=False)+'\n'
        if a.out:
            with a.out.open('x',encoding='utf8',newline='\n') as f:f.write(data)
        else:print(data,end='')
        return 0
    except (OSError,ValueError,TypeError,KeyError,IndexError,OverflowError,struct.error) as e:print(e);return 2
if __name__=='__main__':raise SystemExit(main())
