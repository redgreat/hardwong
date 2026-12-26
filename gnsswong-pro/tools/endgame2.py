# endgame2.py - full final campaign orchestrator
# doctrine: trapped nets FIRST with cost-weighted cone eviction, evicted LAST, oracle gate
import sys, os, math, json, time, shutil, subprocess
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew

TOOLS = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools"
BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
LIVE  = r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json"
ALL6 = ["F.Cu","In1.Cu","In2.Cu","In3.Cu","In4.Cu","B.Cu"]
NEVER_EVICT = {"GNSS_ANT","LTE_RF","GNSS_INT_ANT","/GNSS_BIAS","/GNSS_RF_IN","/GNSS_ANT","/LTE_RF","/GNSS_INT_ANT","ANT1","ANT2","+3V3","GND","/SYS_RAW","/BAT_PACK","/LTE_3V8","/USB_5V"}
HIGHCOST = {"/PWR_I2C_SDA","/PWR_I2C_SCL","/SENS_I2C_SDA","/SENS_I2C_SCL","/CHG_BATP","/CHG_ILIM","/CHG_PROG","/CHG_SDRV","/CHG_BTST2"}

def log(m): print("[%s] %s" % (time.strftime("%H:%M:%S"),m), flush=True)
def mm(v): return pcbnew.ToMM(v)
def pk(pos): return (round(mm(pos.x),3),round(mm(pos.y),3))

def tkey(t):
    return "|".join(str(x) for x in (round(t["x1"],3),round(t["y1"],3),round(t["x2"],3),round(t["y2"],3),t["layer"]))

def refresh_model():
    try:
        subprocess.run([r"E:\Program Files\KiCad\10.0\bin\python.exe", os.path.join(TOOLS,"exactcopper.py")],
                       capture_output=True, timeout=300)
        if os.path.exists(r"C:\Users\wangcw\AppData\Local\Temp\exactcopper.json"):
            shutil.copy(r"C:\Users\wangcw\AppData\Local\Temp\exactcopper.json", LIVE)
            return True
    except Exception as e:
        log("refresh exc "+str(e)[:80])
    return False

def pads_of_net(board, net):
    pads=[]
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname()==net:
                ls = p.GetLayerSet()
                pads.append({"ref":fp.GetReference(),"pad":str(p.GetPadName()),"pos":pk(p.GetPosition()),
                             "back":ls.Contains(pcbnew.B_Cu) and not ls.Contains(pcbnew.F_Cu),"obj":p})
    return pads

def cone_items(d, cx, cy, radius, exclude_net):
    out=[]
    for t in d["tracks"]:
        if t["net"]==exclude_net or t["net"] in NEVER_EVICT: continue
        if t.get("locked"): continue  # locked copper is immovable - injected work is immune to re-eviction (thrash fix)
        x1,y1,x2,y2 = t["x1"],t["y1"],t["x2"],t["y2"]
        dx,dy = x2-x1,y2-y1
        L2 = dx*dx+dy*dy
        if L2<1e-9: dd = math.hypot(x1-cx,y1-cy)
        else:
            tt = max(0,min(1,((cx-x1)*dx+(cy-y1)*dy)/L2))
            dd = math.hypot(x1+tt*dx-cx, y1+tt*dy-cy)
        if dd <= radius + t.get("w",0.12)/2:
            cost = 5 if t["net"] in HIGHCOST else (3 if not t["net"].startswith("/") else 1)
            out.append({"kind":"track","item":dict(t),"cost":cost,"d":dd})
    for v in d.get("vias",[]):
        if v["net"]==exclude_net or v["net"] in NEVER_EVICT: continue
        if v.get("locked"): continue
        dd = math.hypot(v["x"]-cx, v["y"]-cy)
        if dd <= radius + v.get("size",0.5)/2:
            cost = 5 if v["net"] in HIGHCOST else 1
            out.append({"kind":"via","item":dict(v),"cost":cost,"d":dd})
    return sorted(out, key=lambda z:(z["cost"],z["d"]))

