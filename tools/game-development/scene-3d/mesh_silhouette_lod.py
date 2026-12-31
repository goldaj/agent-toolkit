"""Compare two explicitly aligned static triangle meshes by rasterized silhouettes.

No mesh simplification is performed and no artistic or engine verdict is issued.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

from PIL import Image, ImageChops, ImageDraw, __version__ as pillow_version

SCHEMA = 'mesh-silhouette-lod/1'
DEFAULT_VIEWS = tuple((az, el) for az in range(0, 360, 45) for el in (0, 25))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def finite_number(v):
    return type(v) in (float, int) and math.isfinite(v)


def validate(mesh):
    require(isinstance(mesh, dict), 'mesh object required')
    vertices, triangles = mesh['vertices'], mesh['triangles']
    require(isinstance(vertices, list) and 3 <= len(vertices) <= 500000 and isinstance(triangles, list) and 1 <= len(triangles) <= 500000, 'invalid mesh size')
    require(all(isinstance(p, list) and len(p) == 3 and all(finite_number(x) and abs(x) <= 1e12 for x in p) for p in vertices), 'invalid vertex')
    require(all(isinstance(t, list) and len(t) == 3 and all(type(i) is int and 0 <= i < len(vertices) for i in t) for t in triangles), 'invalid triangle index')
    used = set(i for t in triangles for i in t)
    require(len(used) == len(vertices), 'unused vertices: provide the referenced static geometry only')
    useful, degenerate = [], 0
    for t in triangles:
        a, b, c = (vertices[i] for i in t)
        u, v = [b[i]-a[i] for i in range(3)], [c[i]-a[i] for i in range(3)]
        cross = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
        if max(map(abs, cross)) == 0:
            degenerate += 1
        else:
            useful.append(t)
    require(useful, 'no nondegenerate triangles')
    return vertices, useful, degenerate


def canonical_view(az, el):
    require(finite_number(az) and finite_number(el) and -90 <= el <= 90, 'invalid view angles')
    return float(az % 360), float(el)


def project(vertices, azimuth, elevation, up):
    az, el = map(math.radians, (azimuth, elevation))
    ux, uy = math.cos(az), math.sin(az)
    result = []
    for x, y, z in vertices:
        if up == 'y':
            x, y, z = x, -z, y
        result.append((x*ux+y*uy, -x*uy*math.sin(el)+y*ux*math.sin(el)+z*math.cos(el)))
    return result


def silhouette(va, ta, vb, tb, az, el, size, margin, up):
    a, b = project(va, az, el, up), project(vb, az, el, up)
    allv = a + b
    lo = [min(p[i] for p in allv) for i in (0, 1)]
    hi = [max(p[i] for p in allv) for i in (0, 1)]
    span = max(hi[i]-lo[i] for i in (0, 1))
    if span <= 0:
        return {'azimuth': az, 'elevation': el, 'iou': None, 'reason':'zero_projected_span'}
    scale = size*(1-2*margin)/span
    def raster(vertices, triangles):
        # Same common origin, scale and margin as baseline rasterizer.
        xy = [((x-lo[0])*scale+size*margin, size-(y-lo[1])*scale-size*margin) for x,y in vertices]
        im = Image.new('1', (size, size), 0)
        draw = ImageDraw.Draw(im)
        for t in triangles:
            draw.polygon([xy[i] for i in t], fill=1)
        return im
    i, j = raster(a, ta), raster(b, tb)
    inter = ImageChops.logical_and(i,j).histogram()[255]
    union = ImageChops.logical_or(i,j).histogram()[255]
    return {'azimuth':az, 'elevation':el, 'iou':inter/union if union else None, 'intersection_pixels':inter, 'union_pixels':union, 'reference_pixels':i.histogram()[255], 'candidate_pixels':j.histogram()[255], 'common_span':span}


def bbox(v):
    return [[min(p[i] for p in v), max(p[i] for p in v)] for i in range(3)]


def compare(reference, candidate, *, views=DEFAULT_VIEWS, size=320, margin=.05, up='z'):
    require(type(size) is int and 32 <= size <= 1024 and finite_number(margin) and 0.01 <= margin <= .30 and up in ('y','z'), 'invalid viewport or up axis')
    vv = [canonical_view(*v) for v in views]
    require(1 <= len(vv) <= 64 and len(set(vv)) == len(vv), 'one to 64 distinct views required')
    va,ta,da = validate(reference); vb,tb,db=validate(candidate)
    require(len(vv)*(len(ta)+len(tb)) <= 8000000, 'raster triangle budget exceeded')
    a,b=bbox(va),bbox(vb)
    bounds_delta=[[b[i][j]-a[i][j] for j in (0,1)] for i in range(3)]
    result=[silhouette(va,ta,vb,tb,az,el,size,margin,up) for az,el in vv]
    values=[v['iou'] for v in result if v['iou'] is not None]
    return {'format':SCHEMA,'up_axis':up,'size':size,'margin':margin,'pillow_version':pillow_version,'reference_triangles':len(ta)+da,'candidate_triangles':len(tb)+db,'reference_degenerate':da,'candidate_degenerate':db,'triangle_reduction':1-(len(tb)+db)/(len(ta)+da),'bounds_reference':a,'bounds_candidate':b,'bounds_signed_delta':bounds_delta,'bounds_max_abs_delta':max(abs(x) for v in bounds_delta for x in v),'views':result,'min_iou':min(values) if values else None,'mean_iou':sum(values)/len(values) if values else None,'evaluated_views':len(values),'automatic_verdict':False}


def read(path):
    require(Path(path).stat().st_size<=128*1024*1024,"input file too large")
    raw=Path(path).read_bytes()
    require(len(raw)<=128*1024*1024,'input file too large')
    return json.loads(raw),hashlib.sha256(raw).hexdigest()


def view_arg(text):
    try:
        az,el=map(float,text.split(','));return canonical_view(az,el)
    except (ValueError,TypeError):
        raise argparse.ArgumentTypeError('view requires azimuth,elevation in degrees')


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference',type=Path);parser.add_argument('candidate',type=Path);parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--up',choices=['y','z'],required=True);parser.add_argument('--size',type=int,default=320);parser.add_argument('--margin',type=float,default=.05);parser.add_argument('--view',type=view_arg,action='append')
    args=parser.parse_args(argv)
    try:
        a,ha=read(args.reference);b,hb=read(args.candidate)
        result=compare(a,b,views=args.view or DEFAULT_VIEWS,size=args.size,margin=args.margin,up=args.up)
        result.update(reference_sha256=ha,candidate_sha256=hb)
        with args.out.open('x',encoding='utf-8',newline='\n') as stream:
            json.dump(result,stream,indent=2,allow_nan=False);stream.write('\n')
        return 0
    except (OSError,ValueError,TypeError,KeyError,OverflowError) as error:
        print(error,file=sys.stderr);return 2


if __name__=='__main__':raise SystemExit(main())
