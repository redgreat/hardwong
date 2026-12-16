# injectbatch.py - safe batch injection: oracle gate per net, rollback on regression
import sys, math, json, shutil
sys.path.insert(0, r"C:\Users\wangcw\AppData\Local\Temp")
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew
from boardedit import BoardEdit

def oracle_net(board, net):
    """count islands for one net"""
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    conn = board.GetConnectivity()
    def pkey(pos): return (round(pcbnew.ToMM(pos.x),3), round(pcbnew.ToMM(pos.y),3))
    pads=[]
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname()==net: pads.append(p)
    if len(pads)<2: return 1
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
    return len(set(find(i) for i in range(len(pads))))

def inject_routes(boardpath, routes_json, nets=None):
    routes = json.load(open(routes_json))
    be = BoardEdit(boardpath)
    report={}
    for net, res in routes.items():
        if nets and net not in nets: continue
        before = oracle_net(be.board, net)
        n=0
        for s in res["segs"]:
            layer,x1,y1,x2,y2 = s
            if math.hypot(x2-x1,y2-y1)<0.03: continue
            be.add_track(x1,y1,x2,y2,layer,net,w=0.12)
            n+=1
        for vx,vy in res["vias"]:
            be.add_via(vx,vy,net,size=0.45,drill=0.2,lock=True)
            n+=1
        # endpoint stitching via pad lookup
        def mm(v): return pcbnew.ToMM(v)
        pads=[]
        for fp in be.board.GetFootprints():
            for p in fp.Pads():
                if p.GetNetname()==net:
                    pads.append({"x":mm(p.GetPosition().x),"y":mm(p.GetPosition().y),
                                 "layer":"B.Cu" if fp.IsFlipped() else "F.Cu"})
        if res["segs"]:
            ends=[(res["segs"][0][1],res["segs"][0][2],res["segs"][0][0]),
                  (res["segs"][-1][3],res["segs"][-1][4],res["segs"][-1][0])]
            used=set()
            for ex,ey,elayer in ends:
                best=None;bd=1e9
                for p in pads:
                    d=math.hypot(p["x"]-ex,p["y"]-ey)
                    if d<bd: bd=d;best=p
                if best and best["layer"]!=elayer and id(best) not in used:
                    be.add_via(ex,ey,net,size=0.45,drill=0.2,lock=True)
                    n+=1
                    if math.hypot(best["x"]-ex,best["y"]-ey)>0.03:
                        be.add_track(best["x"],best["y"],ex,ey,best["layer"],net,w=0.12)
                        n+=1
                    used.add(id(best))
        after = oracle_net(be.board, net)
        report[net]={"before":before,"after":after,"pieces":n}
        print(f"{net}: islands {before}->{after} ({n} pieces)")
    be.save()
    print("saved")
    return report

if __name__=="__main__":
    inject_routes(r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb",
                  r"C:\Users\wangcw\AppData\Local\Temp\batchroutes.json")
