import sys
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
import pcbnew
B=r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
b=pcbnew.LoadBoard(B)
L={"F.Cu":pcbnew.F_Cu,"In1.Cu":pcbnew.In1_Cu,"In2.Cu":pcbnew.In2_Cu,"In3.Cu":pcbnew.In3_Cu,"In4.Cu":pcbnew.In4_Cu,"B.Cu":pcbnew.B_Cu}
for z in b.Zones():
    ls=z.GetLayerSet(); names=[n for n,i in L.items() if ls.Contains(i)]
    print("zone %-24s net=%-10s layers=%s rulearea=%s" % (z.GetZoneName(), z.GetNetname(), names, z.GetIsRuleArea()))