def rip_model(d, items):
    rt = set(tkey(z["item"]) for z in items if z["kind"]=="track")
    rv = set((round(z["item"]["x"],3),round(z["item"]["y"],3)) for z in items if z["kind"]=="via")
    d2 = json.loads(json.dumps(d))
    d2["tracks"] = [t for t in d2["tracks"] if tkey(t) not in rt]
    d2["vias"] = [v for v in d2.get("vias",[]) if (round(v["x"],3),round(v["y"],3)) not in rv]
    return d2

def probe_escape(modelfile, net, padpos, padlayer, width):
    """cheap router probe: does expansion escape the pad? returns expansion count"""
    from astroute4 import AStarRouter4
    from routefg2 import route_fg2
    r = AStarRouter4(modelfile, grid=0.125, layers=ALL6, w=width)
    # trivial impossible goal far away - we only measure expansion not completion
    fakegoal = [(9999,9999,0)]
    res,msg = route_fg2(r,net,padpos,padlayer,fakegoal,maxiter=1500,extra_seeds=[],logtag=None)
    return r.expansions if hasattr(r,"expansions") else (res is not None)

def build_goals10(r, net, d, start_root, islands, pads, width=0.15):
    G=r.G
    excl=set()
    for rkey,isl in islands.items():
        if rkey==start_root:
            for tk in isl["tracks"]: excl.add(tk)
    goals={}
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
    padlib = {}
    for mp in d.get("pads",[]):
        padlib[(round(mp["x"],2),round(mp["y"],2))]=mp
    for rkey,isl in islands.items():
        if rkey==start_root: continue
        for mi in isl["members"]:
            p = pads[mi]
            play = "B.Cu" if p["back"] else "F.Cu"
            li = ALL6.index(play)
            px,py = p["pos"]
            mp = padlib.get((round(px,2),round(py,2)))
            prad = (max(mp["w"],mp["h"])/2.0) if mp else 0.3
            # extended merge radius: endpoint cells need less clearance than transit (stitch can extend);
            # use micro-track clearance test rather than conservative cross test for endpoint cells
            mergep = prad + width/2.0 + 0.30
            for ddx in range(-6,7):
                for ddy in range(-6,7):
                    cx,cy = round(px/G)+ddx,round(py/G)+ddy
                    if (cx,cy) in goals: continue
                    if math.hypot(cx*G-px,cy*G-py) > mergep: continue
                    mx,my = cx*G, cy*G
                    vv = r.ec.check_track(mx,my,mx+0.001,my+0.001,play,width,net,clearance=0.13,skip_zones=True)
                    bad=[q for q in vv if q[0]!="zone" and q[1]!=net]
                    if not bad:
                        goals[(cx,cy)]=li
    return goals

