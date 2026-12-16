# batch7.py - charger-zone campaign worker: island-aware route -> validate -> inject -> refresh -> next
# runs unattended; per-net width; pad-aware goals for zero-track islands
import sys, json, math, time, pickle, subprocess, shutil, os
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")

TMP = r"C:\Users\wangcw\AppData\Local\Temp"
TOOLS = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools"
BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
LIVE = TMP+r"\exactcopper_live.json"
PY = r"E:\Program Files\KiCad\10.0\bin\python.exe"
ALL6 = ["F.Cu","In1.Cu","In2.Cu","In3.Cu","In4.Cu","B.Cu"]

def log(m): print("[%s] %s" % (time.strftime("%H:%M:%S"),m), flush=True)

# net queue: (netname, width)
QUEUE = [
    ("/CHG_SW2", 0.15),
    ("/SYS_RAW", 0.20),
    ("/BAT_PACK", 0.20),
    ("/CHG_ILIM", 0.15),
    ("CHG_STAT_N", 0.15),
]

def islands_of_net(net):
    """fresh pcbnew connectivity analysis; returns dict or None if connected/absent"""
    import pcbnew
    board = pcbnew.LoadBoard(BOARD)
    conn = board.GetConnectivity()
    def mm(v): return pcbnew.ToMM(v)
    def pk(pos): return (round(mm(pos.x),3),round(mm(pos.y),3))
    pads=[]
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname()==net:
                pads.append({"ref":fp.GetReference(),"pad":str(p.GetPadName()),"pos":pk(p.GetPosition()),
                             "back":p.GetLayerSet().Contains(pcbnew.B_Cu) and not p.GetLayerSet().Contains(pcbnew.F_Cu),"obj":p})
    if len(pads)<2: return None,"lt2pads"
    N=len(pads); parent=list(range(N))
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    pp=[p["pos"] for p in pads]
    def segkey(t):
        return "|".join(str(x) for x in (round(mm(t.GetStart().x),3),round(mm(t.GetStart().y),3),round(mm(t.GetEnd().x),3),round(mm(t.GetEnd().y),3),t.GetLayerName()))
    for i in range(N):
        hits=set()
        for it in conn.GetConnectedItems(pads[i]["obj"]):
            if type(it).__name__=="PAD": hits.add(pk(it.GetPosition()))
        for j in range(i+1,N):
            if pp[j] in hits:
                ra,rb=find(i),find(j)
                if ra!=rb: parent[ra]=rb
    roots=sorted(set(find(i) for i in range(N)))
    if len(roots)<2: return None,"connected"
    islands={}
    for r in roots:
        members=[i for i in range(N) if find(i)==r]
        trkeys=set()
        for mi in members:
            for it in conn.GetConnectedItems(pads[mi]["obj"]):
                if type(it).__name__=="PCB_TRACK": trkeys.add(segkey(it))
        islands[str(r)]={"members":members,"tracks":sorted(trkeys)}
    return {"pads":pads,"islands":islands},"broken"

def tkey(t):
    return "|".join(str(x) for x in (round(t["x1"],3),round(t["y1"],3),round(t["x2"],3),round(t["y2"],3),t["layer"]))

