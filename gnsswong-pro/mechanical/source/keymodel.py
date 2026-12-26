from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.gp import gp_Pnt
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
w=STEPControl_Writer()
def box(x,y,z,a,b,c):w.Transfer(BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),a,b,c).Shape(),STEPControl_AsIs)
box(-2.1,-1.4,.1,4.2,2.8,1.32)
box(-1.25,1.4,.26,2.5,.75,.9)
for x in [-2.28,1.82]:
 for y in [-1.06,.54]:box(x,y,0,.46,.52,.1)
box(-.65,-1.6,0,1.3,.5,.1)
w.Write('Navigator.3dshapes/KMS221G-envelope.step')
