from pathlib import Path
import json,numpy as np,trimesh as t
T=np.load('tri.npy')*[-1,1,1]
m=t.Trimesh(T.reshape(-1,3),np.arange(T.size//3).reshape(-1,3),process=False)
m.export('board.stl')
for n in json.load(open('parts.json')):
 a=t.load_mesh('stl/'+n+'.stl')
 if not a.is_volume or len(a.split(only_watertight=False))!=1:print('CHECK',n,a.is_volume)
 if n in ['tray','bezel','cell','tabit','display','flex','stiffener','switch1','button1','socket','usbcap','lens']:
  b,c=a.bounds
  q=T[(T.max(1)>=b).all(1)&(T.min(1)<=c).all(1)]
  print(n,b.round(2),c.round(2),len(q))
