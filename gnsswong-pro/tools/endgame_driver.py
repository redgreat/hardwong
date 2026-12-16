# endgame_driver.py - complete sequential residual-net driver
# per net: oracle-skip -> strategy ladder -> assemble -> validate -> inject(locked) -> oracle gate -> refresh
import sys, os, json, math, time, shutil, subprocess
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
from exactcheck import ExactCopper
from hierrouter3 import HierRouter3, find_seed_cells
from pathassemble import assemble

TMP = r"C:\Users\wangcw\AppData\Local\Temp"
KD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad"
BOARD = KD + r"\test_route.kicad_pcb"
MODEL = TMP + r"\exactcopper_live.json"
PY = r"E:\Program Files\KiCad\10.0\bin\python.exe"
LAYERS=["F.Cu","In3.Cu","In4.Cu","B.Cu"]

def log(m): print("[%s] %s" % (time.strftime("%H:%M:%S"),m), flush=True)

def oracle_net(net):
    """island count for one net using pcbnew connectivity"""
    import pcbnew
    board = pcbnew.LoadBoard(BOARD)
    conn = board.GetConnectivity()
    def mm(v): return pcbnew.ToMM(v)
    def pkey(pos): return (round(mm(pos.x),3),round(mm(pos.y),3))
    pads=[]
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname()==net: pads.append(p)
    if len(pads)<2: return 1
    N=len(pads)
    parent=list(range(N))
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    pp=[pkey(p.GetPosition()) for p in pads]
    for i in range(N):
        hits=set()
        for it in conn.GetConnectedItems(pads[i]):
            if type(it).__name__=="PAD": hits.add(pkey(it.GetPosition()))
        for j in range(i+1,N):
            if pp[j] in hits:
                ra,rb=find(i),find(j)
                if ra!=rb: parent[ra]=rb
    return len(set(find(i) for i in range(N)))

def pad_info_model(net):
    d = json.load(open(MODEL))
    out=[]
    for p in d["pads"]:
        if p["net"]==net:
            out.append((p["x"],p["y"],"B.Cu" if p.get("back") else "F.Cu",p["ref"]+"-"+str(p["pad"])))
    return out

def validate_geometry(ec, geo, net):
    """full exact-model validation of assembled geometry"""
    bad=[]
    for s in geo["segs"]:
        x1,y1,x2,y2,lay = s
        if isinstance(lay,int): lay=LAYERS[lay]
        if abs(x2-x1)+abs(y2-y1)<0.01: continue
        v = ec.check_track(x1,y1,x2,y2,lay,0.12,net,clearance=0.13)
        hard=[q for q in v if q[0]!="zone" and q[1]!=net]
        if hard: bad.append(("seg",x1,y1,x2,y2,lay,hard[:1]))
    for vv in geo["vias"]:
        vx,vy = vv[0],vv[1]
        probs = ec.check_via(vx,vy,net,via_size=0.3,clearance=0.13)
        if probs: bad.append(("via",vx,vy,probs[:1]))
    return bad

def inject_geometry(geo, net):
    """inject validated geometry into master board, locked"""
    from boardedit import BoardEdit
    be = BoardEdit(BOARD)
    ntr=0; nvi=0
    for s in geo["segs"]:
        x1,y1,x2,y2,lay = s
        if isinstance(lay,int): lay=LAYERS[lay]
        if abs(x2-x1)+abs(y2-y1)<0.01: continue
        t = be.add_track(x1,y1,x2,y2,lay,net,w=0.12)
        t.SetLocked(True); ntr+=1
    vpos=set()
    for vv in geo["vias"]:
        vx,vy = vv[0],vv[1]
        key=(round(vx,2),round(vy,2))
        if key in vpos: continue
        vpos.add(key)
        be.add_via(vx,vy,net,size=0.3,drill=0.2,lock=True)
        nvi+=1
    be.save()
    return ntr,nvi

def refresh_model():
    r = subprocess.run([PY, TMP+r"\exactcopper.py"], capture_output=True, timeout=600)
    if os.path.exists(TMP+r"\exactcopper.json"):
        shutil.copy(TMP+r"\exactcopper.json", MODEL)
        return True
    return False

