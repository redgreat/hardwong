import trimesh as t,numpy as np
g=t.load('board.glb')
T=np.concatenate([m.triangles for m in g.dump() if isinstance(m,t.Trimesh)])[:,:,[0,2,1]]*1000
T=T[:,:,[1,0,2]]*[1,-1,1]+[-37,50,0]
np.save('tri.npy',T.astype('float32'))
for name,x,y,u,v in [('USB',-1,19,39,30),('key',33,10,40,17),('bat',-24,-51,31,14),('SMA',-31,52,-20,66)]:
 q=T[(T[:,:,0].max(1)>x)&(T[:,:,0].min(1)<u)&(T[:,:,1].max(1)>y)&(T[:,:,1].min(1)<v)&(T[:,:,2].min(1)<-.12)]
 if len(q):print(name,q.min((0,1)),q.max((0,1)))
for name,x,y,u,v in [('USB',35,19,39,30),('key',35,10,40,17),('SMA',-31,52,-20,66)]:
 q=T[(T[:,:,0].min(1)>x)&(T[:,:,0].max(1)<u)&(T[:,:,1].min(1)>y)&(T[:,:,1].max(1)<v)&(T[:,:,2].min(1)<-.12)]
 if len(q):print(name,q.min((0,1)),q.max((0,1)))

