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
for n,x,y in layout.buttons:groups[5].append(cylinder(x,y,14.5,4.7,1.7))
w=STEPControl_Writer()
for x in [pcb,other,battery,lcd,group(groups[4]),group(groups[5])]:w.Transfer(x,STEPControl_AsIs)
f=str((dst/'GNSSWong-portrait.step').resolve());w.Write(f)
print('reimport',bounds(read(f)),flush=True)

