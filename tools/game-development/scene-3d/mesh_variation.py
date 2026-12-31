"""Advisory: detect exact repeated embedded mesh payloads in declared scene zones.

MIT License. Copyright (c) 2026 goldaj.
No inference of design intent, authorship, quality, collision or visibility.
"""
from __future__ import annotations
import argparse, hashlib, json, math, sys, struct
from collections import defaultdict, Counter
from pathlib import Path
from interior_audit import GLB, digest

SCHEMA='mesh-variation-advisory/2'
ROLES={'retail_stock','private_hero','architecture','ordinary'}
COMPONENTS={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4}
SIZES={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
LIMIT=100_000_000
MAX_TOTAL=300_000_000; MAX_ACCESSORS=10000
MAX_CONTRACT=16*1024*1024; MAX_COORDINATE=1e100

def require(c,msg):
    if not c:raise ValueError(msg)

def integer(v,label,minimum=0):
    require(type(v) is int and v>=minimum,label+' invalid')
    return v

def text(v,label,maximum=200):
    require(isinstance(v,str) and 0<len(v)<=maximum and bool(v.strip()),label+' missing/oversize')
    return v

def vector(v,label):
    require(isinstance(v,list) and len(v)==3 and all(type(x) in (float,int) and abs(x)<=MAX_COORDINATE and math.isfinite(x) for x in v),label+' invalid')
    return tuple(v)

def canonical(v):return json.dumps(v,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode('utf-8')

def strict(obj,keys,label):
    require(isinstance(obj,dict) and set(obj)==set(keys),f'{label}: required exact keys {sorted(keys)}')

def json_strict(text):
    def pairs(xs):
        d={}
        for k,v in xs:
            require(k not in d,'duplicate JSON key '+k);d[k]=v
        return d
    def invalid(v):raise ValueError('invalid JSON numeric constant '+v)
    return json.loads(text,object_pairs_hook=pairs,parse_constant=invalid)

def accessor(g,i,cache,budget):
    i=integer(i,'accessor')
    if i in cache:return cache[i]
    require(len(cache)<MAX_ACCESSORS,'global accessor count budget')
    a=g.document['accessors'][i];require('sparse' not in a and not a.get('extensions'),'unsupported sparse/extended accessor')
    v=g.document['bufferViews'][integer(a.get('bufferView'),'bufferView')];require(v.get('buffer')==0 and not v.get('extensions'),'external/compressed view')
    c=a.get('componentType');t=a.get('type');require(type(c) is int and c in COMPONENTS and isinstance(t,str) and t in SIZES,'unsupported accessor format')
    normalized=a.get('normalized',False);require(type(normalized) is bool and not (c==5126 and normalized),'invalid normalized accessor')
    size=COMPONENTS[c]*SIZES[t];stride=integer(v.get('byteStride',size),'stride',size);count=integer(a.get('count'),'count',1)
    start=integer(v.get('byteOffset',0),'offset');length=integer(v.get('byteLength'),'length',1);off=integer(a.get('byteOffset',0),'accessor offset')
    require(start+length<=g.length and off+(count-1)*stride+size<=length,'accessor outside view');require(count*size<=LIMIT and count<=10_000_000 and (stride==size or count<=1_000_000),'accessor budget exceeded')
    require((start+off)%COMPONENTS[c]==0 and stride%COMPONENTS[c]==0,'unaligned accessor');require('byteStride' not in v or 4<=stride<=252 and stride%4==0,'invalid GLB byteStride')
    budget[0]+=count*size;require(budget[0]<=MAX_TOTAL,'global accessor byte budget exceeded')
    raw=memoryview(g.binary);h=hashlib.sha256(canonical({'componentType':c,'type':t,'count':count,'normalized':normalized}))
    if stride==size:data=raw[start+off:start+off+count*size]
    else:
        data=bytearray(count*size)
        for k in range(count):data[k*size:(k+1)*size]=raw[start+off+k*stride:start+off+k*stride+size]
    h.update(data)
    if c==5126:require(all(math.isfinite(x[0]) for x in struct.iter_unpack('<f',data)),'nonfinite floating accessor')
    row={'sha256':h.hexdigest(),'component':c,'type':t,'count':count,'normalized':normalized,'data':data};cache[i]=row;return row

def mesh_hashes(g,name,cache,budget):
    require(name in g.meshes,'unknown mesh: '+name);m=g.meshes[name];require(not m.get('weights') and not m.get('extensions'),'unsupported mesh extension/weights')
    full=[];shape=[]
    for p in m['primitives']:
        require(p.get('mode',4)==4 and not p.get('extensions') and not p.get('targets'),'require static uncompressed triangles')
        attrs=p['attributes'];require('POSITION' in attrs,'POSITION required')
        rows={semantic:accessor(g,index,cache,budget) for semantic,index in attrs.items()}
        pos=rows['POSITION'];require(pos['component']==5126 and pos['type']=='VEC3' and not pos['normalized'],'POSITION must be nonnormalized F32 VEC3')
        require(all(r['count']==pos['count'] for r in rows.values()),'attribute count mismatch')
        a={semantic:r['sha256'] for semantic,r in rows.items()}
        if 'indices' in p:
            i=accessor(g,p['indices'],cache,budget);require(i['type']=='SCALAR' and i['component'] in (5121,5123,5125) and not i['normalized'] and i['count']%3==0,'invalid triangle indices')
            fmt={5121:'<B',5123:'<H',5125:'<I'}[i['component']];require(all(x[0]<pos['count'] for x in struct.iter_unpack(fmt,i['data'])),'index outside position accessor');ix=i['sha256']
        else:require(pos['count']%3==0,'non-indexed triangle count invalid');ix=None
        material=p.get('material');require(material is None or type(material) is int and 0<=material<len(g.document.get('materials',[])),'invalid material')
        mat=g.document['materials'][material] if material is not None else None
        full.append({'attrs':a,'indices':ix,'material':mat,'mode':4});shape.append({'position':a['POSITION'],'indices':ix,'mode':4})
    require(bool(full),'empty mesh')
    return {'payload_sha256':hashlib.sha256(canonical(full)).hexdigest(),'coordinate_index_sha256':hashlib.sha256(canonical(shape)).hexdigest()}
def zones_from(contract):
    zones={}
    for z in contract['zones']:
        strict(z,{'id','bounds'},'zone');key=text(z.get('id'),'zone id');require(key not in zones,'duplicate zone')
        b=z.get('bounds');require(isinstance(b,list) and len(b)==2,'zone bounds')
        lo,hi=vector(b[0],'zone min'),vector(b[1],'zone max');require(all(a<b for a,b in zip(lo,hi)),'zone bounds not positive')
        zones[key]=(lo,hi)
    require(zones,'no zones');return zones

def inside(p,b):return all(a<=v<c for v,a,c in zip(p,*b))

def category(rows):
    roles={r['role'] for r in rows};zs={r['zone'] for r in rows}
    if roles=={'retail_stock'}:return 'declared_retail_stock_reuse'
    if roles=={'architecture'}:return 'declared_architecture_reuse'
    if 'private_hero'in roles:return 'private_hero_cross_zone_review' if len(zs)>1 else 'private_hero_same_zone_review'
    return 'mixed_or_ordinary_cross_zone_review' if len(zs)>1 else 'same_zone_reuse_review'

def report(asset,contract):
    strict(contract,{'schema','asset_sha256','zones','instances'},'contract');require(contract.get('schema')==SCHEMA,'invalid schema');require(isinstance(contract.get('zones'),list) and isinstance(contract.get('instances'),list),'required zones and instances arrays')
    require(0<len(contract['instances'])<=100000,'instance budget exceeded/empty');require(0<len(contract['zones'])<=1000 and len(contract['zones'])*len(contract['instances'])<=5_000_000,'zone assignment budget exceeded')
    require(Path(asset).stat().st_size<=512*1024*1024,'GLB budget exceeded');expected=contract['asset_sha256'];require(isinstance(expected,str) and len(expected)==64 and all(x in '0123456789abcdef' for x in expected),'invalid asset_sha256');require(digest(asset)==expected,'asset SHA mismatch');g=GLB(Path(asset));require(digest(asset)==expected,'asset changed while reading')
    require(not any(g.document.get(k) for k in ('animations','skins','extensions','extensionsUsed','extensionsRequired')) and not any(any(k in n for k in ('skin','weights','extensions')) for n in g.document.get('nodes',[])),'animated/skin/extended GLB unsupported');zones=zones_from(contract);seen=set();by_payload=defaultdict(list);by_shape=defaultdict(list);cached={};acc={};budget=[0]
    for r in contract['instances']:
        strict(r,{'id','mesh','anchor','zone','role','reason'},'instance');id=text(r.get('id'),'instance id');require(id not in seen,'duplicate instance id');seen.add(id)
        mesh=text(r.get('mesh'),'mesh');pos=vector(r.get('anchor'),'anchor');role=r.get('role');require(role in ROLES,'unknown role');reason=text(r.get('reason'),'role reason',1024)
        matches=[name for name,b in zones.items() if inside(pos,b)];require(len(matches)==1,'instance anchor must match exactly one zone: '+id)
        zone=matches[0];require(r.get('zone')==zone,'declared zone mismatch: '+id)
        if mesh not in cached:cached[mesh]=mesh_hashes(g,mesh,acc,budget)
        row={'id':id,'mesh':mesh,'anchor':pos,'zone':zone,'role':role,'reason':reason}
        by_payload[cached[mesh]['payload_sha256']].append(row);by_shape[cached[mesh]['coordinate_index_sha256']].append((cached[mesh]['payload_sha256'],row))
    out=[];geometric=[]
    for h,rows in sorted(by_payload.items()):
        if len(rows)<2:continue
        members=sorted(rows,key=lambda x:x['id']);out.append({'payload_sha256':h,'instance_count':len(rows),'zone_count':len({r['zone'] for r in rows}),'category':category(rows),'members':members})
    # Same exact positions+indices but other full payloads differ. No normalization/retriangulation.
    for h,rows in sorted(by_shape.items()):
        if len({x[0] for x in rows})<=1:continue
        geometric.append({'coordinate_index_sha256':h,'payload_variants':len({x[0] for x in rows}),'members':[r for _,r in sorted(rows,key=lambda x:x[1]['id'])]})
    return {'schema':SCHEMA,'asset_sha256':expected,'accessor_bytes_hashed':budget[0],'contract_sha256':hashlib.sha256(canonical(contract)).hexdigest(),'instances':len(seen),'unique_mesh_names':len(cached),'unique_full_payloads':len(by_payload),'groups':out,'categories':dict(Counter(r['category'] for r in out)),'same_coordinates_different_payload':geometric,'scope':['Advisory only, roles and intended stock/architecture supplied by author; no intent or symmetry inferred.','Whole declared mesh templates only; duplicate baked components, near-equivalence, reordered indices, rotations/scales encoded in vertices, visible pose and runtime material changes not assessed.','Exact accessor values/metadata, primitive order and same-GLB material declarations; material/texture hashes not comparable across GLBs.','Zone assignment by anchor, not extent; omitted instances outside declared contract are not assessed. No automatic artistic verdict.']}

def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('glb',type=Path);ap.add_argument('contract',type=Path);ns=ap.parse_args(argv)
    try:
        with ns.contract.open('rb') as stream: raw=stream.read(MAX_CONTRACT+1)
        require(len(raw)<=MAX_CONTRACT,'raw contract byte budget exceeded')
        out=report(ns.glb,json_strict(raw.decode('utf-8')))
        out['contract_raw_sha256']=hashlib.sha256(raw).hexdigest()
    except (ValueError,TypeError,KeyError,IndexError,OSError,AttributeError,OverflowError,struct.error) as exc:
        print(json.dumps({'schema':SCHEMA,'error':str(exc)},ensure_ascii=False));return 2
    print(json.dumps(out,ensure_ascii=False,sort_keys=True,allow_nan=False));return 0
if __name__=='__main__':raise SystemExit(main())
