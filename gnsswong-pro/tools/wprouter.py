# wprouter.py - generalized waypoint-chain routing: freeform skeletons per net
import sys, math, time, json
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
from astroute4 import AStarRouter4
from hierrouter3 import find_seed_cells

class WpRouter:
    def __init__(self, jsonpath, grid=0.25, clr=0.13, w=0.12, via_size=0.3):
        self.r = AStarRouter4(jsonpath, grid=grid, clr=clr, w=w, via_size=via_size)
        self.r.trust_start = True
        self.ec = self.r.ec
        self.G = grid
        self.clr = clr; self.w = w
    def route_chain(self, net, ep1, ep2, waypoints, maxiter=100000):
        """route ep1 -> wp1 -> wp2 ... -> ep2. each leg A* with local window sized to leg.
        waypoints: list of (x,y) in mm. returns assembled path structure"""
        pts = [(ep1[0],ep1[1])] + list(waypoints) + [(ep2[0],ep2[1])]
        legs = [(pts[i],pts[i+1]) for i in range(len(pts)-1)]
        legpaths=[]
        total_it=0
        t0=time.time()
        for li,(a,b) in enumerate(legs):
            span = math.hypot(b[0]-a[0],b[1]-a[1])
            # window margins proportional to leg but bounded
            mw = 10 if span<15 else 14
            res,msg = self.r.route(net,a,b,maxiter=maxiter,
                                   margin_w=mw,margin_e=mw,margin_n=mw,margin_s=mw,
                                   surf_cost=2, via_cost=6)
            if not res:
                return None,"leg%d (%.1f,%.1f)->(%.1f,%.1f) %s" % (li,a[0],a[1],b[0],b[1],msg)
            total_it += res["iters"]
            legpaths.append(res["path"])
        el=time.time()-t0
        return {"legpaths":legpaths,"iters":total_it,"elapsed":el,"net":net,
                "ep1":ep1,"ep2":ep2,"waypoints":waypoints},"ok"

if __name__=="__main__":
    import json as J
    wr = WpRouter(r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json")
    d = J.load(open(r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json"))
    def padinfo(net):
        out=[]
        for p in d["pads"]:
            if p["net"]==net:
                out.append((p["x"],p["y"],"B.Cu" if p.get("back") else "F.Cu",p["ref"]+"-"+str(p["pad"])))
        return out
    # LTE_CTS: east-escape skeleton via In3 y47.5 corridor + east channel south + south channel west
    net="/LTE_CTS_1V8"
    ps = padinfo(net)
    ep1,ep2 = ps[0],ps[-1]  # U4-36 (83.1,47.2) F.Cu ; U8-3 (46.6,39.8) B.Cu
    print(net+" %s->%s waypoint-chain test..." % (ep1[3],ep2[3]), flush=True)
    skel = [(100.5,47.5),(100.5,58.0),(ep2[0],58.0)]
    res,msg = wr.route_chain(net,ep1,ep2,skel)
    if res:
        print(net+": CHAIN ROUTED iters%d %.0fs legs%d" % (res["iters"],res["elapsed"],len(res["legpaths"])), flush=True)
    else:
        print(net+": FAIL "+msg, flush=True)
    print("WPROUTE DONE", flush=True)
