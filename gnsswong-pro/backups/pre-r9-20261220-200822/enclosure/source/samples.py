import numpy as np,trimesh as tm
s=tm.load_scene('../assembly/assembly.glb',process=False)
def xyz(k):
 v=s.geometry[k].vertices[:,[0,2,1]]*1000+[85,43,15]
 return v*[1,-1,1]
print(list(s.geometry)[:5],list(s.geometry)[-18:])
def inspect(n,v,m):
 v=np.unique(v.round(4),axis=0)
 a=v[np.all((v>m.bounds[0]+.001)&(v<m.bounds[1]-.001),axis=1)]
 if not len(a):return
 inside=np.vstack([q[m.contains(q)] for q in np.array_split(a,1+len(a)//2000)])
 print(n,len(a),len(inside),inside[:2],flush=True)
b=tm.load_mesh('../stl/base.stl')
l=tm.load_mesh('../stl/lid.stl')
for prefix,m in [('APEM',l),('SMD',b),('ADFGP',l),('MHF',l),('MHF',b),('PCB',b)]:
 group=[xyz(k) for k in s.geometry if k.startswith(prefix)]
 if group:
  a=np.vstack(group)
  if prefix in ['SMD','PCB']:a=a[(a[:,0]<6)|(a[:,1]<-63)|(a[:,1]>-5)|(a[:,2]<3)]
  inspect(prefix,a,m)
