from pathlib import Path
import trimesh as tm, numpy as np,itertools
items={}
for f in Path('stl').glob('*.stl'):
 m=tm.load_mesh(f)
 print(f.stem,m.is_volume,m.volume)
 if f.stem=='stem':
  for i in range(6):items['key'+str(i)]=m.copy().apply_translation([i*11.5,0,0])
 else:items[f.stem]=m
for k,x,y,z,a,b,c in [('screen',111.69,15.6,10.35,49.5,60,5.6),('battery',111.8,12,-3.1,55,65,11.5),('antenna',5,19,15.7,50,50,17.3),('tail',99.19,36.1,10.35,12.5,19,.3),('pcb',8,6,7.5,100,58,1.615)]:
 items[k]=tm.creation.box([a,b,c]).apply_translation([x+a/2,-y-b/2,z+c/2])
for (k,a),(n,b) in itertools.combinations(items.items(),2):
 if np.all(np.minimum(a.bounds[1],b.bounds[1])-np.maximum(a.bounds[0],b.bounds[0])>.001):
  t=tm.boolean.intersection([a,b],engine='manifold');vol=t.volume
  if vol>.0001:print('overlap',k,n,round(vol,4),t.bounds.round(2).tolist())

# Additional operating checks in exported STL coordinates.
def common(a,b):
 return tm.boolean.intersection([a,b],engine='manifold').volume
for j in range(6):
 for travel in (.15,.35,.55):
  moving=items['key'+str(j)].copy().apply_translation([0,travel,0])
  for k in ('base','pcb','boot'):
   assert common(moving,items[k])<1e-4,(j,k,travel)
print('6 stems cleared at 0.15, 0.35 and 0.55 mm (rigid bodies only)')
for x,y in [(5.75,10),(53,3.55),(99,3.55),(133,3.55),(164,3.55),(5.75,57),(49.55,66.3),(95.55,66.3),(115,80.55),(163,80.55)]:
 for d,z0,z1 in [(4,-7,2.24),(2,2.22,12.2),(1.5,12.2,14.7)]:
  bolt=tm.creation.cylinder(d/2,z1-z0).apply_translation([x,-y,(z0+z1)/2])
  for k in ('base','lid','seal','deck','pcb','battery','screen'):
   v=common(bolt,items[k])
   assert v<1e-4,(x,y,d,k,v)
print('10 rear screw entries, 4 mm head tool envelope, 2 mm shanks, pilot probes clear')
usb=tm.creation.box([12,14,7.2]).apply_translation([33.4,-71,5.85])
for k in ('base','lid','boot','pcb'):
 assert common(usb,items[k])<1e-4,k
print('USB body 12 x 7.2 reaches Y64 with cap removed')
