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

