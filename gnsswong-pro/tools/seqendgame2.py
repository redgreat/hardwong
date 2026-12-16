# seqendgame2.py - corrected sequential endgame driver
# per net: oracle-skip -> 6layer route -> full validate (segs+vias+stitches) -> inject -> oracle gate -> refresh
import sys, json, time, math, shutil, subprocess
sys.path.insert(0, r"C:\Users\wangcw\AppData\Local\Temp")
sys.stdout.reconfigure(encoding="utf-8")

BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
TMP = r"C:\Users\wangcw\AppData\Local\Temp"
PY = r"E:\Program Files\KiCad\10.0\bin\python.exe"

def refresh_model():
    subprocess.run([PY, TMP+r"\exactcopper.py"], capture_output=True, timeout=300)
    shutil.copy(TMP+r"\exactcopper.json", TMP+r"\exactcopper_live.json")

def pad_info(net):
    """query pad positions+layers for net from live board"""
    import pcbnew
    board = pcbnew.LoadBoard(BOARD)
    out=[]
    def mm(v): return pcbnew.ToMM(v)
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname()==net:
                out.append({"x":mm(p.GetPosition().x),"y":mm(p.GetPosition().y),
                            "layer":"B.Cu" if fp.IsFlipped() else "F.Cu",
                            "ref":fp.GetReference(),"pad":p.GetPadNumber()})
    return out

def nearest_pad(pads, x, y):
    best=None;bd=1e9
    for p in pads:
        d=math.hypot(p["x"]-x,p["y"]-y)
        if d<bd: bd=d;best=p
    return best,bd

def build_stitches(ec, net, res, pads, clr=0.13):
    """produce validated endpoint connections. returns (pieces, ok, detail)"""
    pieces=[]
    if not res["segs"]:
        return [], False, "no segs"
    ends=[("start",res["segs"][0][1],res["segs"][0][2],res["start_layer"]),
          ("end",res["segs"][-1][3],res["segs"][-1][4],res["end_layer"])]
    for tag,ex,ey,elayer in ends:
        p,dist = nearest_pad(pads, ex, ey)
        if not p: return [], False, f"{tag} no pad"
        if p["layer"]==elayer:
            # surface hop pad<->endpoint on same layer
            if dist>0.03:
                v = ec.check_track(p["x"],p["y"],ex,ey,elayer,0.12,net,clearance=clr)
                hard=[q for q in v if q[0]!="zone" and q[1]!=net]
                if hard: return [], False, f"{tag} hop blocked {hard[:1]}"
                pieces.append(("track",elayer,p["x"],p["y"],ex,ey))
        else:
            # need barrel-valid stitch via; search spiral around endpoint
            from astroute2 import find_stitch_via
            sv = find_stitch_via(ec, net, ex, ey, clr=clr)
            if not sv: return [], False, f"{tag} no stitch via pos"
            vx,vy = sv
            # via barrel valid by construction. surface hop pad<->via:
            v = ec.check_track(p["x"],p["y"],vx,vy,p["layer"],0.12,net,clearance=clr)
            hard=[q for q in v if q[0]!="zone" and q[1]!=net]
            if hard: return [], False, f"{tag} stitch hop blocked {hard[:1]}"
            # inner connection endpoint<->via on elayer if offset:
            if math.hypot(vx-ex,vy-ey)>0.03:
                v2 = ec.check_track(ex,ey,vx,vy,elayer,0.12,net,clearance=clr)
                hard2=[q for q in v2 if q[0]!="zone" and q[1]!=net]
                if hard2: return [], False, f"{tag} inner link blocked {hard2[:1]}"
                pieces.append(("track",elayer,ex,ey,vx,vy))
            pieces.append(("via",vx,vy))
            if math.hypot(p["x"]-vx,p["y"]-vy)>0.03:
                pieces.append(("track",p["layer"],p["x"],p["y"],vx,vy))
    return pieces, True, "ok"

def seq_run(targets):
    import astroute3
    from exactcheck import ExactCopper
    from astfix import validate_route_full
    from boardedit import BoardEdit
    import pcbnew
    log=[]
    for net, p1, p2 in targets:
        t0=time.time()
        r = astroute3.AStarRouter3(TMP+r"\exactcopper_live.json")
        res = r.route(net, p1, p2)
        if not res:
            print(f"{net}: NO ROUTE", flush=True); log.append((net,"noroute")); continue
        bs,bv = validate_route_full(r.ec, net, res)
        if bs or bv:
            print(f"{net}: VALIDATION FAIL s{len(bs)}/v{len(bv)}", flush=True)
            log.append((net,"valfail")); continue
        pads = pad_info(net)
        pieces, ok, detail = build_stitches(r.ec, net, res, pads)
        if not ok:
            print(f"{net}: STITCH FAIL {detail}", flush=True)
            log.append((net,"stitchfail")); continue
        # inject: route + stitch pieces, oracle gated
        be = BoardEdit(BOARD)
        def mm(v): return pcbnew.ToMM(v)
        from injectbatch import oracle_net
        before = oracle_net(be.board, net)
        n=0
        for s in res["segs"]:
            layer,x1,y1,x2,y2 = s
            if math.hypot(x2-x1,y2-y1)<0.03: continue
            be.add_track(x1,y1,x2,y2,layer,net,w=0.12); n+=1
        for vx,vy in res["vias"]:
            be.add_via(vx,vy,net,size=0.45,drill=0.2,lock=True); n+=1
        for pc in pieces:
            if pc[0]=="track":
                _,lay,tx1,ty1,tx2,ty2 = pc
                be.add_track(tx1,ty1,tx2,ty2,lay,net,w=0.12); n+=1
            elif pc[0]=="via":
                be.add_via(pc[1],pc[2],net,size=0.45,drill=0.2,lock=True); n+=1
        after = oracle_net(be.board, net)
        if after < before:
            be.save()
            refresh_model()
            print(f"{net}: INJECTED {before}->{after} ({n}p, {time.time()-t0:.0f}s)", flush=True)
            log.append((net,"ok"))
        else:
            print(f"{net}: ORACLE NO-GAIN {before}->{after} - rolled back", flush=True)
            log.append((net,"nogain"))
    json.dump(log, open(TMP+r"\seq2log.json","w"))
    print("SEQ2 COMPLETE", flush=True)

if __name__=="__main__":
    eps = json.load(open(TMP+r"\simplebroken.json"))
    mp = json.load(open(TMP+r"\multipads.json"))
    order = ["/MAG_CAP","/SYS_BB_L1","/IMU_MOSI","/IMU_MISO","/CHG_BATP","/SWDIO","/MIC_PDM_DATA","/MCU_LTE_RTS","/LTE_CTS_1V8","/LTE_RTS_1V8","/GNSS_PWR_EN","/EMMC_D3"]
    targets=[]
    for net in order:
        if net in eps:
            targets.append((net, eps[net][0]["pos"], eps[net][1]["pos"]))
    for net,ep in mp.items():
        targets.append((net, ep["p1"], ep["p2"]))
    seq_run(targets)
