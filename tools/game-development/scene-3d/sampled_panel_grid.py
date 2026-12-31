"""Optional sampled vertex-colour panel geometry with continuous metric UVs.

MIT License. Copyright (c) 2026 goldaj.
No imagery, Blender dependency, texture import, renderer or artistic verdict.
"""
from __future__ import annotations

from math import sqrt,isfinite
import re

MAX_CELLS=200_000
HEX=re.compile(r"[0-9A-Fa-f]{6}\Z")

def _number(v,label):
    if type(v) not in (int,float) or not isfinite(v):raise ValueError(f'{label}: finite number required')
    return v

def _int(v,label,minimum=1,maximum=MAX_CELLS):
    if type(v) is not int or not minimum<=v<=maximum:raise ValueError(f'{label}: integer in [{minimum},{maximum}] required')
    return v

def uniform_axis(n):
    """n intervals from -1 to +1, inclusive, in deterministic order."""
    _int(n,'axis intervals')
    return tuple(-1+2*i/n for i in range(n+1))

def segmented_axis(parts):
    """Contiguous (-1..1) ranges and strictly positive interval counts."""
    if not isinstance(parts,(tuple,list)) or not parts:raise ValueError('nonempty axis parts required')
    if len(parts)>MAX_CELLS:raise ValueError('axis part budget exceeded')
    total=0;prev=-1;clean=[]
    for i,part in enumerate(parts):
        if not isinstance(part,(tuple,list)) or len(part)!=3:raise ValueError(f'part {i}: expected a,b,n')
        a,b,n=part;a=_number(a,'part start');b=_number(b,'part end');n=_int(n,'part intervals')
        if a!=prev or not -1<=a<b<=1:raise ValueError('parts must be contiguous, increasing and in [-1,1]')
        total+=n
        if total>MAX_CELLS:raise ValueError('axis interval budget exceeded')
        prev=b;clean.append((a,b,n))
    if prev!=1:raise ValueError('axis must end at +1')
    values=tuple(a+(b-a)*i/n for a,b,n in clean for i in range(n))+(1.,)
    if any(b<=a for a,b in zip(values,values[1:])):raise ValueError('segmented axis collapsed in floating-point')
    return values

def _axis(values,label):
    if not isinstance(values,(list,tuple)) or not 2<=len(values)<=MAX_CELLS+1:raise ValueError(f'{label}: bounded list or tuple required')
    values=tuple(_number(v,label) for v in values)
    if values[0]!=-1 or values[-1]!=1 or any(b<=a for a,b in zip(values,values[1:])):raise ValueError(f'{label}: must increase from -1 to +1')
    return values

def _color(v):
    if not isinstance(v,str) or not HEX.fullmatch(v):raise ValueError('sampler must return RGB hex without #')
    return v

def emit_panel(receiver, sampler, xs, ys, *, width, height, base=0., z=0., slope=0., uv_scale=1., material, max_cells=MAX_CELLS):
    """Emit positive-Z, Y-up quads with one continuous physical UV frame.

    ``receiver(points, teinte, material, uv=..., tons=..., normales=...)`` is
    caller-supplied. ``sampler(x,y)`` is a pure deterministic RGB hex function
    over [-1,1]^2. All corner and centre colours are prepared before emission;
    corners are sampled once. Centre teinte is retained separately for sinks
    that use it, while tons are four shared corner colours in face order.

    Plane (x, base+y, z-slope*y), x in [-width/2,width/2], y in [0,height].
    No side/back mesh, texture, indexed welding, scene transform, or judgement.
    Caller owns mount, frame, material, and integration.
    """
    if not callable(receiver) or not callable(sampler):raise ValueError('callable receiver and sampler required')
    width=_number(width,'width');height=_number(height,'height');base=_number(base,'base');z=_number(z,'z');slope=_number(slope,'slope');uv_scale=_number(uv_scale,'uv_scale');max_cells=_int(max_cells,'max_cells')
    if width<=0 or height<=0 or uv_scale<=0 or abs(slope)>16:raise ValueError('positive width, height, uv_scale and absolute slope at most 16 required')
    xs=_axis(xs,'x axis');ys=_axis(ys,'y axis');nx,ny=len(xs)-1,len(ys)-1;cells=nx*ny
    if cells>max_cells:raise ValueError('panel cell budget exceeded')
    xx=tuple(width*.5*x for x in xs);yy=tuple(height*.5*(y+1) for y in ys);length=sqrt(1+slope*slope);normal=(0.,slope/length,1./length)
    # Reject overflow/non-finite derived values before any user callback.
    if not all(isfinite(v) for v in (*xx,*yy,base+height,z-slope*height,width/uv_scale,height/uv_scale)):
        raise ValueError('non-finite derived coordinate')
    axes=(xx,yy,tuple(base+y for y in yy),tuple(x/uv_scale for x in xx),tuple(y/uv_scale for y in yy),tuple(2*x/width for x in xx),tuple(2*y/height-1 for y in yy))
    if any(any(b<=a for a,b in zip(axis,axis[1:])) for axis in axes):
        raise ValueError('physical, world-Y, UV or normalised axes collapsed in floating-point')
    # Match the physical-to-normalised expression used by the source consumer,
    # not replacing it with xs/ys directly (tiny IEEE rounding differences).
    colors=[[_color(sampler(2*x/width,2*y/height-1)) for y in yy] for x in xx]
    centers=[[_color(sampler((xs[i]+xs[i+1])*.5,(ys[j]+ys[j+1])*.5)) for j in range(ny)] for i in range(nx)]
    for i in range(nx):
        for j in range(ny):
            ii=((i,j),(i+1,j),(i+1,j+1),(i,j+1));xy=[(xx[u],yy[v]) for u,v in ii]
            receiver([(x,base+y,z-slope*y) for x,y in xy],centers[i][j],material,
                     uv=[(x/uv_scale,y/uv_scale) for x,y in xy],tons=[colors[u][v] for u,v in ii],normales=[normal]*4)
    return {'intervals':[nx,ny],'faces':cells,'corner_samples':(nx+1)*(ny+1),'centre_samples':cells,'total_samples':(nx+1)*(ny+1)+cells}
