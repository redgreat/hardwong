# coneevict.py - surgical micro-eviction around a trapped pad
# scan: inventory foreign copper within radius of pad
# sim: simulate rip -> count escape improvement (open dirs + barrel positions)
# rip: execute with backup, return ripped manifest for re-route queue
import sys, math, json, time
sys.stdout.reconfigure(encoding="utf-8")

def scan_cone(model_path, cx, cy, radius, exclude_net):
    """inventory foreign tracks/vias within radius of (cx,cy)"""
    model = json.load(open(model_path, encoding="utf-8"))
    hits = {"tracks":[], "vias":[], "pads":[]}
    for t in model["tracks"]:
        if t["net"]==exclude_net: continue
        # segment closest approach to (cx,cy)
        x1,y1,x2,y2 = t["x1"],t["y1"],t["x2"],t["y2"]
        dx,dy = x2-x1,y2-y1
        L2 = dx*dx+dy*dy
        if L2<1e-9: d = math.hypot(x1-cx,y1-cy)
        else:
            tt = max(0,min(1,((cx-x1)*dx+(cy-y1)*dy)/L2))
            d = math.hypot(x1+tt*dx-cx, y1+tt*dy-cy)
        if d <= radius + t.get("w",0.12)/2:
            hits["tracks"].append({"net":t["net"],"layer":t["layer"],"x1":x1,"y1":y1,"x2":x2,"y2":y2,"w":t.get("w",0.12),"d":round(d,3)})
    for v in model.get("vias",[]):
        if v["net"]==exclude_net: continue
        d = math.hypot(v["x"]-cx, v["y"]-cy)
        if d <= radius + v.get("size",0.5)/2:
            hits["vias"].append({"net":v["net"],"x":v["x"],"y":v["y"],"size":v.get("size",0.5),"d":round(d,3)})
    return hits

def summarize(hits):
    bynet={}
    for t in hits["tracks"]: bynet.setdefault(t["net"],{"trk":0,"via":0})["trk"]+=1
    for v in hits["vias"]: bynet.setdefault(v["net"],{"trk":0,"via":0})["via"]+=1
    return bynet

if __name__=="__main__":
    import sys as _s
    cx,cy,r = float(_s.argv[1]),float(_s.argv[2]),float(_s.argv[3])
    net = _s.argv[4] if len(_s.argv)>4 else ""
    hits = scan_cone(r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json", cx,cy,r, net)
    print("cone(%.2f,%.2f) r%.1f excl %s:" % (cx,cy,r,net))
    for netname,cnt in sorted(summarize(hits).items(), key=lambda kv:-kv[1]["trk"]):
        print("  %-24s trk%d via%d" % (netname,cnt["trk"],cnt["via"]))
    print("total trk%d via%d" % (len(hits["tracks"]),len(hits["vias"])))
