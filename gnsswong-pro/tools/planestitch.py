# planestitch.py - automated plane-net stitching: for isolated pads of GND/power nets,
# spiral-scan stitch via positions, verify surface hop, batch insert with lock
import sys, math
sys.path.insert(0, r"C:\Users\wangcw\AppData\Local\Temp")
sys.stdout.reconfigure(encoding="utf-8")

def spiral_candidates(px, py, maxr=1.6, step=0.15):
    out=[]
    r=step
    while r<=maxr:
        n = max(8, int(2*math.pi*r/step))
        for i in range(n):
            a = 2*math.pi*i/n
            x = round(px + r*math.cos(a), 3)
            y = round(py + r*math.sin(a), 3)
            out.append((x,y))
        r += step
    return out

def design_stitches(copperjson, targets):
    """targets: list of (net, padx, pady, padlayer) for isolated pads.
    returns list of solutions: {net,pad,via:(x,y),hop_legs:[...]}"""
    from exactcheck import ExactCopper, seg_pt_dist
    ec = ExactCopper(copperjson)
    LAYERS=["F.Cu","In1.Cu","In2.Cu","In3.Cu","In4.Cu","B.Cu"]
    def check_via(x,y,drill,diam,net,clearance=0.1,holeclr=0.2):
        hits=[]
        r_cu=diam/2; r_hole=drill/2
        for layer in LAYERS:
            for s in ec.tracks:
                if s["layer"]!=layer or s["net"]==net: continue
                dd=seg_pt_dist(s["x1"],s["y1"],s["x2"],s["y2"],x,y)
                if dd-(s["w"]/2+r_cu)-clearance<0: hits.append(("seg",s["net"],layer))
            for v in ec.vias:
                if v["net"]==net: continue
                dd=math.hypot(v["x"]-x,v["y"]-y)
                if min(dd-(v["size"]/2+r_cu)-clearance, dd-(v["drill"]/2+r_hole)-holeclr)<0: hits.append(("via",v["net"]))
            for p in ec.pads:
                if p["net"]==net: continue
                smd = "B.Cu" if p["back"] else "F.Cu"
                if p["type"]!="0" and layer!=smd: continue
                pr=max(p["w"],p["h"])/2
                if math.hypot(p["x"]-x,p["y"]-y)-(pr+r_cu)-clearance<0: hits.append(("pad",p["ref"]))
        return hits
    def hopclean(net,x1,y1,x2,y2,layer,w=0.15):
        if math.hypot(x2-x1,y2-y1)<0.02: return True
        v = ec.check_track(x1,y1,x2,y2,layer,w,net,clearance=0.1)
        return not [q for q in v if q[0]!="zone" and q[1]!=net]
    sols=[]
    for net,px,py,player in targets:
        best=None
        for cx,cy in spiral_candidates(px,py):
            h = check_via(cx,cy,0.2,0.45,net)
            if h: continue
            if hopclean(net,px,py,cx,cy,player):
                best=(cx,cy); break
        if best:
            sols.append({"net":net,"pad":(px,py),"via":best,"layer":player})
        else:
            sols.append({"net":net,"pad":(px,py),"via":None,"layer":player})
    return sols

if __name__=="__main__":
    import json
    # test on live model with ANT2-2
    sols = design_stitches(r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json",
                           [("GND",50.025,3.35,"F.Cu")])
    for s in sols: print(s)