def worker_route(net, width, modelfile, maxiter=60000):
    """single-net route attempt using full machinery. returns (status, detail)"""
    from astroute4 import AStarRouter4
    from compress2 import compress2
    from endstitch import stitch_endpoint, stitch_via_endpoint, stitch_via_copper
    from routefg2 import route_fg2 as route_fg
    from exactcheck import ExactCopper
    board = pcbnew.LoadBoard(BOARD)
    conn = board.GetConnectivity()
    pads = pads_of_net(board, net)
    if len(pads)<2: return "lt2pads",None
    # connectivity islands
    N=len(pads); parent=list(range(N))
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    def union(a,b):
        ra,rb=find(a),find(b)
        if ra!=rb: parent[ra]=rb
    pkeys=[p["pos"] for p in pads]
    for i in range(N):
        for it in conn.GetConnectedItems(pads[i]["obj"]):
            if type(it).__name__=="PAD":
                k=pk(it.GetPosition())
                for j in range(N):
                    if j!=i and pkeys[j]==k: union(i,j)
    islm={}
    for i in range(N): islm.setdefault(find(i),[]).append(i)
    if len(islm)<2: return "connected",None
    # pick start = island with most net copper (flip doctrine)
    d = json.load(open(modelfile))
    def island_copper(members):
        cnt=0
        for mi in members:
            p = pads[mi]
            items = conn.GetConnectedItems(p["obj"])
            cnt += sum(1 for it in items if type(it).__name__=="PCB_TRACK")
        return cnt
    start_root = max(islm.keys(), key=lambda r: island_copper(islm[r]))
    spad = pads[islm[start_root][0]]
    padlayer = "B.Cu" if spad["back"] else "F.Cu"
    log(net+" start %s-%s (%.2f,%.2f) %s" % (spad["ref"],spad["pad"],spad["pos"][0],spad["pos"][1],padlayer))
    # goals: batch10-correct dict {(cx,cy): li} with overlap merge radius + pad-shape awareness
    r = AStarRouter4(modelfile, grid=0.125, layers=ALL6, w=width)
    G2 = r.G
    # collect per-island connectivity track keys (pcbnew format matches tkey rounding)
    def segkey_pcb(t):
        return "|".join(str(x) for x in (round(mm(t.GetStart().x),3),round(mm(t.GetStart().y),3),round(mm(t.GetEnd().x),3),round(mm(t.GetEnd().y),3),t.GetLayerName()))
    isl_tracks={}
    for rkey,ms in islm.items():
        tkset=set()
        for mi in ms:
            for it in conn.GetConnectedItems(pads[mi]["obj"]):
                if type(it).__name__=="PCB_TRACK":
                    tkset.add(segkey_pcb(it))
        isl_tracks[rkey]=tkset
    islands10 = {rkey:{"members":ms,"tracks":sorted(isl_tracks[rkey])} for rkey,ms in islm.items()}
    goals = build_goals10(r, net, d, start_root, islands10, pads, width=width)
    log(net+" goals%d" % len(goals))
    if not goals: return "nogoals",None
    # foreign copper/pads for stitching - enriched with model pad geometry (w/h for stitch math)
    padlib2 = {}
    for mp in d.get("pads",[]):
        padlib2[(round(mp["x"],2),round(mp["y"],2))]=mp
    fmembers = [mi for rkey,ms in islm.items() if rkey!=start_root for mi in ms]
    fpads=[]
    for mi in fmembers:
        p = pads[mi]
        fe = {"x":p["pos"][0],"y":p["pos"][1],"back":p["back"],"ref":p["ref"],"pad":p["pad"]}
        mp = padlib2.get((round(p["pos"][0],2),round(p["pos"][1],2)))
        if mp:
            fe["w"]=mp.get("w",0.6); fe["h"]=mp.get("h",0.6)
        else:
            fe["w"]=0.6; fe["h"]=0.6
        fpads.append(fe)
    excl_conn=set()
    for rkey,ms in islm.items():
        if rkey==start_root:
            for tk in isl_tracks[rkey]: excl_conn.add(tk)
    ftrks=[]
    for t in d["tracks"]:
        if t["net"]!=net or t["layer"] not in ALL6: continue
        if tkey(t) in excl_conn: continue
        ftrks.append(t)
    # seeds from start-island copper
    seeds=[]
    for t in d["tracks"]:
        if t["net"]!=net or t["layer"] not in ALL6: continue
        if tkey(t) not in excl_conn: continue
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
    res,msg = route_fg(r,net,(spad["pos"][0],spad["pos"][1]),padlayer,goals,maxiter=maxiter,extra_seeds=seeds,logtag="-"+net.replace("/",""))
    if not res:
        return "noroute", msg+" %.0fs"%(time.time()-t0)
    log(net+" routed iters%d %.0fs" % (res["iters"],time.time()-t0))
    segs,vias = compress2(res["path"],ALL6,0.125)
    if not segs and not vias:
        # micro-path degenerate: islands nearly touching - synthesize bridging segment from path endpoints
        path = res["path"]
        if len(path)>=2:
            (ax,ay,al),(bx,by,bl) = path[0],path[-1]
            if al==bl:
                lay = ALL6[al]
                cand=[[ax*G2,ay*G2,bx*G2,by*G2,lay]]
                ec0 = ExactCopper(modelfile)
                vv = ec0.check_track(cand[0][0],cand[0][1],cand[0][2],cand[0][3],lay,width,net,clearance=0.13)
                badm=[q for q in vv if q[0]!="zone" and q[1]!=net]
                if not badm:
                    log(net+" micro-bridge synthesized (%d cells)" % len(path))
                    segs = cand
                else:
                    return "degenerate",None
            else:
                return "degenerate",None
        else:
            return "degenerate",None
    if not segs and vias:
        # via-only solution: pure layer-jump onto foreign copper - valid electrical step if via validates
        ec0 = ExactCopper(modelfile)
        badv=[]
        for vx,vy in vias:
            vv = ec0.check_via(vx,vy,net,via_size=0.3,clearance=0.13)
            badv+=[q for q in vv if q[0]!="zone" and q[1]!=net]
        if badv: return "degenerate-via-violation",str(badv[:2])[:80]
        log(net+" via-only solution accepted (%d vias)" % len(vias))
        return "ready",{"segs":[],"vias":vias}
    ec = ExactCopper(modelfile)
    bad=[]
    for s in segs:
        vv = ec.check_track(s[0],s[1],s[2],s[3],s[4],width,net,clearance=0.13)
        bad+=[q for q in vv if q[0]!="zone" and q[1]!=net]
    for vx,vy in vias:
        vv = ec.check_via(vx,vy,net,via_size=0.3,clearance=0.13)
        bad+=[q for q in vv if q[0]!="zone" and q[1]!=net]
    # START-STITCH: grid-quantized seeds can land up to ~0.09mm off the start copper -
    # verify the route start actually merges with start-island copper and extend if not.
    startlayer = segs[0][4]
    spads_l = [{"x":spad["pos"][0],"y":spad["pos"][1],"w":(padlib2.get((round(spad["pos"][0],2),round(spad["pos"][1],2))) or {}).get("w",0.6),"h":(padlib2.get((round(spad["pos"][0],2),round(spad["pos"][1],2))) or {}).get("h",0.6),"rot":0}]
    strks_l = []
    for t in d["tracks"]:
        if t["net"]!=net or t["layer"]!=startlayer: continue
        if tkey(t) in excl_conn:
            strks_l.append(t)
    rev = [[s[2],s[3],s[0],s[1],s[4]] for s in reversed(segs)]
    sfix = stitch_endpoint(rev, net, spads_l if (("B.Cu" if spad.get("back") else "F.Cu")==startlayer) else [], strks_l, width, ec)
    if sfix is not None and len(sfix)>len(rev):
        segs = [[s[2],s[3],s[0],s[1],s[4]] for s in reversed(sfix)]
        log(net+" start-stitched +%d segs" % (len(sfix)-len(rev)))
    endlayer = segs[-1][4]
    lpads = [p for p in fpads if (("B.Cu" if p.get("back") else "F.Cu")==endlayer)]
    ltrks = [t for t in ftrks if t["layer"]==endlayer]
    stitched = stitch_endpoint(segs, net, lpads, ltrks, width, ec)
    vias_add=[]
    if stitched is None:
        stitched, vias_add = stitch_via_endpoint(segs, net, fpads, width, ec)
    if stitched is None:
        stitched, vias_add = stitch_via_copper(segs, net, fpads, ftrks, width, ec)
    if stitched is None:
        return "endfail", "end (%.2f,%.2f)%s" % (segs[-1][2],segs[-1][3],endlayer)
    if len(stitched)>len(segs) or vias_add:
        segs = stitched
        bad=[]
        for s in segs:
            vv = ec.check_track(s[0],s[1],s[2],s[3],s[4],width,net,clearance=0.13)
            bad+=[q for q in vv if q[0]!="zone" and q[1]!=net]
        for vx,vy in vias+vias_add:
            vv = ec.check_via(vx,vy,net,via_size=0.3,clearance=0.13)
            bad+=[q for q in vv if q[0]!="zone" and q[1]!=net]
    if bad:
        return "valfail","%d viol %s"%(len(bad),str(bad[:2])[:80])
    return "ready",{"segs":segs,"vias":vias+vias_add}