def route_strategies(hr, net, ep1, ep2):
    """strategy ladder: direct monolithic first (local geometry), hierarchical channel fallback"""
    p1=(ep1[0],ep1[1]); p2=(ep2[0],ep2[1])
    dist = math.hypot(p2[0]-p1[0],p2[1]-p1[1])
    # strategy 0: direct monolithic - best for local/northern nets
    r = hr.r
    res,msg = r.route(net,p1,p2,maxiter=200000,
                      margin_w=18,margin_e=18,margin_n=18,margin_s=24,
                      surf_cost=2, via_cost=6)
    if res:
        # wrap into hier-result shape for assembler: single continuous path
        return {"esc1":res["path"],"esc2":[res["path"][-1]],"transit":((res["path"][-1][0]*hr.G,res["path"][-1][1]*hr.G),(res["path"][-1][0]*hr.G,res["path"][-1][1]*hr.G),"In3.Cu"),"net":net,"iters":res["iters"],"elapsed":res["elapsed"],"seeds":(None,None),"direct":True}, "direct"
    # strategy 1: hierarchical south channel lanes
    for lane in (58.0, 57.5, 58.5):
        res,msg = hr.route_net(net,ep1,ep2,lane_y=lane)
        if res: return res,"hier-south-y"+str(lane)
    return None,"all strategies failed"

def process_net(hr, ec_getter, net):
    """full pipeline for one net. returns (status, detail)"""
    isl = oracle_net(net)
    if isl<=1:
        return "skip-connected",""
    log(net+": %d islands - locating endpoints" % isl)
    ps = pad_info_model(net)
    if len(ps)<2: return "fail","no pads in model"
    # for 2-pad nets endpoints trivial; multi-pad: use farthest pair heuristic (improvable)
    ep1,ep2 = ps[0],ps[-1]
    res,how = route_strategies(hr,net,ep1,ep2)
    if not res:
        return "noroute",how
    if res.get("direct"):
        # direct monolithic path: compress cells + endpoint stubs only
        from pathassemble import compress_cells
        c = compress_cells(res["esc1"], hr.G)
        geo={"segs":[],"vias":[],"net":net}
        ep1xy = (res["esc1"][0][0]*hr.G, res["esc1"][0][1]*hr.G)
        ep2xy = (res["esc1"][-1][0]*hr.G, res["esc1"][-1][1]*hr.G)
        geo["segs"].append((ep1[0],ep1[1],ep1xy[0],ep1xy[1],ep1[2]))
        LAYERN=["F.Cu","In3.Cu","In4.Cu","B.Cu"]
        for s in c["segs"]:
            lay = s[4]
            if isinstance(lay,int): lay = LAYERN[lay]
            geo["segs"].append((s[0],s[1],s[2],s[3],lay))
        for vv in c["vias"]:
            geo["vias"].append(vv)
        # end junction + stub
        endl = res["esc1"][-1][2]
        endlname = LAYERN[endl] if isinstance(endl,int) else endl
        if endlname != ep2[2]:
            geo["vias"].append((ep2xy[0],ep2xy[1]))
        geo["segs"].append((ep2xy[0],ep2xy[1],ep2[0],ep2[1],ep2[2]))
    else:
        geo = assemble(res,ep1,ep2,G=hr.G)
    ec = ec_getter()
    bad = validate_geometry(ec,geo,net)
    if bad:
        return "dirty","%d/%d violations %s" % (len(bad),len(geo["segs"])+len(geo["vias"]),str(bad[:1])[:100])
    ntr,nvi = inject_geometry(geo,net)
    isl2 = oracle_net(net)
    if isl2>=isl:
        return "nogain","injected %dtr/%dvi but islands %d->%d" % (ntr,nvi,isl,isl2)
    return "routed","%s %dtr/%dvi islands %d->%d" % (how,ntr,nvi,isl,isl2)

if __name__=="__main__":
    print("endgame driver ready - configure netlist after round4 adoption", flush=True)
