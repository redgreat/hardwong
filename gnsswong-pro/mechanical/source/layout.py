import math
def route(d):
 a=(37.7,36,10.63);b=(d,50,13.85);c=(d-12,77,13.85);e=(18,77,14);f=(11.2344,62.7656,19.015)
 out=[a]
 for p,q,r in [((d-4,36,10.63),(d,40,13.85),b),((d,64,13.85),(d,77,13.85),c),((d-18,77,13.85),(19,77,13.85),e),((6,77,14),(6,68,19.015),f)]:
  s=out[-1]
  for j in range(1,21):
   t=j/20;u=1-t
   out.append(tuple(u**3*x+3*t*u*u*y+3*t*t*u*z+t**3*w for x,y,z,w in zip(s,p,q,r)))
 return out
def length(a):return 7.7+sum(math.dist(p,q) for p,q in zip(a,a[1:]))
lo,hi=43,53
for i in range(30):
 d=(lo+hi)/2
 if length(route(d))<100:lo=d
 else:hi=d
path=route(d)
print('coax',d,length(path),min(x for x,y,z in path))
def parts(B):
 # box center, dimensions and angle measured in drawing YZ plane
 def rect(n,x,y,z,w,l,h,col='7896aa35',g=0):
  B(n,x+w/2,y+l/2,z+h/2,w,l,h,col,g,0)

 def shell(x,y,z,w,l,h):rect('shell',x,y,z,w,l,h)
 # Main deck; rear pack sits behind it.
 shell(0,0,1.6,165,68,.4)
 shell(109,68,1.6,56,10,.4)
 shell(0,0,2,107,2,32)
 shell(107,0,2,58,2,15.5)
 shell(163,2,2,2,76,15.5)
 shell(0,2,2,2,10,32);shell(0,24,2,2,42,32)
 shell(0,66,10.6,57,16,1.4);shell(0,80,12,57,2,22)
 shell(0,66,12,2,14,22);shell(55,68,12,2,12,22)
 shell(57,66,10.6,48,2,23.4)
 shell(105,0,17.5,2,68,16.5)
 shell(105,66,10.6,4,2,6.9)
 shell(109,66,2,2,10,15.5);shell(109,76,2,54,2,15.5)
 for x,w in [(0,26.4),(40.4,1.4),(103.3,5.7)]+[(45.8+i*11.5,7.5) for i in range(5)]:shell(x,66,2,w,2,8.6)
 shell(26.4,66,9.5,14,2,1.1);shell(41.8,66,8,61.5,2,2.6)
 for i in range(6):
  x=43.8+i*11.5
  shell(x-2,66,2,4,2,3.4)
  rect('key '+str(i+1),x-3.6,68,4.45,7.2,1.5,4.5,'ec9037')
  rect('stem',x-.95,63.55,6.34,1.9,4.45,.72,'e59948')
 rect('USB stopper',26.7,65,2.2,13.4,3,7.1,'38828c')
 rect('USB cap',25.8,68,1.5,15.2,1.5,8.6,'399597')
 shell(62,15,-12,71,61,2)
 shell(62,15,-10,2,61,11.6);shell(131,15,-10,2,61,11.6)
 shell(64,15,-10,67,2,11.6);shell(64,74,-10,67,2,11.6)
 shell(62,68,1.6,47,8,.4)
 rect('955565',65,18,-9.5,65,55,9.5,'becbd2',2)
 rect('expansion reserve',65,18,0,65,55,1.5,'ff844830',2)
 # J8 bottom contact. Split into base, jaws and latch to expose the entry slot.
 rect('J8 base',96.94,34,9.115,5.25,23.2,1.235,'474f55',1)
 for y in [34,55.3]:rect('J8 rail',96.94,y,10.35,5.25,1.9,.665,'474f55',1)
 rect('J8 latch',96.94,35.9,10.69,5.25,19.4,.325,'333333',1)
 rect('OEM tail',99.19,36.1,10.37,12.5,19,.28,'e59127',3)
 for j in range(18):rect('LCD '+str(j+1),99.19,36.8+j,10.35,3,.6,.02,'ffda70',3)
 rect('COG',111.69,15.6,10.35,49.5,60,5.6,'203644',3)
 rect('AA',115.63,19.63,15.95,34.62,51.94,.01,'bccf87',3)
 for x,y,w,l in [(107,0,6.59,78),(152.29,0,12.71,78),(113.59,0,38.7,17.6),(113.59,73.6,38.7,4.4)]:
  rect('display bezel',x,y,17.5,w,l,2,'95dded38',6)