def inject(net, width, pack):
    pack2 = {"net":net,"width":width,"segs":pack["segs"],"vias":pack["vias"]}
    pj = os.path.join(os.environ["TEMP"],"injpack.json")
    open(pj,"w").write(json.dumps(pack2))
    rr = subprocess.run([r"E:\Program Files\KiCad\10.0\bin\python.exe", os.path.join(TOOLS,"injsub.py"), pj],
                        capture_output=True, timeout=180)
    if rr.returncode!=0:
        raise RuntimeError("injsub fail: "+rr.stderr.decode("utf-8","ignore")[:120])


# ============ campaign main with cone eviction escalation ============
def probe_iters(modelfile, net, padpos, padlayer, width, maxiter=3000):
    """probe router escape: returns iters survived (high=escaping, low=walled)"""
    from astroute4 import AStarRouter4
    from routefg2 import route_fg2
    r = AStarRouter4(modelfile, grid=0.125, layers=ALL6, w=width)
    fakegoals = [(99999,99999,0)]
    res,msg = route_fg2(r,net,padpos,padlayer,fakegoals,maxiter=maxiter,extra_seeds=[],logtag=None)
    if res: return maxiter  # reached fake goal somehow = fully open
    m = re.search(r"iter(\d+)", msg or "")
    return int(m.group(1)) if m else 0

