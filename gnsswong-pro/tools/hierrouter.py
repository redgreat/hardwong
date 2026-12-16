# hierrouter.py - hierarchical channel-guided routing for expanded board
# decomposes: endpoint escape -> channel transit -> endpoint escape
import sys, math, time, json
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
from astroute4 import AStarRouter4, compress

SOUTH_LANES = [57.5+0.5*i for i in range(9)]  # y57.5-61.5 lane centers
EAST_LANES = [99.5+0.5*i for i in range(9)]   # x99.5-103.5

class HierRouter:
    def __init__(self, jsonpath, grid=0.25, clr=0.13, w=0.12, via_size=0.3):
        self.r = AStarRouter4(jsonpath, grid=grid, clr=clr, w=w, via_size=via_size)
        self.G = grid
    def pick_transit(self, p1, p2):
        """decide channel strategy: south dive for most, east for east-side"""
        # default: south channel
        return "south"
    def route_net(self, net, p1, p2, lane_y=None, maxiter_per_leg=120000):
        """route via south channel: A->ws ... we->B with waypoints on lane"""
        G = self.G
        ly = lane_y or SOUTH_LANES[2]
        # waypoints: vertically below/above endpoints on the lane
        w1 = (p1[0], ly)
        w2 = (p2[0], ly)
        legs = [(p1,w1),(w1,w2),(w2,p2)]
        allpath=[]
        total_it=0
        t0=time.time()
        seg_results=[]
        for li,(a,b) in enumerate(legs):
            # directional margins: generous all around for channel legs
            res,msg = self.r.route(net,a,b,maxiter=maxiter_per_leg,
                                   margin_w=12,margin_e=12,margin_n=12,margin_s=12,
                                   surf_cost=2, via_cost=6)
            if not res:
                return None, "leg%d fail: %s" % (li,msg)
            total_it += res["iters"]
            seg_results.append(res["path"])
        # concatenate paths (drop duplicate joint cells)
        full=[]
        for pi,pth in enumerate(seg_results):
            if pi==0: full.extend(pth)
            else: full.extend(pth[1:])
        el=time.time()-t0
        return {"path":full,"iters":total_it,"elapsed":el}, "ok legs:%d" % total_it

if __name__=="__main__":
    hr = HierRouter(r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json")
    d = json.load(open(r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json"))
    def netpads(net):
        return [(p["ref"],p["pad"],p["x"],p["y"]) for p in d["pads"] if p["net"]==net]
    # test: IMU_MISO - one of the hard long lines
    for net in ["/IMU_MISO","/SWDIO","/MIC_PDM_DATA"]:
        ps = netpads(net)
        if len(ps)<2:
            print(net+": pads? "+str(len(ps)), flush=True); continue
        p1=(ps[0][2],ps[0][3]); p2=(ps[-1][2],ps[-1][3])
        print(net+" (%.1f,%.1f)->(%.1f,%.1f) trying..." % (p1[0],p1[1],p2[0],p2[1]), flush=True)
        t0=time.time()
        res,msg = hr.route_net(net,p1,p2)
        el=time.time()-t0
        if res:
            c = compress(res["path"], hr.G)
            print(net+": ROUTED %dsegs %dvias %.0fs" % (len(c["segs"]),len(c["vias"]),el), flush=True)
        else:
            print(net+": FAIL %s %.0fs" % (msg,el), flush=True)
