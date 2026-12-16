import sys, json
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew
BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
board = pcbnew.LoadBoard(BOARD)
conn = board.GetConnectivity()
def mm(v): return pcbnew.ToMM(v)
def pkey(pos): return (round(mm(pos.x),3), round(mm(pos.y),3))
def island_detail(net):
    pads=[]
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname()==net:
                pads.append({"ref":fp.GetReference(),"pad":p.GetNumber(),"x":mm(p.GetPosition().x),"y":mm(p.GetPosition().y),
                             "layer":"B.Cu" if fp.IsFlipped() else "F.Cu","obj":p})
    if len(pads)<2: return []
    parent=list(range(len(pads)))
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    def union(a,b):
        ra,rb=find(a),find(b)
        if ra!=rb: parent[ra]=rb
    pp=[pkey(p["obj"].GetPosition()) for p in pads]
    for i in range(len(pads)):
        hits=set()
        for it in conn.GetConnectedItems(pads[i]["obj"]):
            if type(it).__name__=="PAD": hits.add(pkey(it.GetPosition()))
        for j in range(i+1,len(pads)):
            if pp[j] in hits: union(i,j)
    isl={}
    for i in range(len(pads)):
        isl.setdefault(find(i),[]).append(i)
    groups = sorted(isl.values(), key=lambda g:-len(g))
    # non-main islands = groups[1:]
    out=[]
    for g in groups[1:]:
        members=[{"ref":pads[i]["ref"],"pad":pads[i]["pad"],"x":round(pads[i]["x"],2),"y":round(pads[i]["y"],2),"layer":pads[i]["layer"]} for i in g]
        out.append(members)
    return out
result={}
for net in ["GND","+3V3","/SYS_RAW","/BAT_PACK","/BAT_NTC","/CHG_ILIM","CHG_STAT_N","/LTE_REG_EN"]:
    det = island_detail(net)
    result[net]=det
    print(net+": "+str(len(det))+" minor islands")
    for members in det[:6]:
        for m in members[:4]:
            print("   ", m["ref"]+"-"+m["pad"], "("+str(m["x"])+","+str(m["y"])+")", m["layer"])
json.dump(result, open(r"C:\Users\wangcw\AppData\Local\Temp\isl_detail.json","w"), indent=1)
print("saved isl_detail.json")

