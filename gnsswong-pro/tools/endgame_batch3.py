# endgame_batch3.py - surface-seeded copper-goal routing
import sys, json, math, time, pickle, heapq
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
from astroute4 import AStarRouter4
from astcopper import copper_goal_cells

TMP = r"C:\Users\wangcw\AppData\Local\Temp"
LIVE = TMP+r"\exactcopper_live.json"
ALL6 = ["F.Cu","In1.Cu","In2.Cu","In3.Cu","In4.Cu","B.Cu"]
PLANES = {"In1.Cu","In2.Cu"}

def log(m): print("[%s] %s" % (time.strftime("%H:%M:%S"),m), flush=True)

def route6s(r, net, p1, padlayer, goals, tlayer_set, maxiter=300000, weight=2.2,
            margin_w=30, margin_e=30, margin_n=20, margin_s=60, plane_penalty=1.8):
    """surface-seeded multi-layer-goal A*: start ONLY on padlayer; goals span multiple target layers"""
    layers = r.layers
    G=r.G
    start=(round(p1[0]/G),round(p1[1]/G))
    sli = layers.index(padlayer)
    xs=[g[0] for g in goals]; ys=[g[1] for g in goals]
    minx=max(1,min(min(xs),start[0])-margin_w); maxx=min(int(104/G),max(max(xs),start[0])+margin_e)
    miny=max(1,min(min(ys),start[1])-margin_n); maxy=min(int(62/G),max(max(ys),start[1])+margin_s)
    def inwin(cx,cy): return minx<=cx<=maxx and miny<=cy<=maxy
    goalkeys = list(goals.keys())[:250]
    def hfun(cx,cy):
        best=1e9
        for gx,gy in goalkeys:
            dd = abs(cx-gx)+abs(cy-gy)
            if dd<best: best=dd
        return best*G
    openq=[]; gscore={}; came={}
    st=(start[0],start[1],sli)
    gscore[st]=0
    heapq.heappush(openq,(hfun(*start)*weight,st))
    t0=time.time(); it=0; best=None
    while openq and it<maxiter:
        it+=1
        if it%50000==0: log(net+" iter%d %.0fs" % (it,time.time()-t0))
        f,st = heapq.heappop(openq)
        cx,cy,li = st
        g = gscore.get(st)
        if g is None: continue
        if li in tlayer_set and (cx,cy) in goals and goals[(cx,cy)]==li:
            best=st; break
        if g > gscore.get(st,1e18)+0.001: continue
        lay = layers[li]
        stepmul = plane_penalty if lay in PLANES else (1.2 if lay in ("F.Cu","B.Cu") else 1.0)
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            nx,ny = cx+dx,cy+dy
            if not inwin(nx,ny): continue
            if not r.cell_clear(nx,ny,lay,net): continue
            nst=(nx,ny,li)
            ng = g+G*stepmul
            if ng < gscore.get(nst,1e18)-1e-9:
                gscore[nst]=ng; came[nst]=st
                heapq.heappush(openq,(ng+hfun(nx,ny)*weight,nst))
        if r.via_clear(cx,cy,net):
            for lj in range(len(layers)):
                if lj==li: continue
                nst=(cx,cy,lj)
                ng = g+1.0
                if ng < gscore.get(nst,1e18)-1e-9:
                    gscore[nst]=ng; came[nst]=st
                    heapq.heappush(openq,(ng+hfun(cx,cy)*weight,nst))
    if not best: return None,"no path iter%d %.0fs" % (it,time.time()-t0)
    path=[]
    st=best
    while st in came:
        path.append(st); st=came[st]
    path.append(st); path.reverse()
    return {"path":path,"iters":it,"elapsed":time.time()-t0},"ok"

def copper_goals_all_layers(r, net, d):
    """goal cells across ALL layers: (cx,cy)->layerindex enterable on the layer where copper sits"""
    G=r.G
    goals={}
    for t in d["tracks"]:
        if t["net"]!=net: continue
        layer = t["layer"]
        if layer not in ALL6: continue
        li = ALL6.index(layer)
        x1,y1,x2,y2 = t["x1"],t["y1"],t["x2"],t["y2"]
        ln = math.hypot(x2-x1,y2-y1)
        steps = max(2,int(ln/0.1))
        for i in range(steps+1):
            x = x1+(x2-x1)*i/steps; y = y1+(y2-y1)*i/steps
            for ddx in (-1,0,1):
                for ddy in (-1,0,1):
                    cx,cy = round(x/G)+ddx,round(y/G)+ddy
                    if (cx,cy) in goals: continue
                    if r.cell_clear(cx,cy,layer,net):
                        goals[(cx,cy)]=li
    # vias of same net are also attach points (barrel touches all layers) - skip for now
    return goals

NETS = [("/LTE_RTS_1V8","B.Cu"),("/BAT_NTC","B.Cu"),("/MCU_LTE_RTS","B.Cu")]
d = json.load(open(LIVE))
for net,padlayer in NETS:
    log(net+" surface-seeded attempt")
    pads=[p for p in d["pads"] if p["net"]==net]
    def has_copper(p):
        for t in d["tracks"]:
            if t["net"]!=net: continue
            for ex,ey in ((t["x1"],t["y1"]),(t["x2"],t["y2"])):
                if math.hypot(ex-p["x"],ey-p["y"])<0.3: return True
        return False
    orphans=[p for p in pads if not has_copper(p)]
    if not orphans: log(net+" no orphan"); continue
    p0 = orphans[0]
    r = AStarRouter4(LIVE, layers=ALL6)
    goals = copper_goals_all_layers(r,net,d)
    tls = set(goals.values())
    log(net+" goals%d layers%s" % (len(goals),str(tls)))
    if not goals: log(net+" no goals"); continue
    t0=time.time()
    res,msg = route6s(r,net,(p0["x"],p0["y"]),padlayer,goals,tls)
    if res:
        log(net+" ROUTED iters%d %.0fs len%d" % (res["iters"],time.time()-t0,len(res["path"])))
        pickle.dump({"net":net,"res":res,"pad":(p0["x"],p0["y"]),"padlayer":padlayer},
                    open(TMP+("\\gapfix_%s.pkl" % net.replace("/","")),"wb"))
    else:
        log(net+" FAIL "+msg)
log("BATCH3 DONE")
