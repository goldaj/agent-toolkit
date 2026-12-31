"""Deterministic floor/room sparsity and authored wall occupancy diagnostic.
MIT License. Copyright (c) 2026 goldaj. No visual or navigation verdict.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path


def finite_number(x):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ValueError("expected finite numeric coordinate")
    return float(x)


def rectangle(values):
    if len(values) != 4:
        raise ValueError("rectangle needs [xmin,zmin,xmax,zmax]")
    x,z,u,v = map(finite_number, values)
    if x >= u or z >= v:
        raise ValueError("rectangle must have positive extent")
    return x,z,u,v


def distance(x,z,b):
    return math.hypot(max(b[0]-x,0,x-b[2]), max(b[1]-z,0,z-b[3]))


def quantile(values,q):
    return sorted(values)[math.ceil(q*len(values))-1] if values else None


def rounded(x):
    return round(x,6) if x is not None else None


def merge(intervals):
    result=[]
    for lo,hi in sorted(intervals):
        if hi <= lo:
            continue
        if result and lo <= result[-1][1]:
            result[-1]=(result[-1][0],max(result[-1][1],hi))
        else:
            result.append((lo,hi))
    return result


def wall_metrics(wall, objects, radius):
    ax,az,bx,bz=map(finite_number,wall["segment"])
    if ax == bx and az != bz:
        axis,constant,lo,hi=1,ax,min(az,bz),max(az,bz)
    elif az == bz and ax != bx:
        axis,constant,lo,hi=0,az,min(ax,bx),max(ax,bx)
    else:
        raise ValueError("wall must be nonempty and axis aligned")
    # Proximity orthogonal to the line; then clip horizontal projections.
    groups={"furniture":[],"wall-decor":[],"opening":[]}
    normal=1-axis
    for role,rect in objects:
        if max(rect[normal]-constant,0,constant-rect[normal+2]) <= radius:
            begin=max(lo,rect[axis]);end=min(hi,rect[axis+2])
            if end>begin: groups[role].append((begin,end))
    covered=merge(sum(groups.values(),[]))
    cursor=lo;gaps=[]
    for u,v in covered:
        if u>cursor:gaps.append(u-cursor)
        cursor=max(cursor,v)
    if cursor<hi:gaps.append(hi-cursor)
    return {"id":wall["id"],"length":rounded(hi-lo),
            "coverage_fraction":rounded(sum(v-u for u,v in covered)/(hi-lo)),
            "furniture_fraction":rounded(sum(v-u for u,v in merge(groups["furniture"]))/(hi-lo)),
            "wall_decor_fraction":rounded(sum(v-u for u,v in merge(groups["wall-decor"]))/(hi-lo)),
            "opening_fraction":rounded(sum(v-u for u,v in merge(groups["opening"]))/(hi-lo)),
            "longest_uncovered_run":rounded(max(gaps,default=0))}


def inspect(contract):
    if contract.get("schema")!="composition-diagnostic/1":
        raise ValueError("unsupported schema")
    step=finite_number(contract["grid_step"])
    far=finite_number(contract["far_distance"])
    radius=finite_number(contract["wall_near"])
    limit=contract.get("max_grid_samples",200000)
    if not isinstance(limit,int) or isinstance(limit,bool) or limit<1 or step<=0 or far<=0 or radius<0:
        raise ValueError("invalid sampling parameters")
    max_far=contract.get("warn_far_fraction")
    max_gap=contract.get("warn_wall_run")
    if max_far is not None and not 0<=finite_number(max_far)<=1:
        raise ValueError("invalid fractional threshold")
    if max_gap is not None and finite_number(max_gap)<0:
        raise ValueError("invalid wall run threshold")
    reports=[];warnings=[];level_ids=set();sample_total=0
    for level in contract["levels"]:
        lid=level["id"]
        if not isinstance(lid,str) or not lid or lid in level_ids: raise ValueError("duplicate or invalid level id")
        level_ids.add(lid)
        objects=[]
        for o in level["objects"]:
            if o["role"] not in ("furniture","wall-decor","opening"): raise ValueError("invalid object role")
            objects.append((o["role"],rectangle(o["bounds"])))
        furniture=[b for role,b in objects if role=="furniture"]
        room_reports=[];room_ids=set()
        for room in level["rooms"]:
            rid=room["id"]
            if not isinstance(rid,str) or not rid or rid in room_ids: raise ValueError("duplicate or invalid room id")
            room_ids.add(rid)
            rects=[rectangle(b) for b in room["bounds"]]
            if not rects: raise ValueError("empty room")
            excluded=[rectangle(b) for b in room.get("exclude",[])]
            pts=set()
            for x,z,u,v in rects:
                startx,endx=math.ceil(x/step-.5),math.floor(u/step-.5)
                startz,endz=math.ceil(z/step-.5),math.floor(v/step-.5)
                candidate_count=max(0,endx-startx+1)*max(0,endz-startz+1)
                sample_total+=candidate_count
                if sample_total>limit: raise ValueError("grid sample limit exceeded")
                for i in range(startx,endx+1):
                    for j in range(startz,endz+1):
                        px,pz=(i+.5)*step,(j+.5)*step
                        if not any(distance(px,pz,b)==0 for b in excluded): pts.add((px,pz))
            # The distance is planar and may pass through walls. Treat as a proxy.
            distances=[min(distance(x,z,b) for b in furniture) for x,z in pts] if furniture else []
            frac=(sum(d>far for d in distances)/len(pts) if distances else 1.0) if pts else None
            occupied=sum(d==0 for d in distances)/len(pts) if pts else None
            room_furniture=sum(any(min(b[2],q[2])>max(b[0],q[0]) and min(b[3],q[3])>max(b[1],q[1]) for q in rects) for b in furniture)
            room_reports.append({"id":rid,"purpose":room.get("purpose","unspecified"),"samples":len(pts),"intersecting_furniture_bounds":room_furniture,
                "occupied_fraction":rounded(occupied),"far_fraction":rounded(frac),
                "p95_distance":rounded(quantile(distances,.95)),"max_distance":rounded(max(distances,default=None)),
                "furniture_present":bool(furniture)})
            if max_far is not None and frac is not None and frac>max_far:
                warnings.append({"level":lid,"room":rid,"kind":"far-furniture-proxy","value":rounded(frac),"threshold":max_far})
        walls=[];wall_ids=set()
        for wall in level.get("walls",[]):
            wid=wall["id"]
            if not isinstance(wid,str) or not wid or wid in wall_ids: raise ValueError("duplicate/invalid wall id")
            wall_ids.add(wid)
            result=wall_metrics(wall,objects,radius);walls.append(result)
            if max_gap is not None and result["longest_uncovered_run"]>max_gap:
                warnings.append({"level":lid,"wall":wid,"kind":"uncovered-wall-proxy","value":result["longest_uncovered_run"],"threshold":max_gap})
        reports.append({"id":lid,"furniture_bounds":len(furniture),"rooms":room_reports,"walls":walls})
    if not reports: raise ValueError("no levels")
    return {"schema":contract["schema"],"scope":"planar geometry proxy; no aesthetic or clearance verdict",
            "parameters":{"grid_step":step,"far_distance":far,"wall_near":radius,"warn_far_fraction":max_far,"warn_wall_run":max_gap,"max_grid_samples":limit},
            "sample_candidates":sample_total,"levels":reports,"warnings":warnings}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract",type=Path)
    args=parser.parse_args()
    try:
        raw=args.contract.read_bytes()
        result=inspect(json.loads(raw))
        result["contract_sha256"]=hashlib.sha256(raw).hexdigest()
    except (OSError,ValueError,TypeError,KeyError,AttributeError,OverflowError) as exc:
        print(json.dumps({"error":str(exc)}))
        return 2
    print(json.dumps(result,sort_keys=True,allow_nan=False))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
