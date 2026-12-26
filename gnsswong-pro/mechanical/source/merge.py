import trimesh as t,numpy as np,collections
from pathlib import Path
s=t.load_scene('board27.glb',process=False)
parts=collections.defaultdict(list)
for n in s.graph.nodes_geometry:
 a,m=s.graph[n];obj=s.geometry[m];v=t.transform_points(obj.vertices,a)*1000
 if not isinstance(obj,t.Trimesh):continue
 c=tuple(getattr(obj.visual,'material',obj.visual).main_color)
 tag='J12' if '20279' in m else 'PCB' if 'test_route_PCB' in m else 'SMD'
 parts[tag,c].append((v,obj.faces))
out=t.Scene()
for i,((tag,c),g) in enumerate(parts.items()):
 v=np.vstack([a for a,f in g]);f=np.vstack([b+x for x,(_,b) in zip(np.cumsum([0]+[len(a) for a,b in g]),g)])
 q=t.Trimesh(v*.001,f,process=False);q.visual.face_colors=c
 out.add_geometry(q,node_name=tag+str(i),geom_name=tag+str(i))
import pickle;pickle.dump(dict(parts),open('parts27.p','wb'))
v=np.vstack([a for (tag,c),g in parts.items() if tag=='J12' for a,f in g])
print('J12',v.min(0),v.max(0),'tail',v[(v[:,1]<1.8)&(v[:,2]>31.4)].shape)
print('assembly',out.bounds,len(parts))




