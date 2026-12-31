import unittest,sys,math,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scene-3d'))
from sampled_panel_grid import uniform_axis,segmented_axis,emit_panel

def sample(x,y):
 return ''.join(f'{max(0,min(255,round(v))):02x}' for v in (127+100*x,127+100*y,127+80*math.sin(13*x+5*y)))

def reference(receiver,sampler,xs,ys,*,width,height,base=0,z=0,slope=0,uv_scale=1,material):
 # Frozen direct per-cell evaluation; intentionally independent of corner cache.
 for i in range(len(xs)-1):
  x0=width*.5*xs[i];x1=width*.5*xs[i+1]
  for j in range(len(ys)-1):
   y0=height*.5*(ys[j]+1);y1=height*.5*(ys[j+1]+1);col=sampler((xs[i]+xs[i+1])*.5,(ys[j]+ys[j+1])*.5)
   xy=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];ll=math.sqrt(1+slope*slope);normal=(0,slope/ll,1/ll)
   receiver([(x,base+y,z-y*slope) for x,y in xy],col,material,uv=[(x/uv_scale,y/uv_scale) for x,y in xy],tons=[sampler(2*x/width,2*y/height-1) for x,y in xy],normales=[normal]*4)

class Tests(unittest.TestCase):
 def setUp(self):self.rows=[];self.calls=0
 def sink(self,*a,**kw):self.rows.append((a,kw))
 def count(self,x,y):self.calls+=1;return sample(x,y)
 def emit(self,xs=None,ys=None,**kw):
  return emit_panel(self.sink,self.count,xs or uniform_axis(2),ys or uniform_axis(3),**(dict(width=.91,height=1.16,base=.79,z=.11,slope=.125,uv_scale=.84,material='cloth')|kw))
 def test_axis(self):
  self.assertEqual(uniform_axis(2),(-1.,0.,1.));self.assertEqual(segmented_axis([(-1,0,2),(0,1,1)]),(-1.,-.5,0.,1.))
 def test_cache(self):
  r=self.emit();self.assertEqual((r['faces'],r['corner_samples'],r['centre_samples'],self.calls),(6,12,6,18))
 def test_adjacent_colour_uv(self):
  self.emit();a,akw=self.rows[0];b,bkw=self.rows[1];self.assertEqual(a[0][2],b[0][1]);self.assertEqual(akw['tons'][2],bkw['tons'][1]);self.assertEqual(akw['uv'][2],bkw['uv'][1])
 def test_normals_and_scale(self):
  self.emit();a,k=self.rows[0];p,q,r,_=a[0];u=[q[i]-p[i] for i in range(3)];v=[r[i]-p[i] for i in range(3)];cross=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]);self.assertGreater(sum(x*y for x,y in zip(cross,k['normales'][0])),0);self.assertAlmostEqual(math.sqrt(sum(x*x for x in k['normales'][0])),1.);self.assertAlmostEqual(k['uv'][1][0]-k['uv'][0][0],.455/.84)
 def test_exact_parity(self):
  for xs,ys in [(uniform_axis(4),uniform_axis(5)),(segmented_axis([(-1,-.48,2),(-.48,.48,5),(.48,1.,2)]),segmented_axis([(-1,-.36,3),(-.36,.77,7),(.77,1.,1)]))]:
   self.rows=[];r=[];kw=dict(width=.91,height=1.16,base=.79,z=.11,slope=.125,uv_scale=.84,material='cloth');emit_panel(self.sink,sample,xs,ys,**kw);reference(lambda *a,**k:r.append((a,k)),sample,xs,ys,**kw);self.assertEqual(self.rows,r)
 def test_fail_closed(self):
  for xs in ([0,1],[-1,0,0,1],[-1,float('nan'),1],[-1,2,1]):
   with self.assertRaises(ValueError):self.emit(xs=xs)
  for kw in [dict(width=0),dict(height=float('inf')),dict(uv_scale=-1),dict(slope=17),dict(max_cells=5),dict(width=5e-324),dict(base=1e20,height=1),dict(width=1e-300,uv_scale=1e300)]:
   with self.assertRaises(ValueError):self.emit(**kw)
  self.assertEqual(self.rows,[])
 def test_bad_sampler_no_partial_emission(self):
  calls=[]
  def bad(x,y):
   calls.append(1);return '#ffffff' if len(calls)>12 else 'ffffff'
  with self.assertRaises(ValueError):emit_panel(self.sink,bad,uniform_axis(2),uniform_axis(3),width=1,height=1,material=1)
  self.assertEqual(self.rows,[])
 def test_bad_segments(self):
  for v in [[],[(-1,.2,2),(.3,1,2)],[(-1,.9,1)],[(-1,1,0)],[(-1,1,True)],[(-1,-1+2**-52,16),(-1+2**-52,1,1)]]:
   with self.assertRaises(ValueError):segmented_axis(v)
  for v in [0,True,200001]:
   with self.assertRaises(ValueError):uniform_axis(v)
if __name__=='__main__':unittest.main()
