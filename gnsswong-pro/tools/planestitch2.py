# planestitch2.py - consolidated post-round4 plane stitch tool
# usage: python planestitch2.py scan     -> rescan all island pads, produce stitch plan
#        python planestitch2.py inject  -> validate + inject locked stitches with oracle gate
import sys, os, json, math, heapq
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
from exactcheck import ExactCopper, pt_in_poly, seg_pt_dist

TMP = r"C:\Users\wangcw\AppData\Local\Temp"
KD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad"
BOARD = KD + r"\test_route.kicad_pcb"
GRID = 0.0625

def poly_contains(pts,x,y): return pt_in_poly(x,y,[tuple(p) for p in pts])

def get_islands(net):
    """pcbnew connectivity -> list of island pad groups (excluding main)"""
    import pcbnew
    board = pcbnew.LoadBoard(BOARD)
    conn = board.GetConnectivity()
    def mm(v): return pcbnew.ToMM(v)
    def pkey(pos): return (round(mm(pos.x),3),round(mm(pos.y),3))
    pads=[]
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname()==net:
                pads.append((fp.GetReference(),str(p.GetNumber()),p))
    N=len(pads)
    if N<2: return []
    parent=list(range(N))
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    pp=[]
    for _,_,p in pads: pp.append(pkey(p.GetPosition()))
    for i in range(N):
        hits=set()
        for it in conn.GetConnectedItems(pads[i][2]):
            if type(it).__name__=="PAD": hits.add(pkey(it.GetPosition()))
        for j in range(i+1,N):
            if pp[j] in hits:
                ra,rb=find(i),find(j)
                if ra!=rb: parent[ra]=rb
    isl={}
    for i in range(N): isl.setdefault(find(i),[]).append(i)
    groups=sorted(isl.values(),key=lambda g:-len(g))
    out=[]
    for g in groups[1:]:  # skip main
        out.append([(pads[i][0]+"-"+pads[i][1], pp[i][0], pp[i][1]) for i in g])
    return out

def scan_stage():
    ec = ExactCopper(TMP+r"\exactcopper_live.json")
    report={}
    for net in ["GND","+3V3"]:
        islands = get_islands(net)
        print(net+": "+str(len(islands))+" minor islands", flush=True)
        for group in islands:
            name = group[0][0]
            px,py = group[0][1],group[0][2]
            # pad layer
            side="B.Cu"
            for p in ec.pads:
                if math.hypot(p["x"]-px,p["y"]-py)<0.3:
                    side = "B.Cu" if p.get("back") else "F.Cu"; break
            # fragments containing pad
            frags=[]
            for z in ec.zones:
                if z["net"]!=net or z["layer"]!=side: continue
                if poly_contains(z["pts"],px,py): frags.append(z["pts"])
            # scan barrel-valid via positions
            best=None
            for rstep in range(4,32):
                r = rstep*0.125
                nang = max(8,int(6.2832*r/0.125)+2)
                for k in range(nang):
                    ang=k*6.2832/nang
                    cx=px+r*math.cos(ang); cy=py+r*math.sin(ang)
                    probs = ec.check_via(cx,cy,net,via_size=0.3,clearance=0.13)
                    if probs: continue
                    # distance to fragment (negative=inside)
                    if frags:
                        dd = min(dist_to_poly_fg(frags,cx,cy) for fg in [frags])
                        gap = max(0.0,dd)
                    else:
                        gap = r
                    score=(round(gap,2),r)
                    if best is None or score<best[2]:
                        best=(round(cx,3),round(cy,3),score,gap)
                if best and best[3]<=0 and r>1.5: break
            if best:
                members = ",".join(g[0] for g in group)
                print("  "+name+" ("+members+") via@(%.3f,%.3f) gap=%.2f %s" % (best[0],best[1],best[3],side), flush=True)
                report[name]={"net":net,"via":[best[0],best[1]],"side":side,"pad":[px,py],"members":members,"gap":best[3]}
            else:
                print("  "+name+": no valid via position", flush=True)
    json.dump(report,open(TMP+r"\stitchplan_live.json","w"),indent=1)
    print("SCAN DONE -> stitchplan_live.json", flush=True)

def dist_to_poly_fg(frags,x,y):
    best=1e9
    for pts in frags:
        inside = poly_contains(pts,x,y)
        n=len(pts); d=1e9
        for i in range(n):
            x1,y1=pts[i]; x2,y2=pts[(i+1)%n]
            d=min(d,seg_pt_dist(x1,y1,x2,y2,x,y))
        best = min(best, -d if inside else d)
    return best

if __name__=="__main__":
    st = sys.argv[1] if len(sys.argv)>1 else "scan"
    if st=="scan": scan_stage()
    else: print("inject stage: use after scan review")
