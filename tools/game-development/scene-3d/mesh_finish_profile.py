"""Compact advisory surface/attribute/material profile for selected local GLB meshes.

MIT License. Copyright (c) 2026 goldaj. No visual or physical certification.
"""
from __future__ import annotations
import argparse,json,math,statistics,struct,sys
from collections import Counter
from pathlib import Path
from interior_audit import GLB,digest
from mesh_intersections import sub,cross
SCHEMA='mesh-finish-profile/1'
def require(ok,msg):
    if not ok:raise ValueError(msg)

def accessor_info(g,i):
    a=g.document['accessors'];require(type(i) is int and 0<=i<len(a),'bad accessor index');return a[i]

def attr(g,i,components):
    a=accessor_info(g,i);require(a['type']=='VEC'+str(components),'unexpected attribute type')
    # Normalized integers (legal for UVs) and sparse data are explicitly not evaluated.
    if a.get('sparse') or a.get('normalized') or a.get('componentType')!=5126:return None
    views=g.document['bufferViews'];vi=a['bufferView'];require(type(vi) is int and 0<=vi<len(views),'bad attribute view');v=views[vi]
    if v.get('buffer')!=0 or v.get('extensions'):return None
    f=struct.Struct('<'+('f'*components));start=v.get('byteOffset',0);offset=a.get('byteOffset',0);stride=v.get('byteStride',f.size);count=a['count'];length=v['byteLength']
    require(all(type(x) is int and x>=0 for x in (start,offset,stride,count,length)) and count>0 and stride>=f.size and start+length<=g.length and offset+(count-1)*stride+f.size<=length,'attribute outside embedded buffer')
    rows=[f.unpack_from(g.binary,start+offset+j*stride) for j in range(count)];require(all(math.isfinite(x) for row in rows for x in row),'nonfinite attribute');return rows

def color_attr(g,i):
    """Decode the legal tightly packed or strided glTF COLOR_n formats. Never infer texture or hue quality."""
    a=accessor_info(g,i);require(a['type'] in ('VEC3','VEC4'),'unexpected color attribute type')
    components=int(a['type'][-1]);ctype=a.get('componentType');norm=a.get('normalized',False)
    if a.get('sparse'):return None,None
    formats={5121:('B',255,'normalized_uint8_decoded'),5123:('H',65535,'normalized_uint16_decoded'),5126:('f',1,'float32_decoded')}
    require(ctype in formats and (norm is True if ctype in (5121,5123) else norm is False),'invalid COLOR component/normalization')
    fmt,den,label=formats[ctype];views=g.document['bufferViews'];vi=a['bufferView'];require(type(vi) is int and 0<=vi<len(views),'bad color view');v=views[vi]
    if v.get('buffer')!=0 or v.get('extensions'):return None,None
    f=struct.Struct('<'+fmt*components);start=v.get('byteOffset',0);offset=a.get('byteOffset',0);stride=v.get('byteStride',f.size);count=a['count'];length=v['byteLength']
    require(all(type(x) is int and x>=0 for x in (start,offset,stride,count,length)) and count>0 and stride>=f.size and start+length<=g.length and offset+(count-1)*stride+f.size<=length,'color outside embedded buffer')
    require(stride%struct.calcsize('<'+fmt)==0 and (start+offset)%struct.calcsize('<'+fmt)==0,'unaligned color storage')
    raw=[f.unpack_from(g.binary,start+offset+j*stride) for j in range(count)];require(all(math.isfinite(x) for row in raw for x in row),'nonfinite color attribute')
    return [tuple(x/den for x in q) for q in raw],label

def texture_info(doc,slot):
    if slot is None:return None
    textures=doc.get('textures',[]);i=slot.get('index');require(type(i) is int and 0<=i<len(textures),'invalid texture reference')
    return {'index':i,'texcoord':slot.get('texCoord',0),'transform_declared':'KHR_texture_transform' in slot.get('extensions',{}),'scale':slot.get('scale'),'strength':slot.get('strength')}
def material(doc,idx):
    mats=doc.get('materials',[])
    if idx is not None:require(type(idx) is int and 0<=idx<len(mats),'bad material index')
    m=mats[idx] if idx is not None else {};p=m.get('pbrMetallicRoughness',{})
    def factor(k,d):
        x=p.get(k,d);require(type(x) in (float,int) and math.isfinite(x) and 0<=x<=1,'invalid PBR factor '+k);return x
    return {'index':idx,'name':m.get('name'),'metallic_factor':factor('metallicFactor',1),'roughness_factor':factor('roughnessFactor',1),'base_color_factor':p.get('baseColorFactor',[1,1,1,1]),'alpha_mode':m.get('alphaMode','OPAQUE'),'double_sided':m.get('doubleSided',False),'unlit':'KHR_materials_unlit' in m.get('extensions',{}),'texture_slots':{k:texture_info(doc,x) for k,x in [('base_color',p.get('baseColorTexture')),('metallic_roughness',p.get('metallicRoughnessTexture')),('normal',m.get('normalTexture')),('occlusion',m.get('occlusionTexture')),('emissive',m.get('emissiveTexture'))]},'explicit_metallic': 'metallicFactor' in p,'explicit_roughness':'roughnessFactor' in p}
def quantiles(vals):
    if not vals:return None
    vals=sorted(vals);n=len(vals)
    return {'min':vals[0],'p05':vals[round((n-1)*.05)],'median':statistics.median(vals),'p95':vals[round((n-1)*.95)],'max':vals[-1]}