def build_goals(r, net, d, start_root, islands, pads, width=0.15):
    G=r.G
    excl=set()
    for rkey,isl in islands.items():
        if rkey==start_root:
            for tk in isl["tracks"]: excl.add(tk)
    goals={}
    # copper of other islands
    twd = {}
    for t0 in d["tracks"]:
        if t0["net"]==net: twd[id(t0)]=t0.get("w",0.15)
    for t in d["tracks"]:
        if t["net"]!=net or t["layer"] not in ALL6: continue
        if tkey(t) in excl: continue
        li = ALL6.index(t["layer"])
        x1,y1,x2,y2 = t["x1"],t["y1"],t["x2"],t["y2"]
        tw = t.get("w",0.15) or 0.15
        merge_r = width/2.0 + tw/2.0 - 0.005
        ln = math.hypot(x2-x1,y2-y1)
        steps = max(2,int(ln/(G*0.8)))
        for i in range(steps+1):
            x = x1+(x2-x1)*i/steps; y = y1+(y2-y1)*i/steps
            for ddx in (-1,0,1):
                for ddy in (-1,0,1):
                    cx,cy = round(x/G)+ddx,round(y/G)+ddy
                    if (cx,cy) in goals: continue
                    # overlap criterion: cell center within merge distance of copper segment
                    mx,my = cx*G, cy*G
                    ddx2,ddy2 = x2-x1,y2-y1
                    L2 = ddx2*ddx2+ddy2*ddy2
                    if L2<1e-12:
                        dist = math.hypot(mx-x1,my-y1)
                    else:
                        tt = max(0.0,min(1.0,((mx-x1)*ddx2+(my-y1)*ddy2)/L2))
                        dist = math.hypot(mx-(x1+tt*ddx2),my-(y1+tt*ddy2))
                    if dist > merge_r: continue
                    if r.cell_clear(cx,cy,t["layer"],net):
                        goals[(cx,cy)]=li
    # pads of other islands (zero-track islands reachable via pad)
    for rkey,isl in islands.items():
        if rkey==start_root: continue
        for mi in isl["members"]:
            p = pads[mi]
            play = "B.Cu" if p["back"] else "F.Cu"
            li = ALL6.index(play)
            px,py = p["pos"]
            for ddx in range(-3,4):
                for ddy in range(-3,4):
                    cx,cy = round(px/G)+ddx,round(py/G)+ddy
                    if (cx,cy) in goals: continue
                    if math.hypot(cx*G-px,cy*G-py) > 0.45: continue
                    if r.cell_clear(cx,cy,play,net):
                        goals[(cx,cy)]=li
    return goals

def compress_g(path, layers, G):
    def mmf(c): return round(c*G,3)
    segs=[]; vias=[]
    cur = path[0][2]; rsx,rsy = path[0][0],path[0][1]; px,py = path[0][0],path[0][1]
    for st in path[1:]+[(None,None,None)]:
        cx,cy,li = st
        if li!=cur:
            segs.append([mmf(rsx),mmf(rsy),mmf(px),mmf(py),layers[cur]])
            if li is not None:
                vias.append([mmf(px),mmf(py)]); rsx,rsy = px,py; cur = li
        if li is None: break
        px,py = cx,cy
    merged=[]
    for s in segs:
        if merged and merged[-1][4]==s[4] and abs(merged[-1][2]-s[0])<0.02 and abs(merged[-1][3]-s[1])<0.02:
            dx1 = merged[-1][2]-merged[-1][0]; dy1 = merged[-1][3]-merged[-1][1]
            dx2 = s[2]-s[0]; dy2 = s[3]-s[1]
            if abs(dx1*dy2-dy1*dx2)<0.001:
                merged[-1][2]=s[2]; merged[-1][3]=s[3]; continue
        merged.append(s)
    merged=[s for s in merged if math.hypot(s[2]-s[0],s[3]-s[1])>0.05]
    return merged,vias

def refresh_model():
    r = subprocess.run([PY, TOOLS+r"\exactcopper.py"], capture_output=True, timeout=600)
    if os.path.exists(TMP+r"\exactcopper.json"):
        shutil.copy(TMP+r"\exactcopper.json", LIVE)
        return True
    return False

