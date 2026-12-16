# master_pipeline4.py - post-round4 endgame automation
# usage: python master_pipeline4.py <stage>
# stages: eval | adopt | restitch-scan | restitch-inject
import sys, os, json, shutil, math
sys.stdout.reconfigure(encoding="utf-8")
TMP = r"C:\Users\wangcw\AppData\Local\Temp"
KD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad"
TOOLS = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools"
sys.path.insert(0, TOOLS)
BOARD = KD + r"\test_route.kicad_pcb"
SES = TMP + r"\tr4_out.ses"

def oracle_all(boardpath):
    import pcbnew
    board = pcbnew.LoadBoard(boardpath)
    conn = board.GetConnectivity()
    def mm(v): return pcbnew.ToMM(v)
    def pkey(pos): return (round(mm(pos.x),3),round(mm(pos.y),3))
    netpads={}
    for fp in board.GetFootprints():
        for p in fp.Pads():
            netpads.setdefault(p.GetNetname(),[]).append(p)
    broken={}
    for net,pads in netpads.items():
        if len(pads)<2 or net=="" or net.startswith("unconnected"): continue
        parent=list(range(len(pads)))
        def find(x):
            while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
            return x
        def union(a,b):
            ra,rb=find(a),find(b)
            if ra!=rb: parent[ra]=rb
        pp=[pkey(p.GetPosition()) for p in pads]
        for i in range(len(pads)):
            hits=set()
            for it in conn.GetConnectedItems(pads[i]):
                if type(it).__name__=="PAD": hits.add(pkey(it.GetPosition()))
            for j in range(i+1,len(pads)):
                if pp[j] in hits: union(i,j)
        nisl=len(set(find(i) for i in range(len(pads))))
        if nisl>1: broken[net]=nisl
    return broken

def stage_eval():
    import pcbnew
    if not os.path.exists(SES):
        print("no SES yet"); return
    work = TMP+r"\eval4_work.kicad_pcb"
    shutil.copy(BOARD, work)
    shutil.copy(KD+r"\test_route.kicad_pro", TMP+r"\eval4_work.kicad_pro")
    board = pcbnew.LoadBoard(work)
    r = board.ImportSpecctraSES(SES)
    print("SES import result:", r, flush=True)
    pcbnew.SaveBoard(work, board)
    before = oracle_all(BOARD)
    after = oracle_all(work)
    fixed=[n for n in before if n not in after]
    regressed=[n for n in after if n not in before]
    improved=[n for n in before if n in after and after[n]<before[n]]
    print("oracle before:",len(before)," after:",len(after), flush=True)
    print("FIXED:",fixed, flush=True)
    print("improved:",improved, flush=True)
    print("REGRESSED:",regressed, flush=True)
    b2=pcbnew.LoadBoard(work)
    nl=sum(1 for t in b2.GetTracks() if t.IsLocked())
    print("locked pieces:",nl, flush=True)
    json.dump({"before":before,"after":after,"fixed":fixed,"regressed":regressed,"locked":nl},
              open(TMP+r"\eval4_result.json","w"),indent=1)
    print("EVAL DONE - review then run: adopt", flush=True)

def stage_adopt():
    ts = __import__("datetime").datetime.now().strftime("%H%M%S")
    bak = KD+r"\test_route.pre-round4."+ts+r".bak"
    shutil.copy(BOARD, bak)
    print("backup:", bak, flush=True)
    work = TMP+r"\eval4_work.kicad_pcb"
    if not os.path.exists(work):
        print("run eval first!"); return
    shutil.copy(work, BOARD)
    print("ADOPTED round4 SES into master", flush=True)
    print("NEXT: refill via MCP fill_zones, then extract model, then restitch-scan", flush=True)

def extract_model():
    # refresh exactcopper model from master
    import pcbnew
    board = pcbnew.LoadBoard(BOARD)
    def mm(v): return pcbnew.ToMM(v)
    tracks=[]; pads=[]; vias=[]; zones=[]
    items=[]
    trk = board.GetTracks()
    try:
        for t in trk: items.append(t)
    except TypeError:
        pass
    for t in items:
        tn=type(t).__name__
        if tn=="PCB_TRACK":
            tracks.append({"x1":mm(t.GetStart().x),"y1":mm(t.GetStart().y),"x2":mm(t.GetEnd().x),"y2":mm(t.GetEnd().y),
                           "w":mm(t.GetWidth()),"layer":t.GetLayerName(),"net":t.GetNetname()})
        elif tn=="PCB_VIA":
            vias.append({"x":mm(t.GetPosition().x),"y":mm(t.GetPosition().y),"size":mm(t.GetWidth()),"drill":mm(t.GetDrill()),"net":t.GetNetname()})
    for fp in board.GetFootprints():
        ref=fp.GetReference()
        for p in fp.Pads():
            pads.append({"ref":ref,"pad":p.GetNumber(),"net":p.GetNetname(),
                         "x":mm(p.GetPosition().x),"y":mm(p.GetPosition().y),
                         "w":mm(p.GetSizeX()),"h":mm(p.GetSizeY()),
                         "rot":p.GetOrientation().AsDegrees() if hasattr(p.GetOrientation(),"AsDegrees") else 0,
                         "shape":str(p.GetShape()),"back":fp.GetLayer()==pcbnew.B_Cu,"type":str(p.GetAttribute())})
    for z in board.Zones():
        for li in range(64):
            try: pl = z.GetFilledPolysList(li)
            except Exception: continue
            if not pl: continue
            lname = pcbnew.LayerName(li)
            for pi in range(pl.OutlineCount()):
                outl = pl.Outline(pi)
                pts=[]
                for vi in range(outl.PointCount()):
                    pt = outl.GetPoint(vi) if hasattr(outl,"GetPoint") else outl.CPoint(vi)
                    pts.append([mm(pt.x),mm(pt.y)])
                if len(pts)>=3:
                    zones.append({"net":z.GetNetname(),"layer":lname,"pts":pts})
    json.dump({"tracks":tracks,"pads":pads,"vias":vias,"zones":zones},
              open(TMP+r"\exactcopper_live.json","w"))
    print("model extracted: %dtrk %dpads %dvias %dzpolys" % (len(tracks),len(pads),len(vias),len(zones)), flush=True)

if __name__=="__main__":
    st = sys.argv[1] if len(sys.argv)>1 else "eval"
    if st=="eval": stage_eval()
    elif st=="adopt": stage_adopt()
    elif st=="extract": extract_model()
    elif st=="oracle":
        b = oracle_all(BOARD)
        print("master oracle broken:", len(b), json.dumps(b,indent=1)[:600], flush=True)
    else: print("unknown stage")
