import trimesh as t,numpy as np,collections,pickle
for stem in ['main']:
 s=t.load_scene(stem+'.glb',process=False)
 parts=collections.defaultdict(list)
 for n in s.graph.nodes_geometry:
  a,m=s.graph[n];obj=s.geometry[m]
  if not isinstance(obj,t.Trimesh):continue
  v=t.transform_points(obj.vertices,a)*1000
  c=tuple(getattr(obj.visual,'material',obj.visual).main_color)
  tag='J12' if '20279' in m else 'PCB' if '_PCB' in m else 'SMD'
  parts[tag,c].append((v,obj.faces))
 pickle.dump(dict(parts),open(stem+'.p','wb'))
 print(stem,s.bounds)
