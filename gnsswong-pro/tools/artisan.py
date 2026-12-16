# artisan.py - per-net deep diagnostic: islands, missing pads, nearest-approach geometry
import sys, math, json
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew
from exactcheck import ExactCopper

BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
MODEL = r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json"
def pk(p): return (round(p.x/1e6,2),round(p.y/1e6,2))
def mm(v): return pcbnew.ToMM(v)

def segdist(x1,y1,x2,y2,px,py):
    dx,dy=x2-x1,y2-y1; L2=dx*dx+dy*dy
    if L2<1e-12: return math.hypot(px-x1,py-y1),x1,y1
    t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L2))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy)),x1+t*dx,y1+t*dy

def diagnose(net):
    board = pcbnew.LoadBoard(BOARD)
    conn = board.GetConnectivity()
    pads=[]
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname()==net:
                players=[]
                ls = p.GetLayerSet()
                if ls.Contains(pcbnew.F_Cu): players.append("F.Cu")
                if ls.Contains(pcbnew.B_Cu): players.append("B.Cu")
                pads.append({"tag":fp.GetReference()+"-"+str(p.GetPadName()),"obj":p,
                             "pos":(mm(p.GetPosition().x),mm(p.GetPosition().y)),
                             "layers":players})
    if len(pads)<2: print(net+" lt2pads"); return
    # islands
    seen={}; islands=[]
    for i,p in enumerate(pads):
        k=pk(p["obj"].GetPosition())
        if k in seen: continue
        items = conn.GetConnectedItems(p["obj"])
        members=set()
        ntrk=0
        for it in items:
            if type(it).__name__=="PAD": members.add(pk(it.GetPosition()))
            if type(it).__name__=="PCB_TRACK": ntrk+=1
        members.add(k)
        for m in members: seen[m]=len(islands)
        islands.append({"members":members,"ntrk":ntrk,"seed":p})
    islands.sort(key=lambda z:-len(z["members"]))
    print("%s: %d islands" % (net,len(islands)), flush=True)
    main = islands[0]
    mainpads = set()
    for m in main["members"]: mainpads.add(m)
    lost=[]
    for p in pads:
        if pk(p["obj"].GetPosition()) not in mainpads:
            lost.append(p)
    for p in lost:
        print("  LOST %s at (%.2f,%.2f) layers %s" % (p["tag"],p["pos"][0],p["pos"][1],",".join(p["layers"])), flush=True)
    # nearest approach: lost pad pos -> nearest same-net track of main island
    d = json.load(open(MODEL))
    maintrk = [t for t in d["tracks"] if t["net"]==net]
    for p in lost:
        px,py = p["pos"]
        best=None
        for t in maintrk:
            dd,qx,qy = segdist(t["x1"],t["y1"],t["x2"],t["y2"],px,py)
            # exclude tracks that belong to the lost pad's own tiny island - rough heuristic: within 0.3 of pad
            if best is None or dd<best[0]: best=(dd,qx,qy,t["layer"])
        if best:
            print("  nearest copper to %s: %.2fmm at (%.2f,%.2f) %s" % (p["tag"],best[0],best[1],best[2],best[3]), flush=True)

if __name__=="__main__":
    for net in sys.argv[1:]:
        diagnose(net)
