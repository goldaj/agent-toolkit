"""Advisory horizontal seam continuity sampling of explicit local GLB wall regions.
MIT License. Copyright (c) 2026 goldaj.
No automatic segmentation, seal/watertightness, collision, repair or art verdict.
"""
from __future__ import annotations
import argparse,hashlib,json,math,struct
from pathlib import Path
from interior_audit import GLB,digest
from mesh_intersections import decoded,Tree,bounds
from camera_diagnostic import ray_triangle
SCHEMA='mesh-seam-continuity/1'
MAX_REGIONS=64;MAX_MESHES=32;MAX_RAYS=32768;MAX_TRIANGLES=1_000_000;MAX_POSITIONS=3_000_000
MAX_CHECKS=10_000_000;MAX_GLB=512*1024*1024;MAX_CONTRACT=1024*1024
def require(v,m):
 if not v:raise ValueError(m)
def number(v,limit=1e5):
 if type(v) not in (int,float):return False
 try:return abs(v)<=limit and math.isfinite(v)
 except OverflowError:return False
def text(v):return type(v) is str and 0<len(v)<=200
def vector(v,n):return type(v) is list and len(v)==n and all(number(x) for x in v)
def interval(v,lo,hi):return vector(v,2) and lo<=v[0]<=v[1]<=hi
def validate(c):
 require(type(c) is dict and set(c)=={'schema','asset_sha256','regions'} and c['schema']==SCHEMA,'invalid contract schema/fields')
 h=c['asset_sha256'];require(type(h) is str and len(h)==64 and all(x in '0123456789abcdef' for x in h),'asset_sha256 required')
 rs=c['regions'];require(type(rs) is list and 0<len(rs)<=MAX_REGIONS,'invalid region count')
 names=set();ids=set();rays=0
 for r in rs:
  require(type(r) is dict and {'id','meshes','path','normal','depth','offsets_y','samples'}<=set(r)<= {'id','meshes','path','normal','depth','offsets_y','samples','exclusions','label'},'invalid region fields')
  require(text(r['id']) and r['id'] not in ids,'invalid/duplicate region id');ids.add(r['id'])
  require('label' not in r or text(r['label']),'invalid label')
  ns=r['meshes'];require(type(ns)is list and 0<len(ns)<=MAX_MESHES and all(text(x) for x in ns) and len(ns)==len(set(ns)),'invalid/duplicate mesh selection')
  names.update(ns);require(len(names)<=MAX_MESHES,'mesh count budget exceeded')
  p=r['path'];require(type(p)is list and len(p)==2 and all(vector(x,3)for x in p),'invalid path')
  dx=p[1][0]-p[0][0];dz=p[1][2]-p[0][2];length=math.hypot(dx,dz)
  require(1e-4<=length<=1000,'nonzero horizontal path length required')
  n=r['normal'];require(vector(n,2) and abs(math.hypot(*n)-1)<=1e-6,'unit horizontal normal required')
  require(abs(dx*n[0]+dz*n[1])/length<=1e-6,'normal perpendicular to path required')
  require(interval(r['depth'],-10,10) and 1e-4<=r['depth'][1]-r['depth'][0]<=10,'invalid local depth segment')
  oy=r['offsets_y'];require(type(oy)is list and 0<len(oy)<=65 and all(number(y,10)for y in oy) and len(set(oy))==len(oy),'invalid/duplicate Y offsets')
  require(type(r['samples'])is int and 2<=r['samples']<=257,'samples must be 2..257 (inclusive endpoints)')
  rays+=r['samples']*len(oy);require(rays<=MAX_RAYS,'ray budget exceeded')
  ex=r.get('exclusions',[]);require(type(ex)is list and len(ex)<=64,'invalid exclusions')
  for x in ex:
   require(type(x)is dict and set(x)=={'t','offset_y','reason'} and interval(x['t'],0,1) and interval(x['offset_y'],-10,10) and text(x['reason']),'exclusions require closed t/offset_y interval and explicit reason')
 return rs,sorted(names)
def declared(g,n):
 require(n in g.meshes,'unknown mesh')
 ts=vs=0
 for p in g.meshes[n]['primitives']:
  require(p.get('mode',4)==4 and not p.get('extensions') and not p.get('targets'),'rigid triangles required')
  pos=p['attributes']['POSITION'];require(type(pos)is int and 0<=pos<len(g.document['accessors']),'invalid POSITION index')
  a=g.document['accessors'][pos];v=a['count'];require(type(v)is int and v>0 and a.get('type')=='VEC3' and a.get('componentType')==5126,'invalid declared positions')
  ix=p.get('indices',pos);require(type(ix)is int and 0<=ix<len(g.document['accessors']),'invalid index accessor')
  count=g.document['accessors'][ix]['count'];require(type(count)is int and count>0 and count%3==0,'invalid declared triangles')
  ts+=count//3;vs+=v
  require(ts<=MAX_TRIANGLES and vs<=MAX_POSITIONS,'selected geometry budget exceeded')
 return ts,vs
