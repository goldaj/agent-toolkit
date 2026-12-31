# MIT License. Copyright (c) 2026 goldaj.
"""Advisory intra-mesh positive-area overlap on axis-aligned nearly identical planes.
No native renderer, z-fight proof, collision or automatic art verdict. Only
axis-aligned triangles in baked local coordinates, not arbitrary orientations.
"""
from __future__ import annotations
from collections import defaultdict
import json,math,argparse,hashlib
from pathlib import Path

def area(p):return .5*sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1]))
def _or(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def overlap_area(p,q):
    """Clip convex triangle p to CCW triangle q, with zero-area edge contacts."""
    q=list(q);p=list(p)
    if area(q)<0:q.reverse()
    for a,b in zip(q,q[1:]+q[:1]):
        if not p:return 0.
        pts=[];prev=p[-1];pv=_or(a,b,prev)
        for cur in p:
            cv=_or(a,b,cur)
            if (pv>=0)!=(cv>=0):
                # Orientation affine along segment; crossing is well-defined.
                t=pv/(pv-cv);pts.append((prev[0]+(cur[0]-prev[0])*t,prev[1]+(cur[1]-prev[1])*t))
            if cv>=0:pts.append(cur)
            prev,pv=cur,cv
        p=pts
    return abs(area(p)) if len(p)>=3 else 0.

def probe(tris,*,plane_eps=1e-6,min_area=1e-6,max_pairs=2000000,max_plane_pairs=5000000):
    if not (math.isfinite(plane_eps) and 1e-9<=plane_eps<=.003 and math.isfinite(min_area) and min_area>0 and type(max_pairs)==int and max_pairs>0 and type(max_plane_pairs)==int and max_plane_pairs>0):raise ValueError('bad diagnostic parameters')
    bins=defaultdict(list);entries=[];deg=0;axis_tri=0;tests=0;scans=0;hits=[]
    for i,tri in enumerate(tris):
        if len(tri)!=3 or any(len(p)!=3 or not all(math.isfinite(x) for x in p) for p in tri):raise ValueError('invalid triangle')
        width=[max(p[k] for p in tri)-min(p[k] for p in tri) for k in range(3)]
        axes=[k for k in range(3) if width[k]<=plane_eps]
        if not axes:continue
        k=min(axes,key=lambda j:width[j]);other=[j for j in range(3) if j!=k];p=[(v[other[0]],v[other[1]]) for v in tri];a=area(p)
        if abs(a)<min_area:deg+=1;continue
        axis_tri+=1;z=sum(v[k] for v in tri)/3;bucket=math.floor(z/plane_eps)
        box=(min(x for x,y in p),min(y for x,y in p),max(x for x,y in p),max(y for x,y in p))
        for off in (-1,0,1):
            for idx in bins[(k,bucket+off)]:
                scans+=1
                if scans>max_plane_pairs:raise ValueError('plane pair scan budget exhausted; restrict mesh')
                ii,z2,q,bbox,sgn=entries[idx]
                if abs(z-z2)>plane_eps or box[2]<=bbox[0] or bbox[2]<=box[0] or box[3]<=bbox[1] or bbox[3]<=box[1]:continue
                tests+=1
                if tests>max_pairs:raise ValueError('pair budget exhausted; restrict mesh or use broader threshold')
                overlap=overlap_area(p,q)
                if overlap>=min_area:hits.append({'a':ii,'b':i,'axis':'XYZ'[k],'plane':(z+z2)/2,'area_m2':overlap,'same_facing':(a>0)==sgn,'a_bbox_2d':bbox,'b_bbox_2d':box})
        bins[(k,bucket)].append(len(entries));entries.append((i,z,p,box,a>0))
    return {'axis_triangles':axis_tri,'tiny_projected_triangles_skipped':deg,'plane_pairs_scanned':scans,'aabb_positive_pairs':tests,'warning_count':len(hits),'positive_area_sum_m2_nonunion':sum(h['area_m2'] for h in hits),'warnings':hits,'limitation':'Axis-aligned triangle pairs only. Plane tolerance and projected area not true 3D coincidence. Sum counts each pair, not union. Intentional joins and hidden overlaps may be flagged. No renderer or QA.'}

def main():
    from mesh_intersections import decoded
    from interior_audit import GLB
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('glb',type=Path);p.add_argument('--mesh',action='append',required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--plane-eps',type=float,default=1e-6);p.add_argument('--min-area',type=float,default=1e-6);p.add_argument('--max-pairs',type=int,default=2000000);p.add_argument('--max-plane-pairs',type=int,default=5000000);a=p.parse_args();
    if len(set(a.mesh))!=len(a.mesh) or any(not n.strip() for n in a.mesh):p.error('unique nonempty mesh names required')
    g=GLB(a.glb);r={'schema':'coplanar-axis-probe/1','glb_sha256':hashlib.sha256(a.glb.read_bytes()).hexdigest(),'parameters':{'plane_eps':a.plane_eps,'min_area':a.min_area,'max_pairs':a.max_pairs,'max_plane_pairs':a.max_plane_pairs},'meshes':{n:probe(decoded(g,n),plane_eps=a.plane_eps,min_area=a.min_area,max_pairs=a.max_pairs,max_plane_pairs=a.max_plane_pairs) for n in a.mesh}};a.out.open('x',encoding='utf8',newline='\n').write(json.dumps(r,indent=2)+'\n');print({n:(v['warning_count'],v['positive_area_sum_m2_nonunion']) for n,v in r['meshes'].items()})
if __name__=='__main__':main()