def main():
    from astroute4 import AStarRouter4
    from compress2 import compress2
    from routefg2 import route_fg2 as route_fg
    from exactcheck import ExactCopper
    # backup once at start
    ts = time.strftime("%H%M%S")
    shutil.copy(BOARD, BOARD+".bak-pre-batch7."+ts)
    log("backup .bak-pre-batch7."+ts)
    results={}
    for net,width in QUEUE:
        log("=== "+net+" (w%.2f) ===" % width)
        try:
            info,st = islands_of_net(net)
        except Exception as e:
            log(net+" island analysis error: "+str(e)[:80]); results[net]="error"; continue
        if info is None:
            log(net+" skip: "+st); results[net]=st; continue
        islands=info["islands"]; pads=info["pads"]
        # start island = fewest tracks
        start_root = min(islands.keys(), key=lambda r: len(islands[r]["tracks"]))
        si = islands[start_root]
        spad = pads[si["members"][0]]
        padlayer = "B.Cu" if spad["back"] else "F.Cu"
        log(net+" start %s-%s (%.2f,%.2f) island%s(%dtrk)" % (spad["ref"],spad["pad"],spad["pos"][0],spad["pos"][1],start_root,len(si["tracks"])))
        d = json.load(open(LIVE))
        r = AStarRouter4(LIVE, grid=0.125, layers=ALL6, w=width)
        goals = build_goals(r,net,d,start_root,islands,pads,width=width)
        log(net+" goals%d" % len(goals))
        if not goals:
            log(net+" NO GOALS"); results[net]="nogoals"; continue
        # multi-seed: start island copper cells (all layers, validated)
        G2 = r.G
        excl_keys = set()
        for tk in islands[start_root]["tracks"]: excl_keys.add(tk)
        seeds=[]
        for t in d["tracks"]:
            if t["net"]!=net or t["layer"] not in ALL6: continue
            if tkey(t) not in excl_keys: continue
            li = ALL6.index(t["layer"])
            x1,y1,x2,y2 = t["x1"],t["y1"],t["x2"],t["y2"]
            ln = math.hypot(x2-x1,y2-y1)
            steps = max(2,int(ln/(G2*0.8)))
            for i in range(steps+1):
                x = x1+(x2-x1)*i/steps; y = y1+(y2-y1)*i/steps
                cx,cy = round(x/G2),round(y/G2)
                if r.cell_clear(cx,cy,t["layer"],net):
                    seeds.append((cx,cy,li))
        seeds = list(dict.fromkeys(seeds))[:400]
        log(net+" seeds%d" % len(seeds))
        t0=time.time()
        res,msg = route_fg(r,net,(spad["pos"][0],spad["pos"][1]),padlayer,goals,maxiter=250000,extra_seeds=seeds,logtag="-"+net.replace("/",""))
        if not res:
            log(net+" NOROUTE "+msg+" %.0fs" % (time.time()-t0)); results[net]="noroute"; continue
        log(net+" routed iters%d %.0fs" % (res["iters"],time.time()-t0))
        segs,vias = compress2(res["path"],ALL6,0.125)
        # validate
        ec = ExactCopper(LIVE)
        bad=[]
        for s in segs:
            vv = ec.check_track(s[0],s[1],s[2],s[3],s[4],width,net,clearance=0.13)
            bad+=[q for q in vv if q[0]!="zone" and q[1]!=net]
        for vx,vy in vias:
            vv = ec.check_via(vx,vy,net,via_size=0.3,clearance=0.13)
            bad+=[q for q in vv if q[0]!="zone" and q[1]!=net]
        # endpoint connectivity gate: last segment end must overlap foreign-island copper of same net+layer
        endx,endy,endlayer = segs[-1][2],segs[-1][3],segs[-1][4]
        merge_ok=False
        for t in d["tracks"]:
            if t["net"]!=net or t["layer"]!=endlayer: continue
            if tkey(t) in excl_keys: continue
            tw = t.get("w",0.15) or 0.15
            x1,y1,x2,y2 = t["x1"],t["y1"],t["x2"],t["y2"]
            ln = math.hypot(x2-x1,y2-y1)
            ddx2,ddy2 = x2-x1,y2-y1
            L2 = ddx2*ddx2+ddy2*ddy2
            if L2<1e-12:
                dist = math.hypot(endx-x1,endy-y1)
            else:
                tt = max(-0.08,min(1.08,((endx-x1)*ddx2+(endy-y1)*ddy2)/max(L2,1e-12)))
                tt2 = max(0.0,min(1.0,tt))
                dist = math.hypot(endx-(x1+tt2*ddx2),endy-(y1+tt2*ddy2))
            if dist <= width/2+tw/2+0.02:
                merge_ok=True; break
        if not merge_ok:
            log(net+" ENDPOINT FAIL - end (%.2f,%.2f)%s does not merge foreign copper" % (endx,endy,endlayer))
            results[net]="endfail"; continue
        if bad:
            log(net+" VALIDATION FAIL %d viol - not injecting" % len(bad))
            for b in bad[:3]: log("  "+str(b)[:80])
            results[net]="valfail"; continue
        log(net+" validated %dsegs %dvias - injecting" % (len(segs),len(vias)))
        # inject
        try:
            from boardedit import BoardEdit
            be = BoardEdit(BOARD)
            for s in segs: be.add_track(s[0],s[1],s[2],s[3],s[4],net,w=width)
            for vx,vy in vias: be.add_via(vx,vy,net,size=0.3,drill=0.2,lock=True)
            be.save()
            log(net+" injected+saved")
        except Exception as e:
            log(net+" INJECT ERROR "+str(e)[:100]); results[net]="injecterr"; continue
        # refresh model for next net
        if refresh_model():
            log(net+" model refreshed")
        else:
            log(net+" MODEL REFRESH FAIL - stopping campaign"); results[net]="refreshfail"; break
        results[net]="injected"
    log("CAMPAIGN DONE: "+json.dumps(results))

main()
