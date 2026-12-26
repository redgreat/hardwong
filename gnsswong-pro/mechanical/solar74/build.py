"""GNSSWong Pro / 74 mm. Run with OCP, from this directory."""
import math,sys,json
from pathlib import Path
sys.path.insert(0,'../source')
from occ27 import *
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox,BRepPrimAPI_MakeCylinder
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.gp import gp_Pnt,gp_Ax1,gp_Dir,gp_Vec,gp_Trsf
Path('stl').mkdir(exist_ok=True)
def move(s,x,y,z,axis=(0,0,1),angle=0):
 t=gp_Trsf();t.SetRotation(gp_Ax1(gp_Pnt(),gp_Dir(*axis)),math.radians(angle));t.SetTranslationPart(gp_Vec(x,y,z));return BRepBuilderAPI_Transform(s,t,False).Shape()
def block(x,y,z,w,h,d,r=0,axis='z'):
 # lower axial coordinate and centred cross section
 if w==h==2*r:s=BRepPrimAPI_MakeCylinder(r,d).Shape()
 else:
  s=BRepPrimAPI_MakeBox(gp_Pnt(-w/2,-h/2,0),w,h,d).Shape()
  if r:
   e=TopExp_Explorer(s,TopAbs_EDGE);f=BRepFilletAPI_MakeFillet(s)
   while e.More():
    a=TopoDS.Edge(e.Current());bb=bounds(a)
    if bb[5]-bb[2]>d*.9:f.Add(r,a)
    e.Next()
   s=f.Shape()
 ax,angle={'x':((1,1,1),120),'y':((1,0,0),-90),'z':((0,0,1),0)}[axis]
 return move(s,x,y,z,ax,angle),f'translate([{x},{y},{z}]) rotate(a={angle},v={list(ax)}) rr({w},{h},{d},{r});'
def op(k,a,*b):
 s=a[0]
 for t in b:s=(BRepAlgoAPI_Cut if k=='difference' else BRepAlgoAPI_Fuse)(s,t[0]).Shape()
 return s,k+'(){'+a[1]+''.join(t[1] for t in b)+'}'
def cut(a,*b):return op('difference',a,*b)
def join(a,*b):return op('union',a,*b)
def cyl(x,y,z,d,h,ax='z'):return block(x,y,z,d,d,h,d/2,ax)
def body(i,z,d):return block(0,-3.5,z,81.6-2*i,119-2*i,d,10-i)
def eased_body(z, depth, edge_z, radius):
 shape, code = body(0,z,depth)
 fillet=BRepFilletAPI_MakeFillet(shape)
 edges=TopExp_Explorer(shape,TopAbs_EDGE)
 while edges.More():
  edge=TopoDS.Edge(edges.Current())
  box=bounds(edge)
  if abs(box[2]-edge_z)<.001 and abs(box[5]-edge_z)<.001:
   fillet.Add(radius,edge)
  edges.Next()
 fillet.Build()
 if not fillet.IsDone():
  raise RuntimeError("Outer shell fillet failed")
 # Use the exported solid's surface so the OpenSCAD and STEP use the same rounds.
 return fillet.Shape(),code
parts={};objects=[]
def add(name,part,color,group='case'):
 s,code=part
 from OCP.gp import gp_Ax2
 mirror=gp_Trsf();mirror.SetMirror(gp_Ax2(gp_Pnt(),gp_Dir(1,0,0)))
 s=BRepBuilderAPI_Transform(s,mirror,True).Shape()
 code='import("stl/'+name+'.stl");' if name in ('tray','bezel') else 'mirror([1,0,0])'+code
 assert BRepCheck_Analyzer(s).IsValid(),name
 BRepMesh_IncrementalMesh(s,.025,False,.22,True)
 writer=StlAPI_Writer();writer.ASCIIMode=False;assert writer.Write(s,'stl/'+name+'.stl')
 parts[name]=[color,group,code];objects.append(s);print(name,flush=True)
