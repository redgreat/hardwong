# endgame_batch.py - sequential gated endgame batch: per-net monolithic A* big windows -> validate -> inject -> refresh
import sys, json, math, time, os, pickle, heapq
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
from astroute4 import AStarRouter4
from astcopper import copper_goal_cells, route_to_copper

TMP = r"C:\Users\wangcw\AppData\Local\Temp"
LIVE = TMP+r"\exactcopper_live.json"

def log(m):
    print("[%s] %s" % (time.strftime("%H:%M:%S"),m), flush=True)
    with open(TMP+r"\endgame_batch.log","a",encoding="utf-8") as f:
        f.write("[%s] %s\n" % (time.strftime("%H:%M:%S"),m))

def compress_path(path, layers):
    """compress cell path into segments+layer changes"""
    if len(path)<2: return [],[]
    segs=[]; vias=[]
    def mm(c): return round(c*0.25,3)
    cur_layer = path[0][2]
    run_start = (path[0][0],path[0][1])
    prev = path[0]
    for st in path[1:]:
        cx,cy,li = st
        if li!=cur_layer:
            # layer change at prev position - record via + close segment
            vias.append((mm(prev[0]),mm(prev[1])))
            segs.append((mm(run_start[0]),mm(run_start[1]),mm(prev[0]),mm(prev[1]),layers[cur_layer]))
            cur_layer = li
            run_start = (prev[0],prev[1])
        elif (cx,cy)!=(prev[0]+(1 if cx>prev[0] else -1 if cx<prev[0] else 0), prev[1]+(1 if cy>prev[1] else -1 if cy<prev[1] else 0)):
            pass
        prev = st
    segs.append((mm(run_start[0]),mm(run_start[1]),mm(prev[0]),mm(prev[1]),layers[cur_layer]))
    # merge collinear
    merged=[]
    for s in segs:
        if merged and merged[-1][4]==s[4]:
            lx1,ly1,lx2,ly2,_ = merged[-1]
            dx1 = lx2-lx1; dy1 = ly2-ly1
            dx2 = s[2]-s[0]; dy2 = s[3]-s[1]
            if (dx1*dy2-dy1*dx2)==0 and (abs(lx2-s[0])<0.01 and abs(ly2-s[1])<0.01):
                merged[-1]=(lx1,ly1,s[2],s[3],s[4])
                continue
        merged.append(list(s) if isinstance(s,list) else list(s))
    return merged,vias

# batch configuration: bare-pad nets with endpoint info
NETS = [
    # (net, use copper-goal mode, target layer for copper goal)
    ("/MCU_LTE_RTS", True, "In4.Cu"),
    ("/LTE_RTS_1V8", True, "In4.Cu"),
    ("/BAT_NTC", True, "In4.Cu"),
    ("/CHG_ILIM", True, "In4.Cu"),
]

def main():
    log("ENDGAME BATCH start")
    d = json.load(open(LIVE))
    for net,cgmode,tlayer in NETS:
        log(net+" starting")
        # pad positions
        pads=[p for p in d["pads"] if p["net"]==net]
        if not pads:
            log(net+" no pads - skip"); continue
        # choose the orphan pad: the one with no track endpoint within 0.3mm
        def has_copper(p):
            for t in d["tracks"]:
                if t["net"]!=net: continue
                for ex,ey in ((t["x1"],t["y1"]),(t["x2"],t["y2"])):
                    if math.hypot(ex-p["x"],ey-p["y"])<0.3: return True
            return False
        orphans=[p for p in pads if not has_copper(p)]
        if not orphans:
            log(net+" no orphan pads - skip"); continue
        p0 = orphans[0]
        log(net+" orphan %s-%s at (%.2f,%.2f)" % (p0["ref"],p0["pad"],p0["x"],p0["y"]))
        r = AStarRouter4(LIVE)
        r.trust_start=True
        goals = copper_goal_cells(r,net,tlayer,d)
        log(net+" goal cells %d" % len(goals))
        if not goals:
            log(net+" no goals - skip"); continue
        t0=time.time()
        res,msg = route_to_copper(r,net,(p0["x"],p0["y"]),goals,tlayer,
                                  maxiter=250000,margin_w=30,margin_e=30,margin_n=20,margin_s=60)
        if not res:
            log(net+" ROUTE FAIL "+msg); continue
        log(net+" routed iters%d %.0fs len%d" % (res["iters"],time.time()-t0,len(res["path"])))
        pickle.dump({"net":net,"res":res,"pad":(p0["x"],p0["y"]),"tlayer":tlayer},
                    open(TMP+("\\gapfix_%s.pkl" % net.replace("/","")),"wb"))
        log(net+" pickled - validation/inject pending")
    log("ENDGAME BATCH routing phase done")

if __name__=="__main__":
    main()
