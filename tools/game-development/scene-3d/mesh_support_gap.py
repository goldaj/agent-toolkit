"""Advisory intra-mesh vertical support gaps on baked identity GLB components.
MIT License. Copyright (c) 2026 goldaj. No physical or artistic certification.
"""
from __future__ import annotations
import argparse,json,math,statistics
from pathlib import Path
from interior_audit import GLB,digest
from mesh_intersections import components,decoded

def require(ok,msg):
    if not ok:raise ValueError(msg)

def projected_height(tri,x,z,eps=1e-9):
    a,b,c=tri; ux,uz=b[0]-a[0],b[2]-a[2];vx,vz=c[0]-a[0],c[2]-a[2];det=ux*vz-uz*vx
    if abs(det)<=eps*max(1e-12,math.hypot(ux,uz)*math.hypot(vx,vz)):return None
    u=((x-a[0])*vz-(z-a[2])*vx)/det;v=(ux*(z-a[2])-uz*(x-a[0]))/det
    if min(u,v)<-eps or u+v>1+eps:return None
    return a[1]+u*(b[1]-a[1])+v*(c[1]-a[1])

def bottom_samples(triangles,bottom,band,limit):
    # Lowest surface vertices and horizontal-face centroids near the component base.
    points=set()
    for tri in triangles:
        for v in tri:
            if v[1]<=bottom+band:points.add(v)
        if max(v[1] for v in tri)<=bottom+band:points.add(tuple(sum(v[k] for v in tri)/3 for k in range(3)))
    # Deterministic evenly spread indices in lexicographic order, no random dependency.
    pts=sorted(points)
    if len(pts)>limit:pts=[pts[round(i*(len(pts)-1)/(limit-1))] for i in range(limit)]
    return pts

def audit_mesh(triangles,*,weld=1e-5,min_gap=.005,max_gap=.08,base_band=.002,min_extent=.035,max_samples=24,min_coverage=.5):
    require(all(type(x) in (float,int) and math.isfinite(x) and x>0 for x in (weld,min_gap,max_gap,base_band,min_extent,min_coverage)) and min_gap<max_gap and min_coverage<=1 and type(max_samples) is int and max_samples>=3,'invalid gap parameters')
    groups=components(triangles,weld)
    findings=[]; tested=0; observed=0
    for idx,(box,ts) in enumerate(groups):
        lo,hi=box;y=lo[1]
        if min(hi[0]-lo[0],hi[2]-lo[2])<min_extent or hi[1]-lo[1]<min_extent:continue
        pts=bottom_samples(ts,y,base_band,max_samples)
        if len(pts)<3:continue
        # Broad phase: components with projected overlap and y interval around base.
        neighbors=[]
        for j,(b,other) in enumerate(groups):
            if idx==j:continue
            l,h=b
            if h[1]<y-max_gap or l[1]>y+base_band or any(h[k]<lo[k] or l[k]>hi[k] for k in (0,2)):continue
            # Only triangles with projected bbox overlap and height possibly below base.
            for tri in other:
                if max(v[1] for v in tri)<y-max_gap or min(v[1] for v in tri)>y+base_band:continue
                if any(max(v[k] for v in tri)<lo[k] or min(v[k] for v in tri)>hi[k] for k in (0,2)):continue
                neighbors.append((j,tri))
        tested+=1
        if not neighbors:continue
        hits=[]; ids=set()
        for x,py,z in pts:
            best=None
            for j,tri in neighbors:
                h=projected_height(tri,x,z)
                if h is None or h>py+base_band or h<py-max_gap:continue
                distance=py-h
                if best is None or distance<best[0]:best=(distance,j)
            if best is not None:hits.append(best[0]);ids.add(best[1])
        if len(hits)/len(pts)<min_coverage:continue
        observed+=1
        # One genuine near-contact is enough to suppress a generic floating warning.
        if min(hits)<=min_gap:continue
        findings.append({'component':idx,'bounds':[list(lo),list(hi)],'triangles':len(ts),'sample_count':len(pts),'hit_count':len(hits),'coverage':len(hits)/len(pts),'minimum_gap':min(hits),'median_gap':statistics.median(hits),'maximum_gap':max(hits),'nearby_component_indices':sorted(ids),'nearby_component_bounds':[{"component":j,"bounds":[list(groups[j][0][0]),list(groups[j][0][1])]} for j in sorted(ids)]})
    return {'components':len(groups),'components_tested':tested,'components_with_underlying_samples':observed,'near_gap_warnings':findings}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('glb',type=Path);p.add_argument('--mesh',action='append',required=True);p.add_argument('--out',type=Path);p.add_argument('--weld',type=float,default=1e-5);p.add_argument('--min-gap',type=float,default=.005);p.add_argument('--max-gap',type=float,default=.08);p.add_argument('--base-band',type=float,default=.002);p.add_argument('--min-extent',type=float,default=.035);p.add_argument('--max-samples',type=int,default=24);p.add_argument('--min-coverage',type=float,default=.5);a=p.parse_args()
    try:
        require(len(a.mesh)==len(set(a.mesh)),'duplicate mesh');g=GLB(a.glb);kw={k:getattr(a,k) for k in ('weld','min_gap','max_gap','base_band','min_extent','max_samples','min_coverage')};result={'schema':'mesh-support-gap/1','glb_sha256':digest(a.glb),'parameters':kw,'meshes':{m:audit_mesh(decoded(g,m),**kw) for m in sorted(a.mesh)},'limitation':'Baked local GLB geometry Y-up; per connected component, same mesh only; samples are not a physical support proof, intentional suspension/joints and component seams may trigger warnings, gaps outside range or unsampled contacts may be missed. Never approves/rejects art or collision.'};s=json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
        if a.out:
            with a.out.open('x',encoding='utf-8',newline='\n') as f:f.write(s)
        print(s,end='');return 0
    except (OSError,ValueError,TypeError,KeyError,IndexError) as e:print(e);return 2
if __name__=='__main__':raise SystemExit(main())
