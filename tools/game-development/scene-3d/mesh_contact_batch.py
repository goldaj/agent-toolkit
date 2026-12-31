"""Advisory batch of explicitly selected projected contact and top-clearance pairs.
MIT License. Copyright (c) 2026 goldaj.
No contact simulation, automated quality verdict or asset modification.
"""
import argparse, hashlib, json, math, re, struct, sys
from pathlib import Path
import mesh_projected_clearance as a
import mesh_region_topography_pinned as t
SCHEMA='mesh-contact-batch/2'
DEPS=('mesh_projected_clearance.py','mesh_intersections.py','interior_audit.py','scene_assets.py','mesh_region_topography_pinned.py','mesh_support_gap.py')
def hashes():
    paths={n:Path(__file__).with_name(n).resolve() for n in DEPS}
    for n,path in paths.items():
        module=sys.modules.get(path.stem)
        a.require(module is not None and Path(module.__file__).resolve()==path,'loaded dependency path mismatch: '+n)
    return {n:a.digest(path) for n,path in paths.items()}
def case_contract(c,h):
    return dict(schema=a.SCHEMA,asset_sha256=h,axes='Y-up/XZ',units='m',
        lower=c['lower'],upper=c['upper'],roi_xz=c['roi_xz'],
        minimum_clearance_m=c['band_m'][0],height_tolerance_m=c['tolerance_m'])
def validate(c):
    a.strict(c,('schema','asset_sha256','toolkit_source_sha256','pairs'),'batch')
    a.require(c['schema']==SCHEMA,'schema mismatch')
    a.require(type(c['toolkit_source_sha256']) is dict and c['toolkit_source_sha256']==hashes(),'toolkit source fingerprint mismatch')
    ps=c['pairs'];a.require(type(ps) is list and 0<len(ps)<=32,'invalid pair count')
    seen=set();samples=0;names=set()
    for p in ps:
        a.strict(p,('id','relation','intent','lower','upper','roi_xz','band_m','tolerance_m','grid'),'pair')
        i=p['id'];a.require(type(i)is str and 0<len(i.strip())<=200 and i not in seen,'invalid or duplicate pair id');seen.add(i)
        a.require(type(p['intent'])is str and 0<len(p['intent'].strip())<=500,'explicit intent required')
        b=p['band_m'];a.require(type(b)is list and len(b)==2 and a.number(b[0],100.) and (b[1] is None or a.number(b[1],100.) and b[1]>=b[0]),'invalid band')
        q=case_contract(p,c['asset_sha256']);a.validate(q)
        mode=p['relation'];a.require(mode in ('underside_contact','visible_top_clearance'),'invalid relationship')
        a.require((mode=='underside_contact' and p['upper']['facing']=='down' and b[1] is not None) or (mode=='visible_top_clearance' and p['upper']['facing']=='up'),'relationship/facing mismatch')
        g=p['grid'];a.require(type(g)is list and len(g)==2 and all(type(x)is int and 3<=x<=65 for x in g),'invalid grid')
        samples+=g[0]*g[1];a.require(samples<=65536,'sample budget exceeded')
        names.update((p['lower']['mesh'],p['upper']['mesh']))
    return names
def selected_coverage(tris,facing,roi,grid,budget):
    (x,z),(X,Z)=roi
    rows,_=a.prepare(tris,facing,[(x,z),(X,z),(X,Z),(x,Z)])
    chosen=[tris[r[0]] for _,r in rows]
    if not chosen:return [[None]*grid[0] for _ in range(grid[1])]
    ys=[v[1] for tri in chosen for v in tri]
    return t.probe(chosen,[[x,min(ys)-.001,z],[X,max(ys)+.001,Z]],grid,budget)['height_grid']
