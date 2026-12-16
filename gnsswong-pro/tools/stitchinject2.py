# stitchinject2.py - GND plane stitch injection: validate pieces -> inject -> report (refill+oracle external)
import sys, json, math, time
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
from exactcheck import ExactCopper
from microfix import MicroFixer

TMP = r"C:\Users\wangcw\AppData\Local\Temp"
KD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad"
BOARD = KD + r"\test_route.kicad_pcb"

# stitch plan from scan (positions validated barrel-clear)
PLAN = [
    # (island pad, via pos, surface layer, hop needed, hop target desc)
    ("U7-8",   (48.654,15.019), "B.Cu", 1.22),
    ("U16-48", (45.750,35.931), "F.Cu", 0.57),
    ("U16-107",(62.756,19.119), "F.Cu", 1.15),
    ("U15-24", (54.512,48.291), "B.Cu", 1.59),
    ("U9-4",   (49.569,41.238), "B.Cu", 0.91),
    ("U9-5",   (56.983,38.884), "B.Cu", 0.00),
    ("U8-4",   (47.621,38.778), "B.Cu", 0.00),
]

def main():
    import pcbnew
    mf = MicroFixer(TMP+r"\exactcopper_live.json")
    ec = mf.ec
    # for hop-needed islands: find island copper point nearest to via and validate hop
    d = json.load(open(TMP+r"\exactcopper_live.json"))
    pieces = []  # (type, data) to inject
    report=[]
    for padkey,(vx,vy),surf,gap in PLAN:
        # re-validate barrel on current model
        vv = ec.check_via(vx,vy,"GND",via_size=0.3,clearance=0.13)
        hard=[q for q in vv if q[0]!="zone"]
        if hard:
            report.append((padkey,"VIA-BLOCKED "+str(hard[0])[:60])); continue
        if gap<0.01:
            pieces.append(("via",(vx,vy)))
            report.append((padkey,"zero-bridge via ok"))
            continue
        # need hop: find nearest GND fragment copper point belonging to the ISLAND
        # heuristic: scan same-net surface copper within 2mm of via, pick nearest that's NOT main-island
        # (approximation: island copper is within ~2mm of pad, main is far)
        # find the island pad position first
        pp = None
        ref,num = padkey.rsplit("-",1)
        for p in d["pads"]:
            if p["ref"]==ref and str(p["pad"])==num:
                pp=(p["x"],p["y"]); break
        if not pp:
            report.append((padkey,"pad not found")); continue
        # nearest GND copper endpoint on surface layer near pad
        best=None
        for t in d["tracks"]:
            if t["net"]!="GND" or t["layer"]!=surf: continue
            for ex,ey in ((t["x1"],t["y1"]),(t["x2"],t["y2"])):
                dp = math.hypot(ex-pp[0],ey-pp[1])
                dv = math.hypot(ex-vx,ey-vy)
                if dp<2.5 and dv<2.5:
                    if best is None or dv<best[0]:
                        best=(dv,ex,ey)
        if not best:
            # try pad itself as hop target
            tx,ty = pp
        else:
            tx,ty = best[1],best[2]
        hop = mf.scan_hop("GND",(vx,vy),(tx,ty),surf)
        if not hop:
            report.append((padkey,"HOP-BLOCKED to (%.2f,%.2f)"%(tx,ty))); continue
        pieces.append(("via",(vx,vy)))
        for seg in hop:
            pieces.append(("track",(seg[0][0],seg[0][1],seg[1][0],seg[1][1],surf)))
        report.append((padkey,"via+hop ok %d segs" % len(hop)))
    for r in report: print(r[0]+": "+r[1], flush=True)
    npend = len(pieces)
    print("pieces pending injection: %d" % npend, flush=True)
    if npend==0:
        print("nothing to inject", flush=True); return
    # inject
    board = pcbnew.LoadBoard(BOARD)
    gndcode = None
    for ni in range(board.GetNetCount()):
        pass
    netmap = {}
    nets = board.GetNetsByName()
    gndnet = nets.find("GND")
    inj=0
    for kind,data in pieces:
        if kind=="via":
            vx,vy = data
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(vx),pcbnew.FromMM(vy)))
            v.SetWidth(pcbnew.FromMM(0.3))
            v.SetDrill(pcbnew.FromMM(0.2))
            ni = board.GetNetInfo().GetNetItem("GND")
            if ni: v.SetNet(ni)
            v.SetLocked(True)
            board.Add(v)
            inj+=1
        else:
            x1,y1,x2,y2,lay = data
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x1),pcbnew.FromMM(y1)))
            t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x2),pcbnew.FromMM(y2)))
            t.SetWidth(pcbnew.FromMM(0.12))
            t.SetLayer(board.GetLayerID(lay))
            ni = board.GetNetInfo().GetNetItem("GND")
            if ni: t.SetNet(ni)
            t.SetLocked(True)
            board.Add(t)
            inj+=1
    pcbnew.SaveBoard(BOARD, board)
    print("injected %d pieces, master saved" % inj, flush=True)
    print("STITCH INJECT DONE", flush=True)

if __name__=="__main__":
    main()
