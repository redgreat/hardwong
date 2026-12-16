# astcopper.py - A* variant routing pad->any-point-along-target-copper (multi-goal)
import sys, math, time, heapq, json
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
from astroute4 import AStarRouter4

def copper_goal_cells(r, net, layer, d, pad_exclude=None):
    """collect enterable cells along same-net copper segments on layer"""
    G=r.G
    goals={}
    for t in d["tracks"]:
        if t["net"]!=net or t["layer"]!=layer: continue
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
                        goals[(cx,cy)]=True
    return goals

def route_to_copper(r, net, p1, goals, tlayer, maxiter=200000, weight=2.2,
                    margin_w=10, margin_e=10, margin_n=10, margin_s=10,
                    surf_cost=2, via_cost=6):
    """A* from p1 to nearest goal cell on target layer. goals: dict (cx,cy)->True"""
    layers = r.layers
    G=r.G
    tli = layers.index(tlayer)
    start=(round(p1[0]/G),round(p1[1]/G))
    xs=[g[0] for g in goals]; ys=[g[1] for g in goals]
    minx=min(min(xs),start[0])-margin_w; maxx=max(max(xs),start[0])+margin_e
    miny=min(min(ys),start[1])-margin_n; maxy=max(max(ys),start[1])+margin_s
    minx=max(1,minx); miny=max(1,miny)
    maxx=min(int(104/G),maxx); maxy=min(int(62/G),maxy)
    def inwin(cx,cy): return minx<=cx<=maxx and miny<=cy<=maxy
    # heuristic: distance to nearest goal (coarse - use bounding center + caching)
    goalkeys = list(goals.keys())
    def hfun(cx,cy):
        best=1e9
        for gx,gy in goalkeys[:200]:
            dd = abs(cx-gx)+abs(cy-gy)
            if dd<best: best=dd
        return best*G
    NL=len(layers)
    openq=[]; gscore={}; came={}
    trust = getattr(r,"trust_start",False)
    pushed=0
    for li in range(NL):
        if trust or r.cell_clear(start[0],start[1],layers[li],net):
            st=(start[0],start[1],li)
            gscore[st]=0
            heapq.heappush(openq,(hfun(*start)*weight,st))
            pushed+=1
    if not pushed: return None,"start cells blocked"
    t0=time.time(); it=0; best=None
    while openq and it<maxiter:
        it+=1
        f,st = heapq.heappop(openq)
        cx,cy,li = st
        g = gscore.get(st)
        if g is None: continue
        if li==tli and (cx,cy) in goals:
            best=st; break
        if g > gscore.get(st,1e18)+0.001: continue
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            nx,ny = cx+dx,cy+dy
            if not inwin(nx,ny): continue
            if not r.cell_clear(nx,ny,layers[li],net): continue
            step = G
            if layers[li] in ("F.Cu","B.Cu"): step *= (1+surf_cost*0.1)
            nst=(nx,ny,li)
            ng = g+step
            if ng < gscore.get(nst,1e18)-1e-9:
                gscore[nst]=ng; came[nst]=st
                heapq.heappush(openq,(ng+hfun(nx,ny)*weight,nst))
        # via transitions
        if r.via_clear(cx,cy,net):
            for lj in range(NL):
                if lj==li: continue
                nst=(cx,cy,lj)
                ng = g+via_cost*G*4
                if ng < gscore.get(nst,1e18)-1e-9:
                    gscore[nst]=ng; came[nst]=st
                    heapq.heappush(openq,(ng+hfun(cx,cy)*weight,nst))
    if not best: return None,"no path iter%d %.0fs" % (it,time.time()-t0)
    # reconstruct
    path=[]
    st=best
    while st in came:
        path.append(st)
        st=came[st]
    path.append(st)
    path.reverse()
    return {"path":path,"iters":it,"elapsed":time.time()-t0},"ok"

if __name__=="__main__":
    r = AStarRouter4(r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json")
    r.trust_start=True
    d = json.load(open(r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json"))
    net="/MCU_LTE_RTS"; pad=(55.4,39.75)
    print(net+" copper-goal routing test...", flush=True)
    goals = copper_goal_cells(r,net,"In4.Cu",d)
    print("goal cells: %d" % len(goals), flush=True)
    t0=time.time()
    res,msg = route_to_copper(r,net,pad,goals,"In4.Cu",maxiter=120000)
    if res:
        print(net+": ROUTED iters%d %.1fs pathlen%d" % (res["iters"],time.time()-t0,len(res["path"])), flush=True)
        import pickle
        pickle.dump({"net":net,"res":res,"p1":pad}, open(r"C:\Users\wangcw\AppData\Local\Temp\gapfix_mculte.pkl","wb"))
        print("pickled", flush=True)
    else:
        print(net+": FAIL %s" % msg, flush=True)
    print("COPPERAST DONE", flush=True)
