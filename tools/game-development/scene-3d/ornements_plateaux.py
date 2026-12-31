"""Original metric ornaments and decorative board geometries; Y up, no engine.

MIT License. Copyright (c) 2026 goldaj. No real-world seals, logos, game rules,
wagers or replication of a protected design. No collision or art certification.
"""
from math import sin,cos,pi,tau,sqrt,isfinite


def _finite(*values):
    try:return all(type(a) in (int,float) and isfinite(a) for a in values)
    except OverflowError:return False


def _origin(origin):
    if not isinstance(origin,(tuple,list)) or len(origin)!=3 or not _finite(*origin):
        raise ValueError("Origine XYZ finie requise")
    return origin


def disque_medaillon(r,h,*,lobes=5,irreg=.04,phase=0.,n=64,galbe=.15):
    if not (type(n) is int and 24<=n<=128 and n%4==0 and type(lobes) is int and 3<=lobes<=14 and _finite(r,h,irreg,phase,galbe) and 0<r<=1. and 0<h<=.3 and 0<=irreg<=.12 and 0<=galbe<=.3):raise ValueError('medaillon hors domaine')
    v=[];f=[]
    for y,k in ((0,.91),(.14*h,.98),(.66*h,1),(.90*h,.95),(h,.84)):
      for i in range(n):
        a=i*tau/n;b=r*k*(1+irreg*(.73*cos(lobes*a+phase)+.27*sin((lobes+2)*a-phase)))
        v.append((b*cos(a),y+galbe*h*(1-k)*cos(2*a+phase),b*sin(a)))
    for j in range(4):
        for i in range(n):
            k=(i+1)%n;f.append([j*n+i,(j+1)*n+i,(j+1)*n+k,j*n+k])
    bot=len(v);v.append((0,0,0));top=len(v);v.append((0,h+galbe*h*.05,0))
    for i in range(n):
        k=(i+1)%n;f.append([bot,i,k]);f.append([top,4*n+k,4*n+i])
    return v,f

def poser_medaillon(m,origin,r,h,ton,mat,**kw):
    x,y,z=_origin(origin);v,f=disque_medaillon(r,h,**kw)
    for q in f:m.face([(x+v[i][0],y+v[i][1],z+v[i][2]) for i in q],ton,mat)


def grille_hexagonale(r,anneaux,jeu):
    if not (_finite(r,jeu) and .02<=r<=.5 and 0<jeu<r*.25 and type(anneaux) is int and 1<=anneaux<=5):raise ValueError("Grille hors domaine")
    # Axial hex grid; six vertices rotated point-up. Centers retain gap jeu.
    points=[];pas=r+jeu/sqrt(3)
    for q in range(-anneaux,anneaux+1):
      for s in range(-anneaux,anneaux+1):
        if max(abs(q),abs(s),abs(q+s))>anneaux:continue
        x=sqrt(3)*pas*(q+s/2);z=1.5*pas*s
        points.append((q,s,x,z,[(x+r*cos(pi/6+tau*i/6),z+r*sin(pi/6+tau*i/6)) for i in range(6)]))
    return points

def palets_origines(r,h,*,lobes=3,phase=0,n=48):
    if not (_finite(r,h,phase) and .015<=r<=.20 and .006<=h<=.20 and type(lobes) is int and 3<=lobes<=9 and type(n) is int and 24<=n<=96 and n%4==0):raise ValueError("Palet hors domaine")
    v=[];f=[]
    for y,k in ((0,.91),(.15*h,1),(.72*h,1),(h,.84)):
       for i in range(n):
        a=tau*i/n;d=k*r*(1+.07*cos(lobes*a+phase));v.append((d*cos(a),y,d*sin(a)))
    for j in range(3):
      for i in range(n):
       k=(i+1)%n;f.append([j*n+i,(j+1)*n+i,(j+1)*n+k,j*n+k])
    b=len(v);v.append((0,0,0));t=len(v);v.append((0,h,0))
    for i in range(n):
      k=(i+1)%n;f.extend(([b,i,k],[t,3*n+k,3*n+i]))
    return v,f

def ajouter_palet(m,o,r,h,ton,mat,**kw):
    x,y,z=_origin(o);v,f=palets_origines(r,h,**kw)
    for face in f:m.face([(x+v[i][0],y+v[i][1],z+v[i][2]) for i in face],ton,mat)
