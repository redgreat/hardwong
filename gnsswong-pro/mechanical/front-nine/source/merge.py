import trimesh as t,numpy as np,collections,pickle
for stem in ['main','keys']:
 s=t.load_scene(stem+'.glb',process=False)
 parts=collections.defaultdict(list)
 for n in s.graph.nodes_geometry:
  a,m=s.graph[n];obj=s.geometry[m]
  if not isinstance(obj,t.Trimesh):continue
  v=t.transform_points(obj.vertices,a)*1000
  c=tuple(getattr(obj.visual,'material',obj.visual).main_color)
  tag='J12' if '20279' in m else 'PCB' if '_PCB' in m else 'SMD'
  parts[tag,c].append((v,obj.faces))
  if stem=='main':
   w=v[:,[0,2,1]]+[8,6,7.5];l=w.min(0);h=w.max(0)
   if (l<[51.82,57.61,19]).all() and (h>[44.41,38.61,10.32]).all():print(m,l.round(2),h.round(2))
 pickle.dump(dict(parts),open(stem+'.p','wb'))
 print(stem,s.bounds)
