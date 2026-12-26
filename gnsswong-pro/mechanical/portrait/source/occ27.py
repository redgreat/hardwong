from OCP.STEPControl import STEPControl_Reader,STEPControl_Writer,STEPControl_AsIs
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SHELL
def read(f):
 r=STEPControl_Reader();r.ReadFile(f);r.TransferRoots();return r.OneShape()
def bounds(s):
 box=Bnd_Box();BRepBndLib.AddOptimal_s(s,box,False,False);return [round(v,4) for v in box.CornerMin().Coord()+box.CornerMax().Coord()]
def solids(sh):
 e=TopExp_Explorer(sh,TopAbs_SHELL)
 while e.More():
  yield e.Current();e.Next()
if __name__=='__main__':
 s=read('ant27.step')
 for i,u in enumerate(solids(s)):print(i,bounds(u))

