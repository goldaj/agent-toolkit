import collections
import hashlib
import json
import math
from pathlib import Path
import sys
import unittest

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'scene-3d'))
sys.path.insert(0,str(HERE/'fixtures'))
import ornements_plateaux as new
import medaillons_v1_reference as med
import plateaux_v1_reference as plat


MED=[(.09,.024,{'lobes':5,'irreg':.055,'phase':.2,'n':48,'galbe':0.}),
     (.12,.038,{'lobes':8,'irreg':.07,'phase':1.1,'n':64,'galbe':.15}),
     (.18,.04,{'lobes':11,'irreg':.12,'phase':.9,'n':96,'galbe':.30})]
PAL=[(.03,.02,{'lobes':3,'phase':.1,'n':24}),(.045,.065,{'lobes':5,'phase':2.3,'n':48}),(.18,.12,{'lobes':9,'phase':-3.1,'n':96})]
GRIDS=[(.05,1,.004),(.082,3,.003),(.14,5,.008)]

def sample(fn,rows):return [fn(a,b,**kw) for a,b,kw in rows]
def signature(x):
    def norm(a):
        if isinstance(a,(list,tuple)):return [norm(v) for v in a]
        if isinstance(a,float):return round(a,10) or 0.
        return a
    return hashlib.sha256(json.dumps(norm(x),separators=(',',':'),ensure_ascii=False).encode()).hexdigest()


class Receiver:
    def __init__(self):self.faces=[]
    def face(self,points,ton,mat):self.faces.append((points,ton,mat))


class TestOrnamentalGeometry(unittest.TestCase):
    def test_exact_v1_sources_and_same_runtime_parity(self):
        for file,expected in [('medaillons_v1_reference.py','854c1eb1dc2ed9e236abea23183817d2a632f64cbe04120337f327f8acceef1b'),
                              ('plateaux_v1_reference.py','8298fc216202958aa7d4c8d6fc263424dc15a8acfd6046794d7ddbe352c95910')]:
            self.assertEqual(hashlib.sha256((HERE/'fixtures'/file).read_bytes()).hexdigest(),expected)
        self.assertEqual(sample(new.disque_medaillon,MED),sample(med.disque_medaillon,MED))
        self.assertEqual(sample(new.palets_origines,PAL),sample(plat.palets_origines,PAL))
        self.assertEqual([new.grille_hexagonale(*a) for a in GRIDS],[plat.grille_hexagonale(*a) for a in GRIDS])
        a,b=Receiver(),Receiver();pos=(.6,1.3,-.25)
        new.poser_medaillon(a,pos,.1,.024,'tan',4,lobes=8,galbe=0)
        med.poser_medaillon(b,pos,.1,.024,'tan',4,lobes=8,galbe=0)
        new.ajouter_palet(a,pos,.07,.031,'red',19,lobes=5)
        plat.ajouter_palet(b,pos,.07,.031,'red',19,lobes=5)
        self.assertEqual(a.faces,b.faces)

    def test_closed_orientation_nonzero_meshes(self):
        for fn,rows in ((new.disque_medaillon,MED),(new.palets_origines,PAL)):
            for points,faces in sample(fn,rows):
                edges=collections.Counter();vol=0.
                for face in faces:
                    self.assertEqual(len(face),len(set(face)))
                    for a,b in zip(face,face[1:]+face[:1]):edges[a,b]+=1
                    a=points[face[0]]
                    for j in range(1,len(face)-1):
                        b,c=points[face[j]],points[face[j+1]]
                        u=[b[i]-a[i] for i in range(3)];v=[c[i]-a[i] for i in range(3)]
                        cr=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
                        self.assertGreater(math.hypot(*cr),1e-12);vol+=sum(x*y for x,y in zip(a,cr))/6
                self.assertTrue(all(k==edges[b,a]==1 for (a,b),k in edges.items()))
                self.assertGreater(vol,0.)

    def test_metric_gap_and_distinct_grid_radii(self):
        for r,n,jeu in GRIDS:
            g=new.grille_hexagonale(r,n,jeu);self.assertEqual(len(g),1+3*n*(n+1))
            self.assertEqual(len({(q,s) for q,s,x,z,p in g}),len(g))
            pairs=0
            for i,a in enumerate(g):
                for b in g[i+1:]:
                    dq,ds=b[0]-a[0],b[1]-a[1]
                    if max(abs(dq),abs(ds),abs(dq+ds))!=1:continue
                    dx,dz=b[2]-a[2],b[3]-a[3];length=math.hypot(dx,dz)
                    self.assertAlmostEqual(length,math.sqrt(3)*r+jeu,places=12)
                    proj=lambda p:(p[0]*dx+p[1]*dz)/length
                    gap=min(map(proj,b[4]))-max(map(proj,a[4]))
                    self.assertAlmostEqual(gap,jeu,places=12);pairs+=1
            self.assertGreater(pairs,0)
        self.assertNotEqual(new.grille_hexagonale(.05,2,.003),new.grille_hexagonale(.05,2,.004))

    def test_invalid_inputs_fail_without_faces(self):
        a=Receiver()
        for bad in (None,[],(0,0),[0,0,0,0],(0,float('nan'),1),(True,0,1),('5',0,1)):
            for f in (new.poser_medaillon,new.ajouter_palet):
                with self.assertRaises(ValueError):f(a,bad,.1,.02,'ton',3)
        self.assertEqual(a.faces,[])
        for f,kw in [(new.disque_medaillon,{'lobes':5.0}),(new.disque_medaillon,{'n':True}),(new.disque_medaillon,{'irreg':.2}),(new.disque_medaillon,{'galbe':.4}),(new.disque_medaillon,{'phase':float('inf')}),(new.palets_origines,{'lobes':4.0}),(new.palets_origines,{'n':10}),(new.palets_origines,{'phase':'1'})]:
            with self.assertRaises(ValueError):f(.1,.02,**kw)
        for f in (new.disque_medaillon,new.palets_origines):
            for r,h in ((0,.1),(True,.1),(.1,None),(.1,float('nan')),(10**1000,.02)):
                with self.assertRaises(ValueError):f(r,h)
        for a,b,c in ((.05,0,.003),(.05,6,.003),(.05,2.,.003),(True,2,.003),(.05,2,.05),(.05,2,float('nan'))):
            with self.assertRaises(ValueError):new.grille_hexagonale(a,b,c)

    def test_signatures_and_distinct_shapes(self):
        values=[sample(new.disque_medaillon,MED),sample(new.palets_origines,PAL),[new.grille_hexagonale(*a) for a in GRIDS]]
        for x in values:self.assertEqual(len({signature(v) for v in x}),3)
        expected=['23b76304e3155585321894f01a2e20fb39790988810b8ad64c89bde760e273eb','a6365876fee4b908421a2b25520505aaf5407a9a26b46b58a6cebe5c46083a77','558074a679323c8d06d543e8a98e77d32b06e5758209c0cc54fc7669c217534c']
        self.assertEqual([signature(v) for v in values],expected)


if __name__=='__main__':unittest.main()
