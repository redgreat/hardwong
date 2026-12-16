# routeinject.py - validate + inject pickled A* routes with full exact-copper validation
import sys, json, math, time, pickle, os
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
from exactcheck import ExactCopper

TMP = r"C:\Users\wangcw\AppData\Local\Temp"
KD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad"
BOARD = KD + r"\test_route.kicad_pcb"
LIVE = TMP+r"\exactcopper_live.json"
G = 0.25

def mm(c): return round(c*G,3)

def compress(path, layers):
    """cell path -> (segments, vias). segments: (x1,y1,x2,y2,layer)"""
    if len(path)<2: return [],[]
    segs=[]; vias=[]
    cur = path[0][2]
    rsx,rsy = path[0][0],path[0][1]
    px,py,pl = path[0]
    for st in path[1:]+[(None,None,None)]:
        cx,cy,li = st
        if li!=cur:
            # close run
            segs.append([mm(rsx),mm(rsy),mm(px),mm(py),layers[cur]])
            if li is not None:
                vias.append([mm(px),mm(py)])
                rsx,rsy = px,py
                cur = li
        px,py,pl = cx if cx is not None else px, cy if cy is not None else py, li
        if li is None: break
    # merge collinear consecutive
    merged=[]
    for s in segs:
        if merged and merged[-1][4]==s[4] and abs(merged[-1][2]-s[0])<0.02 and abs(merged[-1][3]-s[1])<0.02:
            dx1 = merged[-1][2]-merged[-1][0]; dy1 = merged[-1][3]-merged[-1][1]
            dx2 = s[2]-s[0]; dy2 = s[3]-s[1]
            if abs(dx1*dy2-dy1*dx2)<0.001:
                merged[-1][2]=s[2]; merged[-1][3]=s[3]
                continue
        merged.append(s)
    # drop degenerate zero-length
    merged=[s for s in merged if math.hypot(s[2]-s[0],s[3]-s[1])>0.01]
    return merged,vias

def validate_route(ec, net, segs, vias, w=0.12, clr=0.13):
    bad=[]
    for s in segs:
        v = ec.check_track(s[0],s[1],s[2],s[3],s[4],w,net,clearance=clr)
        hard=[q for q in v if q[0]!="zone" and q[1]!=net]
        for h in hard: bad.append(("seg",s[4],round(s[0],2),round(s[1],2),str(h)[:60]))
    for vx,vy in vias:
        vv = ec.check_via(vx,vy,net,via_size=0.3,clearance=clr)
        hard=[q for q in vv if q[0]!="zone" and q[1]!=net]
        for h in hard: bad.append(("via","all",round(vx,2),round(vy,2),str(h)[:60]))
    return bad

def inject(net, segs, vias, w=0.12):
    from boardedit import BoardEdit
    be = BoardEdit(BOARD)
    n=0
    for s in segs:
        be.add_track(s[0],s[1],s[2],s[3],s[4],net,w=w)
        n+=1
    for vx,vy in vias:
        be.add_via(vx,vy,net,size=0.3,drill=0.2)
        n+=1
    pcbnew_save = be.board
    import pcbnew
    pcbnew.SaveBoard(BOARD, pcbnew_save)
    return n

def main():
    jobs = sys.argv[1:] or ["CHG_ILIM"]
    for job in jobs:
        pf = TMP+("\\gapfix_%s.pkl" % job.replace("/",""))
        if not os.path.exists(pf):
            print(job+": no pickle - skip", flush=True); continue
        data = pickle.load(open(pf,"rb"))
        net = data["net"]
        path = data["res"]["path"]
        layers = ["F.Cu","In1.Cu","In2.Cu","In3.Cu","In4.Cu","B.Cu"]
        # layer index mapping: batch used ALL6 order same as above
        segs,vias = compress(path,layers)
        print(net+": compressed %d segs %d vias" % (len(segs),len(vias)), flush=True)
        ec = ExactCopper(LIVE)
        bad = validate_route(ec,net,segs,vias)
        print(net+": validation %d violations" % len(bad), flush=True)
        for b in bad[:5]: print("  "+str(b), flush=True)
        if bad:
            print(net+": REJECTED - not injecting", flush=True); continue
        n = inject(net,segs,vias)
        print(net+": INJECTED %d pieces - master saved" % n, flush=True)
    print("ROUTEINJECT DONE", flush=True)

if __name__=="__main__":
    main()
