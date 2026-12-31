import unittest,sys,math,json,hashlib,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scene-3d'))
import tressage_artisanal as t
class Lot:
 def __init__(self):self.faces=[]
 def face(self,p,ton,mat,**kw):self.faces.append((p,kw))
def sig(a):return hashlib.sha256(json.dumps(a,sort_keys=True).encode()).hexdigest()
def quant(x):
 if isinstance(x,float):
  y=round(x,10);return y if y else 0.0
 if isinstance(x,(tuple,list)):return [quant(v) for v in x]
 if isinstance(x,dict):return {k:quant(v) for k,v in x.items()}
 return x
class TestVannerie(unittest.TestCase):
 def test_tube(self):
  from collections import Counter
  for closed in [False,True]:
   p=[(math.cos(math.tau*i/32),0,math.sin(math.tau*i/32)) for i in range(32)] if closed else [(0,0,0),(.5,0,0),(1,0,0)]
   m=Lot();r=t.tige_tressee(m,p,.02,'c',2,n=8,fermee=closed);self.assertEqual(len(m.faces),r['faces']);count=Counter();key=lambda v:tuple(round(x,10) for x in v)
   for face,kw in m.faces:
    for a,b in zip(face,face[1:]+face[:1]):count[tuple(sorted((key(a),key(b))))]+=1
    if 'normales' in kw:
     for n in kw['normales']:self.assertAlmostEqual(math.sqrt(sum(x*x for x in n)),1)
     a,b,c=face[:3];cross=t._tr_cross(t._tr_sub(b,a),t._tr_sub(c,a));self.assertGreater(sum(x*y for x,y in zip(cross,kw['normales'][0])),0)
   self.assertTrue(all(v==2 for v in count.values()))
 def test_croisements(self):
  profil=[(.03,.20,.14),(.19,.28,.21),(.39,.30,.23)];q=t.trame_vannerie(profil,16,10,.008,.006)
  self.assertEqual(len(q['montants']),16);self.assertEqual(len(q['rangs']),10)
  for j,row in enumerate(q['rangs']):
   for i in range(16):
    p=row[i*q['segments']];a=math.tau*i/16;rx,rz=t.profils_vannerie(profil,p[1]);s=(rx*math.cos(a),p[1],rz*math.sin(a));d=t._tr_sub(p,s);self.assertAlmostEqual(math.dist(p,s),.014);self.assertGreater((d[0]*math.cos(a)+d[2]*math.sin(a))*(-1)**(i+j),0)
  self.assertEqual(sig(q),sig(t.trame_vannerie(profil,16,10,.008,.006)));self.assertNotEqual(sig(q),sig(t.trame_vannerie(profil,20,10,.008,.006)))
  with self.assertRaises(ValueError):t.trame_vannerie(profil,15,10,.008,.006)
  with self.assertRaises(ValueError):t.trame_vannerie(profil,16,40,.008,.006)
 def test_variantes(self):
  opts=[([(.02,.13,.11),(.18,.22,.15),(.32,.23,.17)],12,8),([(.02,.21,.17),(.35,.25,.19),(.52,.27,.20)],20,14),([(.02,.30,.14),(.09,.40,.22),(.19,.42,.24)],24,6)];signatures=[]
  fixture=Path(__file__).resolve().parent/'fixtures'/'wicker_v1_reference.py'
  self.assertEqual(hashlib.sha256(fixture.read_bytes()).hexdigest(),'2d71b44aee62b7c368a08986bf59719175978148b11397377bd3193346d093c2')
  spec=importlib.util.spec_from_file_location('reference_v1',fixture);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
  for p,n,k in opts:
   m=Lot();self.assertEqual(t.poser_vannerie(m,p,n,k,.007,.006,['a','b','c'],2),len(m.faces));baseline=Lot();old.poser_vannerie(baseline,p,n,k,.007,.006,['a','b','c'],2)
   self.assertEqual(m.faces,baseline.faces) # exact same-runtime historical parity
   self.assertEqual(sig(m.faces),sig(baseline.faces))
   signatures.append(sig(quant(m.faces)))
  self.assertEqual(len(set(signatures)),3)
  self.assertEqual(signatures, ["e1b99f4af35b0db251f46c7ab6bb42693cad34050c1ff4be2e51a770b961fe2b", "690e7785018735ddc655b4cf34c3290845cc3dadbeef3000fa2595903ad393c0", "f3953b9ffd0ac2ce020635f9fe1bc73c096f7b6d04087383573c887b4de56d02"])
 def test_invalid_domain(self):
  p=[(0,0,0),(.5,0,0),(1,0,0)];m=Lot();prof=[(.03,.20,.14),(.39,.30,.23)]
  for ref in ((0,1),(0,float('nan'),0),(0,float('inf'),0),(1,0,0)):
   with self.assertRaises(ValueError):t.tige_tressee(m,p,.02,'c',2,reference=ref)
  for q in ([p[0],p[0],p[2]],p+[p[-1]],p+[p[0]]):
   with self.assertRaises(ValueError):t.tige_tressee(m,q,.02,'c',2,fermee=q[-1]==q[0])
  for args in ((16.,10,.008,.006),(16,10.,.008,.006),(True,10,.008,.006)):
   with self.assertRaises(ValueError):t.trame_vannerie(prof,*args)
  with self.assertRaises(ValueError):t.trame_vannerie(prof,16,10,.008,.006,segments=4.)
  with self.assertRaises(ValueError):t.trame_vannerie([],16,10,.008,.006)
  with self.assertRaises(ValueError):t.trame_vannerie([(),(.39,.30,.23)],16,10,.008,.006)
  with self.assertRaises(ValueError):t.poser_vannerie(m,prof,16,10,.008,.006,[],2)
  with self.assertRaises(ValueError):t.tige_tressee(m,p,.02,'c',2,n=8.)
  self.assertEqual(m.faces,[])
 def test_palette_preserved(self):
  class Colored(Lot):
   def __init__(self):super().__init__();self.materials=[]
   def face(self,p,ton,mat,**kw):super().face(p,ton,mat,**kw);self.materials.append((ton,mat))
  prof=[(.02,.13,.11),(.18,.22,.15),(.32,.23,.17)];a=Colored();b=Colored()
  t.poser_vannerie(a,prof,12,8,.007,.006,['a','b','c'],2)
  t.poser_vannerie(b,prof,12,8,.007,.006,['x','y','z'],3)
  self.assertEqual(a.faces,b.faces);self.assertEqual({m for _,m in a.materials},{2});self.assertEqual({m for _,m in b.materials},{3});self.assertEqual({c for c,_ in a.materials},{'a','b','c'});self.assertEqual({c for c,_ in b.materials},{'x','y','z'})
if __name__=='__main__':unittest.main()
