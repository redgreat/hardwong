# batch6.py - island-aware copper-goal routing
import sys, json, math, time, pickle, heapq
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
from astroute4 import AStarRouter4
from endgame_batch4 import route_fg
TMP = r"C:\Users\wangcw\AppData\Local\Temp"
LIVE = TMP+r"\exactcopper_live.json"
ALL6 = ["F.Cu","In1.Cu","In2.Cu","In3.Cu","In4.Cu","B.Cu"]
def log(m): print("[%s] %s" % (time.strftime("%H:%M:%S"),m), flush=True)
def tkey(t):
    return "|".join(str(x) for x in (round(t["x1"],3),round(t["y1"],3),round(t["x2"],3),round(t["y2"],3),t["layer"]))

def island_aware_goals(r, net, d, imap, start_island_root):
    """goal cells only from OTHER islands' copper"""
    G=r.G
    info = imap[net]
    excl=set()
    for rkey,isl in info["islands"].items():
        if rkey==start_island_root:
            for tk in isl["tracks"]: excl.add(tk)
    goals={}
    for t in d["tracks"]:
        if t["net"]!=net or t["layer"] not in ALL6: continue
        if tkey(t) in excl: continue
        li = ALL6.index(t["layer"])
        x1,y1,x2,y2 = t["x1"],t["y1"],t["x2"],t["y2"]
        ln = math.hypot(x2-x1,y2-y1)
        steps = max(2,int(ln/(G*0.8)))
        for i in range(steps+1):
            x = x1+(x2-x1)*i/steps; y = y1+(y2-y1)*i/steps
            for ddx in (-1,0,1):
                for ddy in (-1,0,1):
                    cx,cy = round(x/G)+ddx,round(y/G)+ddy
                    if (cx,cy) in goals: continue
                    if r.cell_clear(cx,cy,t["layer"],net):
                        goals[(cx,cy)]=li
    return goals

d = json.load(open(LIVE))
imap = json.load(open(TMP+r"\islandmap2.json"))
JOBS = [
    ("/CHG_SW2","C15","2","1"),
    ("/SYS_RAW","C29","1","17"),
]
for net,ref,num,sroot in JOBS:
    if net not in imap: log(net+" not in islandmap"); continue
    pads=[p for p in d["pads"] if p["net"]==net]
    p0 = None
    for p in pads:
        if p["ref"]==ref and str(p["pad"])==num: p0=p
    if not p0: log(net+" pad missing"); continue
    padlayer = "B.Cu" if p0.get("back") else "F.Cu"
    r = AStarRouter4(LIVE, grid=0.125, layers=ALL6)
    goals = island_aware_goals(r,net,d,imap,sroot)
    log(net+" island-aware goals%d" % len(goals))
    if not goals: log(net+" no goals"); continue
    t0=time.time()
    res,msg = route_fg(r,net,(p0["x"],p0["y"]),padlayer,goals,maxiter=300000)
    if res:
        log(net+" ROUTED iters%d %.0fs len%d" % (res["iters"],time.time()-t0,len(res["path"])))
        pickle.dump({"net":net,"res":res,"pad":(p0["x"],p0["y"]),"padlayer":padlayer,"grid":0.125},
                    open(TMP+("\\b6_%s.pkl" % net.replace("/","")),"wb"))
    else:
        log(net+" FAIL "+msg)
log("BATCH6 DONE")
