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
ant=list(solids(read('../../../doc/ADFGP.50A.07.0100C_Web.STEP')))
assert len(ant)==22
ant=transform(group(ant[:20]),33,47,-3.8,-90)
print('antenna',bounds(ant),flush=True)
pcb=transform(read('main.step'),8,6,7.5)
print('pcb',bounds(pcb),flush=True)

other=group([box(72.05,36.2,9.115,19.9,23.6,2.4),box(8.825,47.525,9.115,7.6,7.95,2.6)])
import layout
groups=[[] for _ in range(7)]
def B(n,x,y,z,w,l,h,c,g,a,axis='y'):
 t=gp_Trsf();t.SetRotation(gp_Ax1(gp_Pnt(),gp_Dir(-1,0,0) if axis=='y' else gp_Dir(0,-1,0)),math.radians(a));t.SetTranslationPart(gp_Vec(x,-y,z))
 groups[g].append(box(-w/2,-l/2,-h/2,w,l,h).Moved(TopLoc_Location(t)))
layout.parts(B)
lcd=group(groups[3]);battery=group(groups[2]);other=group([other]+groups[1])
wire=[transform(read('../../source/plug.step'),30,36,10.045,-90)]
t=gp_Trsf()
t.SetRotation(gp_Ax1(gp_Pnt(30,-36,0),gp_Dir(0,0,1)),math.pi)
wire[0]=wire[0].Moved(TopLoc_Location(t))
for a,b in zip(layout.path,layout.path[1:]):
 x,y,z=a
 wire.append(BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,-y,z),gp_Dir(b[0]-x,y-b[1],b[2]-z)),.685,math.dist(a,b)).Shape())
ant=group([ant]+wire)
w=STEPControl_Writer()
for x in [pcb,other,battery,lcd,ant,transform(read("keys.step"),103,20.11,13.4)]:w.Transfer(x,STEPControl_AsIs)
f=str((dst/'GNSSWong-front-nine.step').resolve());w.Write(f)
print('reimport',bounds(read(f)),flush=True)

