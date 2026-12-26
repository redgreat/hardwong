import math
def route(d):
 a=(22.3,36,10.63)
 out=[a]
 for p,q,r in [((10,36,10.63),(0,36,10.63),(0,47,10.63)),((0,d,10.63),(0,d,-2.315),(0,47,-2.315)),((0,23,-2.315),(5,19,-2.315),(14.2344,28.2344,-2.315))]:
  s=out[-1]
  for j in range(1,21):
   t=j/20;u=1-t
   out.append(tuple(u**3*x+3*t*u*u*y+3*t*t*u*z+t**3*w for x,y,z,w in zip(s,p,q,r)))
 return out
def length(a):return 7.7+sum(math.dist(p,q) for p,q in zip(a,a[1:]))
lo,hi=48,80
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
 rect('955565',62,20.61,-10.5,65,55,9.5,'9faeb8',2)
 rect('reserve',62,20.61,-1,65,55,2,'f8934730',2)
 rect('J8 base',39.165,36.51,9.915,5.25,23.2,1.235,'474f55',1)
 for y in [36.51,57.81]:rect('J8 rail',39.165,y,11.15,5.25,1.9,.665,'474f55',1)
 rect('J8 latch',39.165,38.41,11.49,5.25,19.4,.325,'333333',1)
 rect('J8 riser study',38.6,35.51,9.115,5.815,25.2,.8,'27736a',1)
 x,y=51.815,18.11
 rect('stiffener',41.415,38.61,11.17,8,19,.28,'e59127',3)
 for j in range(18):rect('LCD '+str(j+1),41.415,39.31+j,11.15,3,.6,.02,'ffda70',3)
 r=1.2
 z=11.3+2*r+4.5-math.pi*r
 for j in range(32):
  a=(j+.5)*math.pi/32
  u,v=(49.415+r*math.sin(a),11.3+r*(1-math.cos(a))) if j<16 else (51.815-r*math.sin(a),z-r*(1+math.cos(a)))
  B('flex',u,48.11,v,r*math.pi/32+.001,19,.15,'e59127',3,math.degrees(min(a,math.pi-a)),'x')
 rect('rise',50.54,38.61,12.5,.15,19,4.5-math.pi*r,'e59127',3)
 rect('COG',x,y,z,49.5,60,5.6,'203644',3)
 rect('AA',x+3.94,y+4.03,z+5.6,34.62,51.94,.01,'bccf87',3)
