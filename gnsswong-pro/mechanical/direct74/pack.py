from pathlib import Path
import numpy as np,json,base64,trimesh as tm
p=Path
a=[]
def put(n,g,c,t):
 a.append([n,g,c,base64.b64encode(np.round(t*100).astype('<i2').tobytes()).decode()])
for n,(c,g,_) in json.load(open('parts.json')).items():put(n,g,c,tm.load_mesh('stl/'+n+'.stl').triangles)
b=tm.load('board.glb')
cache={}
for m in b.dump():
 if not isinstance(m,tm.Trimesh):continue
 q=m.triangles[:,:,[2,0,1]]*[-1000,-1000,1000]+[37,50,0]
 try:c=''.join('%02x'%int(i) for i in m.visual.material.main_color[:3])
 except:c='8e958e'
 if q.max(axis=(0,1))[2]<1.62 and q.min(axis=(0,1))[2]>=-.1:c='14604f'
 if q[:,:,1].max()>51:c='c79144'
 cache.setdefault(c,[]).append(q)
for c,t in cache.items():put('pcb','pcb',c,np.concatenate(t))
p('mesh.js').write_text('const pieces='+json.dumps(a)+';')
