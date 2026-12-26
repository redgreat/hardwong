import numpy as np,pickle
g=pickle.load(open('main.p','rb'))
for name,x,y,u,v in [('stiffener',41.9,50.76,60.9,55.76),('bend',41.9,48.36,60.9,50.76),('lcd',21.4,-1.14,81.4,48.36),('keys',83,2,119,54)]:
 top=0
 for parts in g.values():
  for p,f in parts:
   a=p[:,[0,2,1]]+[8,6,7.5]
   if a[:,0].min()>u or a[:,0].max()<x or a[:,1].min()>v or a[:,1].max()<y:continue
   t=a[f];mask=(t[:,:,0].max(1)>=x)&(t[:,:,0].min(1)<=u)&(t[:,:,1].max(1)>=y)&(t[:,:,1].min(1)<=v)
   if mask.any():top=max(top,t[mask,:,2].max())
 print(name,round(top,4))
