import trimesh as tm, numpy as np,json, itertools
D={n:tm.load_mesh('stl/'+n+'.stl') for n in json.load(open('parts.json'))}
for n,m in D.items():assert m.is_volume and len(m.split())==1,n
def overlap(a,b):return (np.minimum(a.bounds[1],b.bounds[1])-np.maximum(a.bounds[0],b.bounds[0])>.001).all()
for (n,m),(k,l) in itertools.combinations(D.items(),2):
 if not overlap(m,l):continue
 v=tm.boolean.intersection([m,l],engine='manifold').volume
 if v>.0001:print('pair',n,k,round(v,5),flush=True)
T=np.load('tri.npy')*[-1,1,1]
for n,m in D.items():
 a,b=m.bounds
 q=T[(T.max(1)>a+.001).all(1)&(T.min(1)<b-.001).all(1)]
 if n=='tray':
  q=q[(q[:,:,0].min(1)<-38.6)|(q[:,:,0].max(1)>38.6)|(q[:,:,1].max(1)>52.6)|(q[:,:,2].min(1)<-.01)]
  q=q[(q[:,:,1].max(1)>52.6)|(abs(q[:,:,0]).max(1)>32.5)]
 if not len(q):continue
 p=np.unique(np.concatenate([q.reshape(-1,3),q.mean(1)]).round(4),axis=0)
 pts=np.vstack([a for a in np.array_split(p,max(1,len(p)//300)) if len(a)])
 mask=np.hstack([m.contains(a) for a in np.array_split(pts,max(1,len(pts)//300))])
 if mask.any():print('PCB',n,mask.sum(),pts[mask].min(0),pts[mask].max(0),flush=True)
print('finished')