def area(p,q,r):return .5*math.hypot(*cross(sub(q,p),sub(r,p)))
def uv_area(p,q,r):return .5*abs((q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]))

def primitive(g,p,eps,layer_uv=None):
    require(p.get('mode',4)==4 and not p.get('extensions') and not p.get('targets'),'only static uncompressed triangles')
    attributes=p['attributes'];positions=g.accessor(attributes['POSITION'],True);require(all(math.isfinite(x) for v in positions for x in v),'nonfinite position')
    idx=[v[0] for v in g.accessor(p['indices'],False)] if 'indices' in p else list(range(len(positions)))
    require(idx and len(idx)%3==0 and all(0<=i<len(positions) for i in idx),'bad triangle indices')
    points=[positions[i] for i in idx];dimension=[max(v[j] for v in points)-min(v[j] for v in points) for j in range(3)];extent=max(dimension)
    tri=[idx[k:k+3] for k in range(0,len(idx),3)];areas=[area(*(positions[i] for i in t)) for t in tri];zero=sum(x==0 for x in areas)
    report={'triangles':len(tri),'position_vertices':len(positions),'local_dimensions':dimension,'surface_area':math.fsum(areas),'zero_area_triangles':zero,'small_area_triangles':sum(0<x<=eps*extent*extent for x in areas),'relative_area_threshold':eps,'triangle_area':quantiles(areas),'attributes':{},'material':material(g.document,p.get('material'))}
    for name,i in sorted(attributes.items()):
        a=accessor_info(g,i);require(a['count']==len(positions),'attribute vertex count mismatch '+name)
        info={'component_type':a['componentType'],'type':a['type'],'count':a['count'],'normalized':a.get('normalized',False),'value_diagnostic':'not_evaluated'}
        if name in ('NORMAL','TANGENT'):
            vals=attr(g,i,3 if name=='NORMAL' else 4)
            if vals is not None:
                lengths=[math.hypot(*v[:3]) for v in vals];info.update(value_diagnostic='float32_decoded',zero_vectors=sum(x==0 for x in lengths),nonunit_vectors=sum(abs(x-1)>.01 for x in lengths),vector_length=quantiles(lengths))
        if name.startswith('COLOR_'):
            vals,label=color_attr(g,i)
            if vals is not None:
                channels={}
                for axis,channel in enumerate(('r','g','b','a')[:len(vals[0])]):
                    samples=[v[axis] for v in vals];channels[channel]={'range':quantiles(samples), 'distinct_values':len(set(samples)), 'outside_unit_interval':sum(not 0<=v<=1 for v in samples)}
                info.update(value_diagnostic=label,color_channels=channels)
        if name.startswith('TEXCOORD_'):
            vals=attr(g,i,2)
            if vals is not None:
                ua=[uv_area(*(vals[i] for i in t)) for t in tri];ratios=[math.sqrt(y/x) for x,y in zip(areas,ua) if x>0 and y>0]
                info.update(value_diagnostic='float32_decoded',zero_uv_triangles=sum(x==0 and a>0 for x,a in zip(ua,areas)),linear_uv_per_local_unit=quantiles(ratios))
                if name==layer_uv:
                    layers=Counter();mixed=noninteger=0
                    for t in tri:
                        x=[vals[i][0] for i in t];codes=[round(v) for v in x]
                        if any(abs(v-k)>1e-4 for v,k in zip(x,codes)):noninteger+=1
                        elif len(set(codes))!=1:mixed+=1
                        else:layers[str(codes[0])]+=1
                    info['explicit_integer_layer_x']={'triangles_by_layer':dict(sorted(layers.items())), 'mixed_triangles':mixed,'noninteger_triangles':noninteger}
        report['attributes'][name]=info
    # Report missing texture UV sets, not a visual verdict (extensions can alter interpretation).
    report['texture_uv_sets_declared']={k:('TEXCOORD_'+str(v['texcoord']) in attributes) for k,v in report['material']['texture_slots'].items() if v is not None}
    return report

def audit(g,meshes=None,relative_area=1e-10,layer_uv=None):
    require(type(relative_area) in (float,int) and math.isfinite(relative_area) and relative_area>=0,'invalid relative threshold')
    require(layer_uv is None or (isinstance(layer_uv,str) and layer_uv.startswith('TEXCOORD_') and layer_uv[9:].isdigit()),'layer channel must be an explicit TEXCOORD_n')
    names=sorted(g.meshes) if meshes is None else list(meshes);require(names and len(set(names))==len(names) and all(n in g.meshes for n in names),'bad mesh selection')
    return {n:[primitive(g,p,relative_area,layer_uv) for p in g.meshes[n]['primitives']] for n in sorted(names)}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('glb',type=Path);p.add_argument('--mesh',action='append',help='exact selected mesh name; repeat, default all');p.add_argument('--relative-area',type=float,default=1e-10);p.add_argument('--out',type=Path);p.add_argument('--layer-uv',help='optional declared integer x material layer encoded in TEXCOORD_n; no semantics assumed');a=p.parse_args()
    try:
        result={'schema':SCHEMA,'glb_sha256':digest(a.glb),'meshes':audit(GLB(a.glb),a.mesh,a.relative_area,a.layer_uv),'limitation':'Local geometry only; no transform, material texture sampling, lighting, bevel or artistic certification'};s=json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
        if a.out:
            with a.out.open('x',encoding='utf-8',newline='\n') as f:f.write(s)
        print(s,end='');return 0
    except (OSError,ValueError,TypeError,KeyError,IndexError) as e:print(e,file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
