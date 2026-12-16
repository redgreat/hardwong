# hierrouter3.py - direct-transit hierarchical routing: A* escapes + geometric channel transit
import sys, math, time, json
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
from astroute4 import AStarRouter4, compress

def find_seed_cells(ec, net, padpos, padlayer, G, clr, w, maxring=8):
    px,py = padpos
    scx,scy = round(px/G), round(py/G)
    seeds=[]
    for ring in range(0,maxring+1):
        found=[]
        for dx in range(-ring,ring+1):
            for dy in range(-ring,ring+1):
                if max(abs(dx),abs(dy))!=ring: continue
                cx,cy = scx+dx, scy+dy
                x,y = cx*G, cy*G
                v = ec.check_track(px,py,x,y,padlayer,w,net,clearance=clr)
                hard=[q for q in v if q[0]!="zone" and q[1]!=net]
                if not hard:
                    found.append((cx,cy,padlayer,x,y))
        if found:
            seeds.extend(found)
            if len(seeds)>=4: break
    return seeds

class HierRouter3:
    def __init__(self, jsonpath, grid=0.25, clr=0.13, w=0.12, via_size=0.3):
        self.r = AStarRouter4(jsonpath, grid=grid, clr=clr, w=w, via_size=via_size)
        self.r.trust_start = True
        self.ec = self.r.ec
        self.G = grid
        self.clr=clr; self.w=w
    def check_line(self, net, x1,y1,x2,y2, layer):
        v = self.ec.check_track(x1,y1,x2,y2,layer,self.w,net,clearance=self.clr)
        return [q for q in v if q[0]!="zone" and q[1]!=net]
    def route_net(self, net, ep1, ep2, lane_y=58.0, transit_layer="In3.Cu", maxiter=120000):
        """seeded escapes + direct lane transit"""
        G=self.G
        p1=(ep1[0],ep1[1]); p2=(ep2[0],ep2[1])
        seeds1 = find_seed_cells(self.ec,net,p1,ep1[2],G,self.clr,self.w)
        seeds2 = find_seed_cells(self.ec,net,p2,ep2[2],G,self.clr,self.w)
        if not seeds1 or not seeds2:
            return None,"no seeds s1:%d s2:%d" % (len(seeds1),len(seeds2))
        s1=seeds1[0]; s2=seeds2[0]
        a=(s1[0]*G,s1[1]*G); b=(s2[0]*G,s2[1]*G)
        # channel entry/exit points: on lane at endpoints' x
        t1=(a[0],lane_y); t2=(b[0],lane_y)
        # transit: straight line on lane - validate
        trblk = self.check_line(net,t1[0],t1[1],t2[0],t2[1],transit_layer)
        if trblk:
            return None,"transit blocked "+str(trblk[:2])
        # escape legs with A* (small windows)
        legs=[(a,t1,"esc1"),(t2,b,"esc2")]
        full=[]; total_it=0
        t0=time.time()
        legpaths=[]
        for la,lb,nm in legs:
            res,msg = self.r.route(net,la,lb,maxiter=maxiter,
                                   margin_w=14,margin_e=14,margin_n=14,margin_s=14,
                                   surf_cost=2, via_cost=6)
            if not res:
                return None,nm+" fail: "+msg
            total_it+=res["iters"]
            legpaths.append(res["path"])
        # assemble: esc1 path + transit + esc2 path
        # note: layer transitions at lane endpoints need vias - record as waypoint structure
        el=time.time()-t0
        return {"esc1":legpaths[0],"esc2":legpaths[1],"transit":(t1,t2,transit_layer),
                "iters":total_it,"elapsed":el,"seeds":(s1,s2),"net":net}, "ok"

if __name__=="__main__":
    hr = HierRouter3(r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json")
    d = json.load(open(r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json"))
    def padinfo(net):
        out=[]
        for p in d["pads"]:
            if p["net"]==net:
                out.append((p["x"],p["y"],"B.Cu" if p.get("back") else "F.Cu",p["ref"]+"-"+str(p["pad"])))
        return out
    for net in ["/IMU_MISO","/SWDIO","/MIC_PDM_DATA"]:
        ps = padinfo(net)
        if len(ps)<2: print(net+": pads?"); continue
        ep1=ps[0]; ep2=ps[-1]
        print(net+" %s->%s ..." % (ep1[3],ep2[3]), flush=True)
        t0=time.time()
        res,msg = hr.route_net(net,ep1,ep2)
        el=time.time()-t0
        if res:
            print(net+": ROUTED esc1cells%d esc2cells%d %.0fs" % (len(res["esc1"]),len(res["esc2"]),el), flush=True)
        else:
            print(net+": FAIL %s %.0fs" % (msg,el), flush=True)
    print("HIER3 DONE", flush=True)
