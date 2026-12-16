# planestitch2.py - consolidated post-round4 plane stitch tool - INJECT STAGE APPENDED
import sys, os, json, math, heapq
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
from exactcheck import ExactCopper, pt_in_poly, seg_pt_dist

TMP = r"C:\Users\wangcw\AppData\Local\Temp"
KD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad"
BOARD = KD + r"\test_route.kicad_pcb"
GRID = 0.0625

def poly_contains(pts,x,y): return pt_in_poly(x,y,[tuple(p) for p in pts])

def micro_route(ec, net, fragpolys, vx, vy, layer, padpos):
    """reverse A* from via cell to any fragment cell. free inside any same-net copper."""
    px,py = padpos
    cx,cy=(px+vx)/2,(py+vy)/2
    hw = max(abs(vx-px),abs(vy-py))/2 + 2.2
    x0,y0 = cx-hw, cy-hw
    nx = int(2*hw/GRID)+1; ny = nx
    if nx*ny > 200000: return None,"window too big"
    def c2w(ix,iy): return (x0+ix*GRID, y0+iy*GRID)
    def w2c(x,y): return (int(round((x-x0)/GRID)), int(round((y-y0)/GRID)))
    gix,giy = w2c(vx,vy)
    # collect same-net polys of this layer for free-movement
    samepolys = [[tuple(p) for p in z["pts"]] for z in ec.zones if z["net"]==net and z["layer"]==layer]
    bcache={}
    def blocked(ix,iy):
        key=(ix,iy)
        if key in bcache: return bcache[key]
        if ix<0 or iy<0 or ix>=nx or iy>=ny: bcache[key]=True; return True
        wx,wy = c2w(ix,iy)
        # free inside same-net copper
        for sp in samepolys:
            if poly_contains(sp,wx,wy): bcache[key]=False; return False
        probs = ec.check_track(wx,wy,wx+0.001,wy,layer,0.2,net,clearance=0.127)
        hard=[q for q in probs if q[0]!="zone"]
        bcache[key]=len(hard)>0
        return bcache[key]
    tset=set()
    fragset = [[tuple(p) for p in fp] for fp in fragpolys]
    for ix in range(nx):
        for iy in range(ny):
            wx,wy=c2w(ix,iy)
            for fp in fragset:
                if poly_contains(fp,wx,wy):
                    tset.add((ix,iy)); break
    if not tset: return None,"no fragment cells"
    if (gix,giy) in tset: return [(vx,vy)],"direct"
    dist={(gix,giy):0}; prev={}
    pq=[(0,gix,giy)]
    target=None; visited=0
    while pq:
        dd,ix,iy = heapq.heappop(pq)
        if dist.get((ix,iy),1e18)<dd: continue
        visited+=1
        if (ix,iy) in tset: target=(ix,iy); break
        if visited>150000: return None,"exploded"
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            nx2,ny2=ix+dx,iy+dy
            if 0<=nx2<nx and 0<=ny2<ny and not blocked(nx2,ny2):
                step = GRID if dx*dy==0 else GRID*1.41421
                nd=dd+step
                if nd<dist.get((nx2,ny2),1e18):
                    dist[(nx2,ny2)]=nd
                    prev[(nx2,ny2)]=(ix,iy)
                    heapq.heappush(pq,(nd,nx2,ny2))
    if not target: return None,"no path (%d)"%visited
    path=[]
    cur=target
    while cur!=(gix,giy):
        path.append(c2w(*cur))
        cur=prev.get(cur)
        if cur is None: break
    path.append(c2w(gix,giy))
    path.reverse()
    # orthogonal-ish simplify: drop collinear
    if len(path)>2:
        out=[path[0]]
        for i in range(1,len(path)-1):
            ax,ay=out[-1]; bx,by=path[i]; cx2,cy2=path[i+1]
            dx1,dy1=bx-ax,by-ay; dx2,dy2=cx2-bx,cy2-by
            cross=dx1*dy2-dy1*dx2; dot=dx1*dx2+dy1*dy2
            if abs(cross)>1e-9 or dot<0: out.append(path[i])
        out.append(path[-1])
        path=out
    return path,"ok"

def inject_stage():
    from boardedit import BoardEdit
    ec = ExactCopper(TMP+r"\exactcopper_live.json")
    plan = json.load(open(TMP+r"\stitchplan_live.json"))
    be = BoardEdit(BOARD)
    injected=[]
    for name,p in plan.items():
        net=p["net"]; vx,vy=p["via"]; px,py=p["pad"]; side=p["side"]
        # skip antenna - separate RF review
        if name.startswith("ANT"): print(name+": SKIP (RF review)", flush=True); continue
        # barrel recheck on live model
        probs = ec.check_via(vx,vy,net,via_size=0.3,clearance=0.13)
        if probs:
            print(name+": via barrel now blocked "+str(probs[:2])+" - SKIP", flush=True); continue
        # fragment polys containing pad
        frags=[]
        for z in ec.zones:
            if z["net"]!=net or z["layer"]!=side: continue
            if poly_contains(z["pts"],px,py): frags.append(z["pts"])
        path,msg = micro_route(ec,net,frags,vx,vy,side,(px,py))
        if not path:
            print(name+": microbridge FAIL "+msg, flush=True); continue
        # validate every segment
        ok=True
        if len(path)>1:
            for i in range(len(path)-1):
                x1,y1=path[i]; x2,y2=path[i+1]
                probs = ec.check_track(x1,y1,x2,y2,side,0.2,net,clearance=0.127)
                hard=[q for q in probs if q[0]!="zone"]
                if hard:
                    print(name+": seg%d blocked %s" % (i,str(hard[:2])), flush=True); ok=False; break
        if not ok: continue
        # inject
        via = be.add_via(vx,vy,net,size=0.3,drill=0.2,lock=True)
        nseg=0
        if len(path)>1:
            for i in range(len(path)-1):
                x1,y1=path[i]; x2,y2=path[i+1]
                t=be.add_track(x1,y1,x2,y2,side,net,w=0.2)
                t.SetLocked(True); nseg+=1
        injected.append(name)
        print("injected "+name+" via@(%.2f,%.2f)+%dsegs [%s]" % (vx,vy,nseg,msg), flush=True)
    if injected:
        be.save()
        print("SAVED master with %d stitches: %s" % (len(injected),",".join(injected)), flush=True)
    else:
        print("nothing injected", flush=True)
    print("INJECT DONE - now refill zones via MCP then oracle", flush=True)

if __name__=="__main__":
    st = sys.argv[1] if len(sys.argv)>1 else "scan"
    if st=="inject": inject_stage()
    else: print("use scan first (in master_pipeline flow)")
