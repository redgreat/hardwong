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
 rect('955565',43,18,-10.5,65,55,9.5,'9faeb8',2)
 rect('reserve',43,18,-1,65,55,2,'f8934730',2)
 rect('J8 base',96.94,34,9.115,5.25,23.2,1.235,'474f55',1)
 for y in [34,55.3]:rect('J8 rail',96.94,y,10.35,5.25,1.9,.665,'474f55',1)
 rect('J8 latch',96.94,35.9,10.69,5.25,19.4,.325,'333333',1)
 x,y,z=61.5,18,14.4
 rect('OEM tail open',x-12.5,y+20.5,z+.02,12.5,19,.28,'e59127',3)
 for j in range(18):rect('LCD '+str(j+1),x-12.5,y+21.2+j,z,3,.6,.02,'ffda70',3)
 rect('COG',x,y,z,49.5,60,5.6,'203644',3)
 rect('AA',x+3.94,y+4.03,z+5.6,34.62,51.94,.01,'bccf87',3)