ink='202b32';dark='131d23';rubber='35444c';orange='f58029';silver='84979f'
keys=[7.5,-14.5]
posts=[(-34.7,47.7),(-34.7,-47.7),(34.7,31.575),(34.7,-47.8)]
# Rear shell, four pilots and rails around the swollen envelope.
back=cut(eased_body(-16.2,21,-16.2,1.25),body(2.85,-14.8,24))
for x,y in posts:back=join(back,cut(cyl(x,y,-15,4.2,15),cyl(x,y,-8,1.15,9)))
for x,y,w,h in [(-25.4,-17.5,1.6,65),(32.4,-17.5,1.6,65),(3.5,-51.35,55,1.5),(3.5,16.35,55,1.5)]:
 back=join(back,block(x,y,-15,w,h,9,.45))
# Flat on H4 below the rear of the last switch
back=cut(back,block(34.7,-44.9,-3.0,5,3,3.2))
# Narrow gland filled during assembly. Side openings remain below the bond.
groove=cut(body(.7,3.95,1.2),body(2.1,3.85,1.5))
back=cut(back,groove,cyl(-25,51,-.465,7.15,7,'y'))
for y in keys[:2]:back=cut(back,cyl(-42,y,-.8,3.5,7,'x'),block(-40.8,y,-.8,14,8,1.6,3,'x'))
back=cut(back,cyl(18,51,-.8,3.5,7,'y'))
for x in (-25.65,25.65):back=join(back,block(x,-55.6,-15,1.6,1.6,5,.25))
for side in (-1,1):
 for y in (-27,-31,-35,-39):
  x=40.35 if side==1 else -41.35
  back=cut(back,block(x,y,-6.8,1.6,8,1,.72,'x'))
# Bottom USB-C is an enclosure mock. The production board still has its side port.
back=cut(back,block(0,-64,-5,13,7,5.4,2.3,'y'))
back=cut(back,cyl(13.3,-63.2,-5,3.0,2.1,'y'))
solar_seat=block(0,-12.9,-17.65,62,68,1.65,4)
solar_recess=block(0,-12.9,-17.75,59,65,1.50,3.4)
back=cut(join(back,solar_seat),solar_recess)
add('solarCell',block(0,-12.9,-16.85,56.5,62.5,.45,2.8),'1e2939','solar')
add('solarGlass',block(0,-12.9,-17.62,58.5,64.5,.72,3.2),'273f54','solar')
add('bond',cut(body(.8,4,0.8),body(2.0,3.8,1.2)),orange,'seal')
# Front: recessed adhesive lens and relieved grip.
front=cut(eased_body(4.8,9.6,14.4,1.25),body(2.85,4,8.15),block(0,24.66,11.5,55,38,4,2),block(0,24.66,12.75,62.4,46.4,3,4.2))
# sealed front keypad, direct PCB switches
front=cut(front,cyl(0,-42.95,11,20.4,5),*[block(x,-47.77,11,20.8,12.8,5,4.8) for x in (-24,24)])
def rotjoy():
 a,s=block(0,0,1.615,7.45,7.5,1.85,.45)
 return move(a,0,-42.95,0,angle=45),'translate([0,-42.95,0]) rotate([0,0,45]) '+s
add('joystick',rotjoy(),silver,'nav')
add('membrane',block(0,-44,11.65,73,28,.5,4),dark,'nav')
add('stickshaft',cyl(0,-42.95,3.465,3,3.15),ink,'nav')
add('stickCup',cut(cyl(0,-42.95,5.05,4.8,6.6),cyl(0,-42.95,5,3.2,1.7)),ink,'nav')
add('gaiter',join(cyl(0,-42.95,12.15,19.6,2.55),cyl(0,-42.95,14.65,18.4,.55)),dark,'nav')
add('stick',join(cyl(0,-42.95,15.2,11,.62),cyl(0,-42.95,15.8,9.5,.55)),orange,'nav')
for i,x in enumerate([24,-24]):
 add('rod'+str(i),cyl(x,-47.77,3.75,2.4,7.9),dark,'nav')
 add('function'+str(i),join(block(x,-47.77,12.15,20,12,2.65,4.4),block(x,-47.77,14.75,18.9,10.9,.85,4)),dark,'nav')