def run_region(r,trees,budget):
 a,b=r['path'];n=r['samples'];nx,nz=r['normal'];norm=math.hypot(nx,nz);d=(nx/norm,0,nz/norm);lo,hi=r['depth'];span=hi-lo
 out=[];spacing=math.hypot(b[0]-a[0],b[2]-a[2])/(n-1)
 for offset in r['offsets_y']:
  row=[];run=longest=0;miss=hit=excluded=0
  for i in range(n):
   t=i/(n-1);base=tuple(a[j]+t*(b[j]-a[j])+(offset if j==1 else 0)for j in range(3));reasons=[x['reason']for x in r.get('exclusions',[]) if x['t'][0]<=t<=x['t'][1] and x['offset_y'][0]<=offset<=x['offset_y'][1]]
   if reasons:
    row.append({'index':i,'t':t,'base':base,'status':'excluded','reasons':reasons});excluded+=1;run=0;continue
   p=tuple(base[j]+lo*d[j]for j in range(3));q=tuple(base[j]+hi*d[j]for j in range(3));box=(tuple(min(p[j],q[j])-1e-8 for j in range(3)),tuple(max(p[j],q[j])+1e-8 for j in range(3)))
   best=None
   for name in sorted(r['meshes']):
    tree=trees[name]
    for tri in tree.candidates(box):
     budget['triangle_checks']+=1;require(budget['triangle_checks']<=MAX_CHECKS,'candidate ray work budget exceeded')
     v=ray_triangle(p,d,tri,0,span)
     if v is not None and (best is None or (v,name)<best):best=(v,name)
   budget['rays']+=1
   if best is None:
    miss+=1;run+=1;longest=max(longest,run);row.append({'index':i,'t':t,'base':base,'status':'miss'})
   else:
    hit+=1;run=0;v,name=best;row.append({'index':i,'t':t,'base':base,'status':'hit','mesh':name,'distance_from_start_m':v,'hit_point':[p[j]+v*d[j]for j in range(3)]})
  assessed=hit+miss
  out.append({'offset_y':offset,'assessed':assessed,'hits':hit,'misses':miss,'excluded':excluded,'hit_fraction':hit/assessed if assessed else None,'longest_consecutive_miss_samples':longest,'sampled_miss_run_span_m':max(0,longest-1)*spacing,'samples':row})
 return {'id':r['id'],'contract_region':r,'sample_spacing_horizontal_m':spacing,'offsets':out,'advisory_misses':sum(x['misses']for x in out),'no_assessment':all(x['assessed']==0 for x in out)}
def canonical(c):return hashlib.sha256(json.dumps(c,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode('ascii')).hexdigest()
def unique_pairs(items):
 result={}
 for k,v in items:require(k not in result,'duplicate JSON key');result[k]=v
 return result
def load_contract(p):
 p=Path(p);require(p.stat().st_size<=MAX_CONTRACT,'contract byte budget exceeded');raw=p.read_bytes();require(len(raw)<=MAX_CONTRACT,'contract byte budget exceeded')
 return json.loads(raw.decode('utf-8'),object_pairs_hook=unique_pairs),hashlib.sha256(raw).hexdigest()
def analyze(glb,c):
 regions,names=validate(c);glb=Path(glb);require(glb.stat().st_size<=MAX_GLB,'GLB byte budget exceeded');h=digest(glb);require(h==c['asset_sha256'],'GLB digest mismatch')
 g=GLB(glb);trees={};total_t=total_v=0
 # All counts checked before any scene geometry decoded. Not a hostile-file memory sandbox.
 for n in names:
  ts,vs=declared(g,n);total_t+=ts;total_v+=vs;require(total_t<=MAX_TRIANGLES and total_v<=MAX_POSITIONS,'cumulative geometry budget exceeded')
 for n in names:
  ts=decoded(g,n);require(bool(ts) and len(ts)==declared(g,n)[0],'decoded triangle count mismatch')
  require(all(number(x,1e6)for t in ts for p in t for x in p),'nonfinite/extreme coordinates')
  trees[n]=Tree([(bounds(q),q)for q in ts])
 budget={'rays':0,'triangle_checks':0}
 results=[run_region(r,trees,budget)for r in regions]
 require(glb.stat().st_size<=MAX_GLB and digest(glb)==h,'GLB changed during analysis')
 return {'schema':SCHEMA,'asset_sha256':h,'canonical_contract_sha256':canonical(c),'regions':results,'budget':budget,'selected_triangles':total_t,'selected_positions_declared':total_v,'advisory_only':True,'scope':'Baked local identity GLB meshes only, sampled horizontal finite rays through declared wall ROI. A hit can be unrelated material; a miss can be an intentional opening, grazing/parallel face, or uncovered ROI. No inference of physical seal, actual continuous gap length, collision, occlusion, art or native QA. Excluded samples are explicit and never counted as hits.'}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('glb',type=Path);p.add_argument('contract',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 try:
  require(not a.out.exists(),'refusing overwrite');c,h=load_contract(a.contract);r=analyze(a.glb,c);r['contract_sha256']=h
  with a.out.open('x',encoding='utf8',newline='\n')as f:f.write(json.dumps(r,allow_nan=False,indent=2,ensure_ascii=False)+'\n')
  print(json.dumps({'regions':len(r['regions']),'rays':r['budget']['rays'],'advisory_misses':sum(q['advisory_misses']for q in r['regions'])}));return 0
 except (OSError,ValueError,TypeError,KeyError,IndexError,OverflowError,struct.error)as e:print(e);return 2
if __name__=='__main__':raise SystemExit(main())
