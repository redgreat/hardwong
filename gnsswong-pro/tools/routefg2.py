# routefg2.py - fast A*: BFS-precomputed heuristic field + tight windows + progress log
import sys, math, time, heapq
from collections import deque
sys.stdout.reconfigure(encoding="utf-8")
PLANES = ("In1.Cu","In2.Cu")

def route_fg2(r, net, p1, padlayer, goals, maxiter=400000, weight=1.6,
              margin=10, plane_penalty=1.8, logtag="", extra_seeds=None):
    extra_seeds = extra_seeds or []
    """goals: {(cx,cy):layeridx}. Window = bbox(goals+start) + margin(mm)."""
    layers = r.layers
    G = r.G
    start = (round(p1[0]/G), round(p1[1]/G))
    sli = layers.index(padlayer)
    xs = [g[0] for g in goals]+[start[0]]; ys = [g[1] for g in goals]+[start[1]]
    mc = max(1,int(margin/G))
    minx = max(1, min(xs)-mc); maxx = max(xs)+mc
    miny = max(1, min(ys)-mc); maxy = max(ys)+mc
    W = maxx-minx+1; H = maxy-miny+1
    def idx(cx,cy): return (cy-miny)*W+(cx-minx)
    def inwin(cx,cy): return minx<=cx<=maxx and miny<=cy<=maxy
    # BFS heuristic field: multi-source manhattan distance in cells, blocked-agnostic
    INF = 1<<30
    hf = [INF]*(W*H)
    dq = deque()
    for (gx,gy) in goals:
        if inwin(gx,gy):
            i = idx(gx,gy)
            if hf[i]!=0: hf[i]=0; dq.append((gx,gy))
    while dq:
        cx,cy = dq.popleft()
        d0 = hf[idx(cx,cy)]
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            nx,ny = cx+dx,cy+dy
            if not inwin(nx,ny): continue
            i2 = idx(nx,ny)
            if hf[i2] > d0+1:
                hf[i2] = d0+1; dq.append((nx,ny))
    def hfun(cx,cy):
        if not inwin(cx,cy): return 9999.0
        v = hf[idx(cx,cy)]
        return (v if v<INF else 9999)*G
    openq=[]; gscore={}; came={}
    st=(start[0],start[1],sli)
    gscore[st]=0.0
    heapq.heappush(openq,(hfun(*start)*weight,st))
    for extra in extra_seeds:
        st2=(extra[0],extra[1],extra[2])
        if st2 not in gscore:
            gscore[st2]=0.0
            heapq.heappush(openq,(hfun(extra[0],extra[1])*weight,st2))
    t0=time.time(); it=0; best=None; lastlog=t0
    besth=1e18; besth_it=0; cover_it=0; cover_n=0
    while openq and it<maxiter:
        it+=1
        f,st = heapq.heappop(openq)
        cx,cy,li = st
        g = gscore.get(st)
        if g is None: continue
        hc = hfun(cx,cy)
        if hc < besth-0.05:
            besth=hc; besth_it=it
        if len(gscore) > cover_n + 800:
            cover_n = len(gscore); cover_it = it
        elif it-cover_it > 20000 and it>30000:
            return None,"plateau coverage-stall iter%d cover%d besth%.1f %.0fs"%(it,cover_n,besth,time.time()-t0)
        if (cx,cy) in goals and goals[(cx,cy)]==li:
            best=st; break
        if g > gscore.get(st,1e18)+0.001: continue
        if time.time()-lastlog>30:
            lastlog=time.time()
            print("[rfg2%s] iter%d open%d best-h%.1fmm %.0fs" % (logtag,it,len(openq),hfun(cx,cy),time.time()-t0), flush=True)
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