def analyze(glb,c):
    names=validate(c);p=Path(glb);a.require(p.stat().st_size<=a.MAX_GLB,'GLB byte budget exceeded')
    h=a.digest(p);a.require(h==c['asset_sha256'],'asset digest mismatch');sources=hashes();g=a.GLB(p)
    a.require(not any(g.document.get(k) for k in ('skins','animations','extensions','extensionsUsed','extensionsRequired')),'unsupported extended or animated GLB')
    a.require(all(sum(m.get('name')==n for m in g.document['meshes'])==1 for n in names),'mesh names must be unique')
    counts={n:a.declared(g,n) for n in sorted(names)}
    a.require(sum(v[0] for v in counts.values())<=a.MAX_TRIANGLES and sum(v[1] for v in counts.values())<=a.MAX_POSITIONS,'batch geometry budget exceeded')
    groups={}
    for n in counts:
        tris=a.decoded(g,n)
        a.require(len(tris)==counts[n][0] and all(len(tri)==3 and all(len(v)==3 and all(a.number(x) for x in v) for v in tri)for tri in tris),'bad decoded geometry')
        groups[n]=a.components(tris,a.WELD)
    results=[];work=0;budget={'triangle_scans':0,'probe_checks':0}
    for pair in c['pairs']:
        q=case_contract(pair,h); surfaces=[]
        for k in ('lower','upper'):
            d=q[k];cs=groups[d['mesh']];a.require(d['component']<len(cs),'component out of range');surfaces.append(cs[d['component']][1])
        r=a.compare(*surfaces,q);work+=r['projected_candidate_pairs'];a.require(work<=a.MAX_PAIRS,'batch candidate-pair budget exceeded')
        grids=[selected_coverage(s,q[k]['facing'],q['roi_xz'],pair['grid'],budget) for s,k in zip(surfaces,('lower','upper'))]
        L,U,C=0,0,0
        for lr,ur in zip(*grids):
            for l,u in zip(lr,ur):
                L+=l is not None;U+=u is not None;C+=l is not None and u is not None
        total=pair['grid'][0]*pair['grid'][1];obs=[];lo,hi=pair['band_m'];eps=q['height_tolerance_m']
        if r['no_positive_area_overlap']:obs.append('no_positive_area_assessment')
        else:
            if r['minimum_witness']['clearance_m']<lo-eps:obs.append('below_declared_band')
            if hi is not None and r['maximum_witness']['clearance_m']>hi+eps:obs.append('above_declared_band')
            if not obs:obs.append('no_outside_band_witness_on_analytic_overlap')
        if C<total:obs.append('sampled_joint_coverage_incomplete')
        results.append({'id':pair['id'],'relation':pair['relation'],'intent':pair['intent'],'contract':q,'band_m':pair['band_m'],'analytic':r,
                        'coverage':{'grid':pair['grid'],'total_samples':total,'lower_hits':L,'upper_hits':U,'joint_hits':C},
                        'observations':obs})
    a.require(p.stat().st_size<=a.MAX_GLB and a.digest(p)==h and hashes()==sources,'source changed during analysis')
    return {'schema':SCHEMA,'asset_sha256':h,'toolkit_source_sha256':sources,'canonical_contract_sha256':a.canonical_hash(c),
            'results':results,'work':{'candidate_pairs':work,**budget},'advisory_only':True,
            'scope':'Explicit selected local identity components and face windings. Analytic positive-area pair extrema; pair-area sums are not union. Grid-center joint occupancy is sampled, not continuous coverage. No overlap is no assessment. No collision, physical contact, stability, rendering, art, native or automatic approval claim.'}
def main(argv=None):
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('glb',type=Path);cli.add_argument('contract',type=Path);cli.add_argument('--out',type=Path,required=True);p=cli.parse_args(argv)
    try:
        a.require(p.contract.stat().st_size<=a.MAX_CONTRACT,'contract byte budget exceeded')
        with p.contract.open('rb') as f:raw=f.read(a.MAX_CONTRACT+1)
        a.require(len(raw)<=a.MAX_CONTRACT,'contract byte budget exceeded')
        c=json.loads(raw.decode('utf8'),object_pairs_hook=a.unique_object,parse_constant=lambda v:(_ for _ in ()).throw(ValueError('nonfinite JSON')))
        r=analyze(p.glb,c)
        with p.contract.open('rb') as f:current=f.read(a.MAX_CONTRACT+1)
        a.require(current==raw,'contract changed')
        r['raw_contract_sha256']=hashlib.sha256(raw).hexdigest()
        data=json.dumps(r,allow_nan=False,indent=2,ensure_ascii=False)+'\n'
        with p.out.open('x',encoding='utf8',newline='\n')as f:f.write(data)
        return 0
    except (OSError,ValueError,TypeError,KeyError,IndexError,OverflowError,struct.error)as e:print(e);return 2
if __name__=='__main__':raise SystemExit(main())
