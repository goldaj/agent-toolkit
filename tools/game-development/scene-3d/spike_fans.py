"""Advisory narrow-fan geometry diagnostic for static GLB meshes.

MIT License. Copyright (c) 2026 goldaj. No art or collision certification.
"""
import math,json,argparse,pathlib,statistics,collections,sys
from mesh_intersections import GLB, decoded
from interior_audit import digest
DEFAULTS=dict(weld=1e-5,min_faces=4,min_length=.18,diameter_ratio=4.0,max_axial_ratio=.30)

def thresholds(values):
    out=dict(DEFAULTS);out.update(values)
    if set(out)!=set(DEFAULTS):raise ValueError("unknown threshold")
    for key in ("weld","min_length","diameter_ratio","max_axial_ratio"):
        v=out[key]
        if isinstance(v,bool) or not isinstance(v,(float,int)) or not math.isfinite(v) or v<=0:raise ValueError("invalid threshold "+key)
    if isinstance(out["min_faces"],bool) or not isinstance(out["min_faces"],int) or out["min_faces"]<3:raise ValueError("min_faces must be >=3")
    if out["diameter_ratio"]<=1 or out["max_axial_ratio"]>1:raise ValueError("invalid fan ratio")
    return out
def suspicious_fans(triangles,*,weld=1e-5,min_faces=4,min_length=.18,diameter_ratio=4.0,max_axial_ratio=.30):
    """Weld per mesh; cluster incident face neighbours. A long cylinder or rail
    has nearby adjacent vertices and is normally not a fan. Cone decorations may
    still trigger. Thresholds m in asset units; reject zero-diameter neighbours."""
    thresholds(dict(weld=weld,min_faces=min_faces,min_length=min_length,diameter_ratio=diameter_ratio,max_axial_ratio=max_axial_ratio))
    adj=collections.defaultdict(set);faces=collections.Counter()
    coords={};seen=set()
    for triangle in triangles:
        if len(triangle)!=3 or any(len(p)!=3 or not all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) for v in p) for p in triangle):raise ValueError("finite xyz triangles required")
        triangle=tuple(tuple(p) for p in triangle)
        row=tuple(tuple(round(v/weld) for v in x) for x in triangle)
        if len(set(row))!=3:continue
        for key,p in zip(row,triangle):coords[key]=min(coords.get(key,p),p)
        face=tuple(sorted(row))
        if face in seen:continue
        seen.add(face)
        for i,k in enumerate(row):
            adj[k].add(row[(i+1)%3]);adj[k].add(row[(i+2)%3]);faces[k]+=1
    findings=[]
    for k,neighbours in adj.items():
        if faces[k]<min_faces or len(neighbours)<min_faces:continue
        a=coords[k];pts=[coords[n] for n in sorted(neighbours)]
        lengths=[math.dist(a,p) for p in pts];minimum=min(lengths)
        if minimum<min_length:continue
        # Early conservative diagonal extent; exact pairwise if it is a candidate.
        dx=[max(p[i] for p in pts)-min(p[i] for p in pts) for i in range(3)]
        diag=math.sqrt(sum(v*v for v in dx))
        if diag and minimum/diag < diameter_ratio/math.sqrt(3):continue
        diameter=max(math.dist(p,q) for j,p in enumerate(pts) for q in pts[j+1:])
        if diameter<=2*weld or minimum/diameter<diameter_ratio:continue
        c=tuple(statistics.fmean(p[i] for p in pts) for i in range(3))
        height=math.dist(a,c)
        if height<=weld:continue
        axis=tuple((a[i]-c[i])/height for i in range(3))
        projection=[sum((p[i]-c[i])*axis[i] for i in range(3)) for p in pts]
        axial=max(projection)-min(projection)
        if axial/diameter>max_axial_ratio:continue
        findings.append(dict(apex=[round(x,6) for x in a],base_center=[round(x,6) for x in c],min_edge=round(minimum,6),height=round(height,6),base_diameter=round(diameter,6),ratio=round(minimum/diameter,4),axial_ratio=round(axial/diameter,4),faces=faces[k],neighbours=len(pts)))
    return sorted(findings,key=lambda x:(-x['ratio'],-x['height'],x['apex']))
def audit(path,meshes=None,**kw):
    g=GLB(path);cfg=thresholds(kw)
    selected=sorted(g.meshes) if meshes is None else list(meshes)
    if not selected or len(set(selected))!=len(selected) or any(n not in g.meshes for n in selected):raise ValueError('unknown, empty or repeated mesh selection')
    out={}
    for n in sorted(selected):
        hits=suspicious_fans(decoded(g,n),**cfg)
        if hits:out[n]=hits
    return {'schema':'mesh-spike-fan-advisory/1','sha256':digest(path),'scope':'Local baked mesh geometry, single identity-transformed root occurrence required; no artistic verdict','meshes':sorted(selected),'thresholds':cfg,'mesh_hits':out,'count':sum(map(len,out.values()))}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('glb',type=pathlib.Path);p.add_argument('--mesh',action='append',help='exact mesh name, repeat for selection; default all');p.add_argument('--out',type=pathlib.Path)
    for k,v in DEFAULTS.items():p.add_argument('--'+k.replace('_','-'),type=type(v),default=v)
    a=p.parse_args()
    try:
        d=audit(a.glb,a.mesh,**{k:getattr(a,k) for k in DEFAULTS});s=json.dumps(d,indent=2,ensure_ascii=False)+'\n'
        if a.out:
            with a.out.open('x',encoding='utf-8',newline='\n') as f:f.write(s)
        print(s,end='');return 0
    except (ValueError,OSError) as exc:print(str(exc),file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
