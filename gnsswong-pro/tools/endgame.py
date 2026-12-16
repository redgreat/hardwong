# endgame.py - final campaign orchestrator
# doctrine: trapped nets FIRST (with cone eviction), evicted nets LAST, oracle gate
import sys, os, math, json, time, shutil
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew

TOOLS = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools"
BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
LIVE  = r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json"
ALL6 = ["F.Cu","In1.Cu","In2.Cu","In3.Cu","In4.Cu","B.Cu"]

def log(m): print("[%s] %s" % (time.strftime("%H:%M:%S"),m), flush=True)

# trapped nets ordered by expected eviction cost (cheapest first)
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

def mm(v): return pcbnew.ToMM(v)
def pk(pos): return (round(mm(pos.x),3),round(mm(pos.y),3))

def pads_of_net(board, net):
    pads=[]
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname()==net:
                ls = p.GetLayerSet()
                pads.append({"ref":fp.GetReference(),"pad":str(p.GetPadName()),"pos":pk(p.GetPosition()),
                             "back":ls.Contains(pcbnew.B_Cu) and not ls.Contains(pcbnew.F_Cu),
                             "both":ls.Contains(pcbnew.B_Cu) and ls.Contains(pcbnew.F_Cu),"obj":p})
    return pads

def conn_islands(board, net):
    """connectivity islands: rootpad_idx -> members/tracks (using exact nm keys)"""
    conn = board.GetConnectivity()
    pads = pads_of_net(board, net)
    if len(pads)<2: return None,"lt2pads"
    N=len(pads); parent=list(range(N))
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    def union(a,b):
        ra,rb=find(a),find(b)
        if ra!=rb: parent[ra]=rb
    pkeys=[p["pos"] for p in pads]
    for i in range(N):
        items = conn.GetConnectedItems(pads[i]["obj"])
        others=set()
        for it in items:
            if type(it).__name__=="PAD":
                k=pk(it.GetPosition())
                for j in range(N):
                    if j!=i and pkeys[j]==k: others.add(j)
        for j in others: union(i,j)
    islands={}
    for i in range(N):
        islands.setdefault(find(i),[]).append(i)
    return {"islands":{r:sorted(ms) for r,ms in islands.items()},"pads":pads}, "ok"

def tkey(t):
    return "|".join(str(x) for x in (round(t["x1"],3),round(t["y1"],3),round(t["x2"],3),round(t["y2"],3),t["layer"]))

def cone_scan(d, cx, cy, radius, exclude_net):
    """foreign tracks+vias within radius, from model dict"""
    hits={"tracks":[],"vias":[]}
    for t in d["tracks"]:
        if t["net"]==exclude_net: continue
        x1,y1,x2,y2 = t["x1"],t["y1"],t["x2"],t["y2"]
        dx,dy = x2-x1,y2-y1
        L2 = dx*dx+dy*dy
        if L2<1e-9: dd = math.hypot(x1-cx,y1-cy)
        else:
            tt = max(0,min(1,((cx-x1)*dx+(cy-y1)*dy)/L2))
            dd = math.hypot(x1+tt*dx-cx, y1+tt*dy-cy)
        if dd <= radius + t.get("w",0.12)/2:
            hits["tracks"].append(dict(t))
    for v in d.get("vias",[]):
        if v["net"]==exclude_net: continue
        dd = math.hypot(v["x"]-cx, v["y"]-cy)
        if dd <= radius + v.get("size",0.5)/2:
            hits["vias"].append(dict(v))
    return hits

def escape_test(modelfile, padpos, layer, net, G=0.125):
    """count clear neighbor cells around pad on layer - in-memory model"""
    sys.path.insert(0,TOOLS)
    from exactcheck import ExactCopper
    ec = ExactCopper(modelfile)
    cnt=0; clearcells=[]
    px,py = padpos
    for ring in [1,2]:
        for i in range(8):
            ang = i*math.pi/4
            x = px+ring*G*math.cos(ang); y = py+ring*G*math.sin(ang)
            cx,cy = round(x/G)*G, round(y/G)*G
            vv = ec.check_track(cx,cy,cx+0.001,cy+0.001,layer,0.12,net,clearance=0.13)
            bad=[q for q in vv if q[0]!="zone" and q[1]!=net]
            if not bad:
                cnt+=1; clearcells.append((round(cx,3),round(cy,3)))
    return cnt, clearcells

def sim_rip_and_test(d, riptracks, ripvias, tests, tmpfile):
    """in-memory: remove rip items from model, run escape tests"""
    rt = set(tkey(t) for t in riptracks)
    rv = set((round(v["x"],3),round(v["y"],3)) for v in ripvias)
    d2 = dict(d)
    d2["tracks"] = [t for t in d["tracks"] if tkey(t) not in rt]
    d2["vias"] = [v for v in d.get("vias",[]) if (round(v["x"],3),round(v["y"],3)) not in rv]
    json.dump(d2, open(tmpfile,"w"))
    total=0
    for padpos,layer,net in tests:
        cnt,_ = escape_test(tmpfile, padpos, layer, net)
        total+=cnt
    return total

def refresh_model():
    try:
        import subprocess
        r = subprocess.run([r"E:\Program Files\KiCad\10.0\bin\python.exe", os.path.join(TOOLS,"exactcopper.py")],
                           capture_output=True, timeout=300)
        if os.path.exists(r"C:\Users\wangcw\AppData\Local\Temp\exactcopper.json"):
            shutil.copy(r"C:\Users\wangcw\AppData\Local\Temp\exactcopper.json", LIVE)
            return True
    except Exception as e:
        log("refresh exc "+str(e)[:80])
    return False

log("ENDGAME orchestrator start")
ts = time.strftime("%H%M%S")
shutil.copy(BOARD, BOARD+".bak-pre-endgame."+ts)
log("backup .bak-pre-endgame."+ts)

# diagnostics pass: report escape status per trapped net (no rips yet)
d = json.load(open(LIVE))
board = pcbnew.LoadBoard(BOARD)
for net,width in TRAPPED:
    pads = pads_of_net(board, net)
    if len(pads)<2:
        log(net+" lt2pads skip"); continue
    stat=[]
    for p in pads:
        layer = "B.Cu" if p["back"] else "F.Cu"
        cnt,cells = escape_test(LIVE, p["pos"], layer, net)
        stat.append("%s-%s %s esc%d" % (p["ref"],p["pad"],layer,cnt))
    log(net+": "+" | ".join(stat))
log("ENDGAME DIAG DONE")
