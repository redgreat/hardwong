import math
buttons=[('MENU',89,47),('UP',89,28),('BACK',89,9),('LEFT',101,41),('OK',101,28),('RIGHT',101,15),('DOWN',113,28)]
def parts(emit):
 def place(n,x,y,z,w,l,h,col,g,a,axis='y'):
  emit(n,x,y,z,w,l,h,col,g,a,axis)
 def B(n,x,y,z,w,l,h,col,g,a,axis='y'):
  place(n,51.4+y-48.11,59.95-x+40.225,z-.8,l,w,h,col,g,-a,'y')
 def solid(n,x,y,z,w,l,h,c,g):
  place(n,x+w/2,y+l/2,z+h/2,w,l,h,c,g,0)
 solid('955565',44,18,-10.5,65,55,9.5,'9faeb8',2)
 solid('reserve',44,18,-1,65,55,2,'f8934730',2)
 solid('TABIT study',8,8,-10.5,28,59,.2,'bd7828',4)
 solid('membrane',83,2,14,36,52,.5,'172c3f',5)
 for n,x,y in [('POWER',91,74),('ZOOM+',92,-4),('ZOOM-',106,-4)]:
  solid(n,x-5,y,7,10,2,5,'df8347',5)
 def rect(n,x,y,z,w,l,h,col='7896aa35',g=0):
  B(n,x+w/2,y+l/2,z+h/2,w,l,h,col,g,0)

 rect('J8 base',39.165,36.51,9.915,5.25,23.2,1.235,'474f55',1)
 for y in [36.51,57.81]:rect('J8 rail',39.165,y,11.15,5.25,1.9,.665,'474f55',1)
 rect('J8 latch',39.165,38.41,11.49,5.25,19.4,.325,'333333',1)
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

