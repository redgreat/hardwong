from occ27 import *
from OCP.gp import gp_Pnt,gp_Ax1,gp_Dir,gp_Ax2,gp_Vec,gp_Trsf
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox,BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.TopoDS import TopoDS_Compound
from OCP.BRep import BRep_Builder
from OCP.TopLoc import TopLoc_Location
from pathlib import Path
import math,sys
dst=Path(sys.argv[1])
def transform(shape,x,y,z,angle=0):
 t=gp_Trsf();t.SetRotation(gp_Ax1(gp_Pnt(),gp_Dir(1,0,0)),math.radians(angle));t.SetTranslationPart(gp_Vec(x,-y,z));return shape.Moved(TopLoc_Location(t))
def box(x,y,z,w,l,h):return BRepPrimAPI_MakeBox(gp_Pnt(x,-y-l,z),w,l,h).Shape()
def cylinder(x,y,z,r,h):return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,-y,z),gp_Dir(0,0,1)),r,h).Shape()
def group(items):
 c=TopoDS_Compound();b=BRep_Builder();b.MakeCompound(c)
 for item in items:b.Add(c,item)
 return c
ant=list(solids(read('../../doc/ADFGP.50A.07.0100C_Web.STEP')))
assert len(ant)==22
ant=transform(group(ant[:20]),30,44,20.5,90)
print('antenna',bounds(ant),flush=True)
pcb=transform(read('final27.step'),8,6,7.5)
print('pcb',bounds(pcb),flush=True)
rear=[box(0,0,0,154,82,2),box(0,0,2,154,2,32),box(152,2,2,2,78,32),box(0,2,2,2,10,32),box(0,24,2,2,56,32)]
for x,y in [(2.3,2.3),(97.7,2.3),(18.425,55.1),(97.8,48.45)]:rear.append(cylinder(x+8,y+6,2,1.5,5.5))
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
hole=BRepAlgoAPI_Common(cylinder(138,44,31,6.8,7),box(128,34,31,16.1,20,7)).Shape()
boss=BRepAlgoAPI_Cut(cylinder(138,44,32.3,10,1.7),hole).Shape()
lid=BRepAlgoAPI_Cut(box(0,0,34,154,82,2),hole).Shape()
seal=BRepAlgoAPI_Cut(cylinder(138,44,36,8.4,.5),cylinder(138,44,35.9,6.85,.7)).Shape()
lid=BRepAlgoAPI_Cut(lid,box(70.9,20,33,38.7,56,4)).Shape()
switch=transform(read('ipr1sad2.stp'),138,44,19.6,90)
print('switch',bounds(switch),flush=True)
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
for part in (lid,boss,seal):
 co=BRepAlgoAPI_Common(switch,part).Shape()
 g=GProp_GProps();BRepGProp.VolumeProperties_s(co,g)
 print('SW7 overlap mm3',g.Mass(),flush=True)
lid=group([lid,boss,seal])
lcd=group([box(69,18,26.5,49.5,60,5.6),box(72.94,22.03,32.1,34.62,51.94,.01)])
other=group([box(72.05,36.2,9.115,19.9,23.6,2.4),box(8.825,47.525,9.115,7.6,7.95,2.6),box(46,55.5,9.115,24,5,2.5)])
battery=box(59,19,15,65,55,9.5)

import layout
flex=[]
def B(n,x,y,z,w,l,h,c,g,a,axis='y'):
 t=gp_Trsf();t.SetRotation(gp_Ax1(gp_Pnt(),gp_Dir(-1,0,0) if axis=='y' else gp_Dir(0,-1,0)),math.radians(a));t.SetTranslationPart(gp_Vec(x,-y,z))
 (flex if g==3 else rear).append(box(-w/2,-l/2,-h/2,w,l,h).Moved(TopLoc_Location(t)))
layout.parts(B)
lcd=group([lcd]+flex)
wire=[transform(read('plug.step'),30,36,10.045,-90)]
for a,b in zip(layout.path,layout.path[1:]):
 x,y,z=a
 wire.append(BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,-y,z),gp_Dir(b[0]-x,y-b[1],b[2]-z)),.685,math.dist(a,b)).Shape())
ant=group([ant]+wire)
w=STEPControl_Writer()
for x in [group(rear),pcb,other,battery,lcd,ant,switch,lid]:w.Transfer(x,STEPControl_AsIs)
f=str((dst/'GNSSWong-Pro-fit.step').resolve());w.Write(f)
print('reimport',bounds(read(f)),flush=True)

