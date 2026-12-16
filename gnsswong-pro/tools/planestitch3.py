# planestitch3.py - modern plane stitcher: singleton pads -> via-bridge to plane zones
import sys, math, json
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew
from exactcheck import ExactCopper, pt_in_poly

BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
MODEL = r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json"

def pk(p): return (round(p.x/1e6,2),round(p.y/1e6,2))
def mm(v): return pcbnew.ToMM(v)

def main():
    board = pcbnew.LoadBoard(BOARD)
    conn = board.GetConnectivity()
    ec = ExactCopper(MODEL)
    plan=[]
    for net in ("+3V3","GND"):
        pads=[]
        for fp in board.GetFootprints():
            for p in fp.Pads():
                if p.GetNetname()==net:
                    pads.append((fp.GetReference()+"-"+str(p.GetPadName()),p))
        # find singleton islands
        islands={}
        for tag,p in pads:
            k=pk(p.GetPosition())
            if any(k in m for m in islands.values()): continue
            items = conn.GetConnectedItems(p)
            members=set(pk(it.GetPosition()) for it in items if type(it).__name__=="PAD")
            members.add(k)
            islands[tag]=members
        sizes = sorted(((len(m),t) for t,m in islands.items()), reverse=True)
        if not sizes: continue
        maincount = sizes[0][0]
        singles = [t for sz,t in sizes[1:] if sz<=2]
        print("%s: %d singleton/small islands to stitch" % (net,len(singles)), flush=True)
        for tag in singles:
            p = [pp for tt,pp in pads if tt==tag][0]
            px,py = mm(p.GetPosition().x),mm(p.GetPosition().y)
            players=[]
            if p.GetLayerSet().Contains(pcbnew.F_Cu): players.append("F.Cu")
            if p.GetLayerSet().Contains(pcbnew.B_Cu): players.append("B.Cu")
            onF = "F.Cu" in players or len(players)==0
            play = "F.Cu" if onF else "B.Cu"
            # scan via positions near pad: barrel must overlap same-net zone on some inner layer
            best=None
            for gx in range(-14,15):
                for gy in range(-14,15):
                    vx,vy = px+gx*0.25, py+gy*0.25
                    dd = math.hypot(vx-px,vy-py)
                    if dd>3.4 or dd<0.45: continue
                    # barrel clear of foreign copper?
                    vv = ec.check_via(vx,vy,net,via_size=0.3,clearance=0.13)
                    bad=[q for q in vv if q[0]!="zone" and q[1]!=net]
                    if bad: continue
                    # does via XY land inside same-net zone on any plane layer?
                    hitlayer=None
                    for z in ec.zones:
                        if z["net"]!=net: continue
                        if z["layer"] not in ("In1.Cu","In2.Cu","In3.Cu","In4.Cu","F.Cu","B.Cu"): continue
                        if z["layer"]==play: continue
                        if pt_in_poly(vx,vy,[tuple(q) for q in z["pts"]]):
                            hitlayer=z["layer"]; break
                    if not hitlayer: continue
                    # pad-to-via surface link clear?
                    vv2 = ec.check_track(px,py,vx,vy,play,0.25,net,clearance=0.13)
                    bad2=[q for q in vv2 if q[0]!="zone" and q[1]!=net]
                    if bad2: continue
                    score = dd
                    if best is None or score<best[0]:
                        best=(score,vx,vy,hitlayer)
            if best:
                plan.append({"net":net,"tag":tag,"pad":(px,py),"via":(best[1],best[2]),"layer":play,"hitlayer":best[3]})
                print("  %s %s: via@(%.2f,%.2f) hits %s" % (net,tag,best[1],best[2],best[3]), flush=True)
            else:
                print("  %s %s: NO clean via site (%.2f,%.2f)" % (net,tag,px,py), flush=True)
    json.dump(plan, open(r"C:\Users\wangcw\AppData\Local\Temp\stitchplan3.json","w"))
    print("PLAN: %d stitches" % len(plan), flush=True)

main()