# Tail module service envelope. The rails key the module before the screws seat.
for x in (-11,11):
 boss=cut(cyl(x,-55.1,-15.2,5.0,7.5),
          cyl(x,-55.1,-11.4,1.65,4.0))
 back=join(back,boss)
# Tray is emitted after the module posts are added.
back=cut(back,block(0,-52.65,-7.7,27.4,14.9,1,1.4))
add('tray',back,ink)
tail_pcb=cut(block(0,-52.65,-7.7,27,14.5,.8,1.4),
             *[cyl(x,-55.1,-7.8,2.2,1.1) for x in (-11,11)])
add('tailUsbPcb',tail_pcb,'176556','module')
add('tailUsbHousing',cut(block(0,-58.25,-6.9,9.04,7.45,3.6,1),
                        block(0,-62.25,-6.28,8.34,2.6,3.65,.75,'y')),
    silver,'module')
add('tailFpcLatch',block(0,-53.3,-8.8,9.7,3.1,1.1,.24),'302728','module')
add('mainFpcLatchStudy',block(34,-28,-2.0,3,9.7,2.0,.25),'302728','module')
add('tailFpcEnvelope',join(block(17,-53,-8.92,39,5.5,.12,.8),
                           block(34,-42,-8.92,5,22,.12,.8)),
    'c99241','module')
# TE reference geometry stays available for the conflict inspection view.
add('tailLTE',block(0,-60.055,-7.3,65,15,.19,.09,'y'),'39656a','rftrial')
add('tailLTEKeepout',block(0,-59.96,-4.8,75,30,.2,0,'y'),'e78b54','allowance')

add('bezel',front,rubber)
add('lens',block(0,24.66,13.05,62,46,1.2,4),'30424a','lens')
add('lensadhesive',cut(block(0,24.66,12.75,61.5,45.5,.30,3.8),block(0,24.66,12.5,56,39,1,2.4)),dark,'seal')
for i,y in enumerate(keys[:2]):
 add('zoom'+str(i),join(cyl(-41,y,-.8,2.5,4,'x'),block(-41,y,-.8,13.7,7.7,.8,2.9,'x')),dark,'soft')
add('powerTop',join(cyl(18,53,-.8,2.5,3.4,'y'),block(18,56,-.8,15,8,.85,3.8,'y')),dark,'soft')
for i,y in enumerate(keys):
 add('zoomSwitchStudy'+str(i),block(-35.8,y,-3.6,3.6,6.2,3.4,.55),
     '667478','module')
add('powerSwitchStudy',block(18,51.1,-3.6,6.2,3.6,3.4,.55),
    '667478','module')
add('cardDoorStudy',cut(block(40.65,1,-2.1,26,8,1.1,2.4,'x'),back),dark,'mock')
plug=join(block(0,-63.8,-5,15,8.6,.8,2.7,'y'),
          block(0,-63.02,-5,12.8,6.8,1.0,2.25,'y'))
# Integral silicone ear, immediately beside the cap on the tail face.
ear=block(10.4,-63.72,-5,8,4.8,.70,1.9,'y')
stem=cyl(13.3,-63.55,-5,2.8,2.02,'y')
add('usbcap',join(plug,ear,stem),dark,'soft')
add('smaSeal',cut(cyl(-25,56,-.465,10,1,'y'),cyl(-25,55.9,-.465,6.45,1.2,'y')),dark,'seal')
add('nut',cut(cyl(-25,57,-.465,9.5,1.8,'y'),cyl(-25,56.8,-.465,6.4,2.2,'y')),'b98b42','mock')
add('cell',block(3.5,-12.4,-14.5,55,65,9.5,3),'a7b5bd','cell')
add('swelling',block(3.5,-12.4,-5,55,65,2,3),'f29143','allowance')
add('tabit',block(0,38.5,-14.6,59,28,.2,1),'d3a044','antenna')
add('display',block(0,24.66,6.13,60,49.5,5.6,.45),dark,'lcd')
add('view',block(0,24.66,11.73,51.94,34.62,.1,.3),'bbc980','lcd')
add('socket',cut(block(0,-10.69,1.615,24.5,6.05,1.85,.3),block(0,-8.95,2.78,19.6,3.8,.44,.1)),'dedbcf','mock')
add('stiffener',block(0,-6.49,2.85,19,8,.30),'d49432','lcd')
# R1.2 centreline, 0.73 vertical, 8 stiffener. Profile lies in YZ.
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
pts=[]
for i in range(17):
 a=i*math.pi/32;pts.append((-.09-1.2*math.sin(a),4.93+1.2*math.cos(a),-math.sin(a),math.cos(a)))
