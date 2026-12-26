from occ27 import *
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopAbs import TopAbs_FACE
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
import json
s=read('plug.step');BRepMesh_IncrementalMesh(s,.015);e=TopExp_Explorer(s,TopAbs_FACE);v=[];f=[]
while e.More():
 face=TopoDS.Face(e.Current());loc=TopLoc_Location();t=BRep_Tool.Triangulation_s(face,loc)
 if t:
  n=len(v)-1
  for j in range(1,t.NbNodes()+1):
   x,y,z=t.Node(j).Transformed(loc.Transformation()).Coord();v.append([30+x,36-z,10.045-y])
  for j in range(1,t.NbTriangles()+1):f.append([i+n for i in t.Triangle(j).Get()])
 e.Next()
json.dump([v,f],open('plug.json','w'))
