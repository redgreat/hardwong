import trimesh as t,numpy as np
g=t.load('board.glb')
T=np.concatenate([m.triangles for m in g.dump() if isinstance(m,t.Trimesh)])[:,:,[0,2,1]]*1000
T=T[:,:,[1,0,2]]*[1,-1,1]+[-37,50,0]
np.save('tri.npy',T.astype('float32'))