for i in range(17):
 a=i*math.pi/32;pts.append((-2.49+1.2*math.cos(a),4.2-1.2*math.sin(a),-math.cos(a),math.sin(a)))
outline=[(y+k*dx,z+k*dz) for k,seq in [(.065,pts),(-.065,pts[::-1])] for y,z,dx,dz in seq]
poly=BRepBuilderAPI_MakePolygon()
for y,z in outline:poly.Add(gp_Pnt(-9.5,y,z))
poly.Close();s=BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(poly.Wire()).Face(),gp_Vec(19,0,0)).Shape()
add('flex',(s,'translate([-9.5,0,0])rotate(a=120,v=[1,1,1])linear_extrude(19)polygon('+str([list(i) for i in outline])+');'),'dc943b','lcd')
add('lcdfoam',cut(block(0,24.66,11.73,59.6,49,.42,.45),block(0,24.66,11.6,56.2,40,1,2.3)),dark,'seal')
add('pad',block(3.5,-12.4,-14.8,52,62,.3,2),'78878c','seal')
add('antpad',block(0,38.5,-14.8,59,28,.2,1),dark,'seal')
add('mhf',cyl(-7,28,2.87,3.2,1.81),'bf9d69','mock')
# Coaxial cable passage, nominal OD 1.13, radius 3.2
def turn(y,z,start,end):
 pts=[]
 for r,angles in [(3.765,range(start,end+1,3)),(2.635,range(end,start-1,-3))]:
  for a in angles:pts.append([y+r*math.cos(math.radians(a)),z+r*math.sin(math.radians(a))])
 m=BRepBuilderAPI_MakePolygon()
 for yy,zz in pts:m.Add(gp_Pnt(-7.565,yy,zz))
 m.Close()
 return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(m.Wire()).Face(),gp_Vec(1.13,0,0)).Shape(),'translate([-7.565,0,0])rotate(a=120,v=[1,1,1])linear_extrude(1.13)polygon('+str(pts)+');'
add('coax',join(cut(block(-7,38.1,3.985,1.13,20.2,1.13),cyl(-7,28,2.87,3.2,1.81)),turn(48.2,1.35,0,90),block(-7,51.4,-9.95,1.13,1.13,11.3),turn(48.2,-9.95,-90,0),block(-7,44.1,-13.715,1.13,8.2,1.13)),dark,'antenna')
Path('parts.json').write_text(json.dumps(parts))
with open('GNSSWong-Solar74.scad','w') as f:
 print('''// assembly, tray, bezel, button1 .. button6, usbcap, etc.
part="assembly";
$fn=64;
module rr(w,h,d,r){ if(2*r==w && w==h)cylinder(r=r,h=d);else linear_extrude(d)offset(r=r)square([w-2*r,h-2*r],center=true);}''',file=f)
 for n,(col,g,code) in parts.items():
  print('if(part=="'+n+'" || part=="assembly")color("#'+col+'",'+str(.25 if n in ['bezel','lens','swelling'] else 1)+')'+code,file=f)
 print('if(part=="assembly")color("#196858")translate([0,0,0])import("board.stl");',file=f)
if 'step' in sys.argv:
 board=move(read('board.step'),37,50,0,(0,0,1),-90)
 print('board',bounds(board),flush=True)
 w=STEPControl_Writer()
 for item in [board]+[s for s,n in zip(objects,parts) if parts[n][1] not in ('allowance','rftrial')]:w.Transfer(item,STEPControl_AsIs)
 w.Write('GNSSWong-Solar74.step')
 print('reopen',bounds(read('GNSSWong-Solar74.step')))