import re

def campaign(nets, deferred=None, do_deferred=True):
    ts = time.strftime("%H%M%S")
    shutil.copy(BOARD, BOARD+".bak-pre-endgame2."+ts)
    log("backup .bak-pre-endgame2."+ts)
    results={}
    if deferred is None: deferred={}
    for net,width in nets:
        log("=== "+net+" (w%.2f) ===" % width)
        # stage 1: quick probe - does it escape at all?
        board = pcbnew.LoadBoard(BOARD)
        pads = pads_of_net(board, net)
        if len(pads)<2:
            results[net]="lt2pads"; log(net+" lt2pads"); continue
        # skip if already connected - ALL pads must share one island
        conn = board.GetConnectivity()
        p0 = pads[0]["obj"]
        hits=set()
        for it in conn.GetConnectedItems(p0):
            if type(it).__name__=="PAD": hits.add(pk(it.GetPosition()))
        if all(pk(p["obj"].GetPosition()) in hits for p in pads[1:]):
            results[net]="connected"; log(net+" already connected - skip"); continue
        # full worker attempt first (cheap for small nets, islands may have changed)
        st,detail = worker_route(net,width,LIVE)
        if st=="ready":
            try:
                inject(net,width,detail)
                log(net+" INJECTED (direct)")
                if not refresh_model():
                    log(net+" REFRESH FAIL - halting"); results[net]="refreshfail"; break
                results[net]="injected"; continue
            except Exception as e:
                log(net+" inject err "+str(e)[:80]); results[net]="injecterr"; continue
        log(net+" direct: "+st+" "+str(detail)[:70])
        # stage 2: cone eviction - rip-first-verify-after (no simulation)
        eviction_manifest=[]
        escaped=False
        for radius in [1.0,1.5,2.0,2.5,3.5,4.5]:
            d = json.load(open(LIVE))
            cands=[]
            for p in pads:
                cands += cone_items(d, p["pos"][0], p["pos"][1], radius, net)
            # mid-span corridor centers: midpoint+quarterpoints between extreme pads
            if len(pads)>=2:
                xs=[p["pos"][0] for p in pads]; ys=[p["pos"][1] for p in pads]
                pa = pads[xs.index(min(xs))]; pb = pads[xs.index(max(xs))]
                ax,ay = pa["pos"]; bx,by = pb["pos"]
                for frac in [0.5,0.25,0.75]:
                    mx = ax+(bx-ax)*frac; my = ay+(by-ay)*frac
                    cands += cone_items(d, mx, my, radius*0.8, net)
            seen=set()
            prior = set(tkey(z["item"]) if z["kind"]=="track" else "via"+str((round(z["item"]["x"],3),round(z["item"]["y"],3))) for z in eviction_manifest)
            added_this_radius = 0
            for c in cands:
                k = tkey(c["item"]) if c["kind"]=="track" else "via"+str((round(c["item"]["x"],3),round(c["item"]["y"],3)))
                if k in seen or k in prior: continue
                seen.add(k)
                eviction_manifest.append(c)
                added_this_radius += 1
                if added_this_radius>=12: break
            if not seen:
                log(net+" r%.1f no new candidates" % radius)
                if radius>=2.5: break
                continue
            # execute cumulative rip on board - subprocess isolated (swig corruption guard)
            ripped_nets=set()
            for z in eviction_manifest:
                ripped_nets.add(z["item"]["net"])
            manfile = os.path.join(os.environ["TEMP"],"ripman.json")
            open(manfile,"w").write(json.dumps(eviction_manifest))
            rr = subprocess.run([r"E:\Program Files\KiCad\10.0\bin\python.exe", os.path.join(TOOLS,"ripsub.py"), manfile],
                                capture_output=True, timeout=180)
            nrip = -1
            try:
                for line in rr.stdout.decode("utf-8","ignore").splitlines():
                    if line.strip().startswith("ripped"):
                        nrip = int(line.strip().split()[-1])
            except Exception: pass
            if nrip<0:
                log("ripsub rc%d err: %s" % (rr.returncode, rr.stderr.decode("utf-8","ignore")[-150:].replace(chr(10)," ")[:120]))
            log(net+" r%.1f ripped total %s items: %s" % (radius,str(nrip),",".join(sorted(ripped_nets))[:80]))
            for rn in ripped_nets: deferred.setdefault(rn,0.12)
            if not refresh_model():
                log(net+" post-rip refresh fail - halting"); results[net]="refreshfail"; break
            # verify: full worker attempt with freed space - deeper iteration budget
            st,detail = worker_route(net,width,LIVE,maxiter=150000)
            if st=="ready":
                inject(net,width,detail)
                log(net+" INJECTED (post-eviction r%.1f)" % radius)
                if not refresh_model():
                    results[net]="refreshfail"; break
                results[net]="injected"
                escaped=True
                break
            log(net+" r%.1f post-evict route: " % radius +st+" "+str(detail)[:60])
            if len(eviction_manifest)>=96:
                log(net+" eviction budget exhausted")
                break
        if not escaped and results.get(net) is None:
            results[net]="walled"
            log(net+" WALLED - eviction ladder exhausted")
    if do_deferred:
        reroute_deferred(deferred, results)
    log("ENDGAME2 DONE: "+json.dumps(results))

