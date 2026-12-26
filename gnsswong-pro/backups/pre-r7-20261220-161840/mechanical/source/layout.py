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
 for x,w in [(0,26.4),(40.4,1.4),(103.3,50.7)]+[(45.8+i*11.5,7.5) for i in range(5)]:
  rect('rim',x,80,2,w,2,32)
 rect('USB header',26.4,80,9.5,14,2,24.5)
 rect('key header',41.8,80,8,61.5,2,26)
 for i in range(6):
  x=43.8+i*11.5
  rect('key sill',x-2,80,2,4,2,3.4)
  rect('side membrane '+str(i+1),x-3.6,82,4.45,7.2,1.5,4.5,'ec9037')
  rect('direct side stem',x-.95,63.55,6.34,1.9,18.45,.72,'e59948')
  for a in (66,76):
   for b in (-1.65,1.15):rect('guide',x+b,a,2,.5,2,5.35)
 rect('USB stopper',26.7,78,2.2,13.4,4,7.1,'38828c')
 rect('USB cap',25.8,82,1.5,15.2,1.5,8.6,'399597')
 for x in [25.6,40.4]:rect('USB guide',x,65,2,.8,15,7.5)
 rect('USB roof',26.4,65,9.5,14,15,.8)
 rect('OEM tail open',56.5,38.5,26.52,12.5,19,.28,'e59127',3)
 for j in range(18):rect('Pin '+str(j+1),56.5,39.2+j,26.50,3,.6,.02,'ffda70',3)