def reroute_deferred(deferred, results):
    log("=== DEFERRED RE-ROUTE (%d nets) ===" % len(deferred))
    for rn,rw in list(deferred.items()):
        log("--- reroute "+rn+" ---")
        # island-completion loop: multi-island nets need several links, retry until connected
        for attempt in range(4):
            st,detail = worker_route(rn,rw,LIVE)
            if st=="ready":
                inject(rn,rw,detail)
                log(rn+" REROUTED+INJECTED (att%d)" % attempt)
                if not refresh_model():
                    log(rn+" refresh fail"); break
                results[rn]="rerouted"
                continue
            elif st=="connected":
                log(rn+" fully connected (att%d)" % attempt)
                results[rn]="conn-ok"
                break
            elif st=="lt2pads":
                results[rn]="conn-ok"
                break
            else:
                log(rn+" REROUTE FAIL att%d: "%attempt+st+" "+str(detail)[:60])
                results[rn]="reroute-"+st
                break

TRAPPED = [
    ("/SYS_BB_L1", 0.12),
    ("/LTE_CTS_1V8", 0.12),
    ("/MCU_LTE_RTS", 0.12),
    ("/LTE_REG_EN", 0.12),
    ("/MAG_CAP", 0.12),
    ("/GNSS_PWR_EN", 0.12),
    ("/EMMC_D3", 0.12),
    ("/MIC_PDM_DATA", 0.12),
    ("/LTE_RTS_1V8", 0.12),
    ("/CHG_ILIM", 0.12),
    ("/CHG_BATP", 0.12),
]

if __name__=="__main__" and len(sys.argv)>1 and sys.argv[1]=="GO":
    shared_deferred={}
    for passnum in [1,2,3]:
        log("##### TRAPPED PASS %d #####" % passnum)
        campaign(TRAPPED, deferred=shared_deferred, do_deferred=False)
    # final: reroute everything evicted, then one last trapped sweep for stragglers
    final_results={}
    reroute_deferred(shared_deferred, final_results)
    log("##### FINAL TRAPPED SWEEP #####")
    campaign(TRAPPED, deferred=shared_deferred, do_deferred=False)
    reroute_deferred(shared_deferred, final_results)
    log("ALL PASSES COMPLETE")

