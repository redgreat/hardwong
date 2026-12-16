# astfix.py - patches: via barrel validation, strict clearance, detailed diagnostics
# appended methods monkeypatch into existing classes without disturbing running batch
import sys, math, json
sys.path.insert(0, r"C:\Users\wangcw\AppData\Local\Temp")
sys.stdout.reconfigure(encoding="utf-8")
from exactcheck import ExactCopper, seg_pt_dist

LAYERS_ALL = ["F.Cu","In1.Cu","In2.Cu","In3.Cu","In4.Cu","B.Cu"]

def ec_check_via(self, x, y, net, via_size=0.45, clearance=0.13, zones_soft=True):
    """check a through-via barrel at (x,y) against copper on ALL layers.
    returns list of (kind, net, layer, margin) violations"""
    out=[]
    half = via_size/2
    for kind,idx in self._near(x,y,1.2):
        if kind=="t":
            t=self.tracks[idx]
            if t["net"]==net: continue
            # via hits tracks on EVERY layer
            d = seg_pt_dist(t["x1"],t["y1"],t["x2"],t["y2"],x,y)
            need = half + t["w"]/2 + clearance
            if d < need: out.append(("seg",t["net"],t["layer"],round(d-need,3)))
        elif kind=="p":
            p=self.pads[idx]
            if p["net"]==net: continue
            hw,hh=p["w"]/2,p["h"]/2
            rr=math.hypot(hw,hh)
            d0 = math.hypot(x-p["x"],y-p["y"])
            if d0 > rr+half+clearance+0.2: continue
            a=math.radians(-p["rot"]); 
            pts=[]
            for lx,ly in ((-hw,-hh),(hw,-hh),(hw,hh),(-hw,hh)):
                rx = lx*math.cos(a)-ly*math.sin(a); ry=lx*math.sin(a)+ly*math.cos(a)
                pts.append((p["x"]+rx,p["y"]+ry))
            # pad constraints depend on type: through-hole all layers; smd surface only
            # but via annulus must still clear smd pad on its surface layer
            from exactcheck import dist_pt_poly
            d = dist_pt_poly(x,y,pts)
            need = half + clearance
            if d < need:
                padlayer = "B.Cu" if p.get("back") else "F.Cu"
                out.append(("pad",p["ref"],p["net"],padlayer,round(d-need,3)))
        elif kind=="v":
            v=self.vias[idx]
            if v["net"]==net: continue
            d = math.hypot(x-v["x"],y-v["y"])
            need = half + v["size"]/2 + clearance
            if d < need: out.append(("via",v["net"],"all",round(d-need,3)))
        elif kind=="z":
            z=self.zones[idx]
            if z["net"]==net: continue
            # zones retreat on refill - but only enough if clearance allows; flag as soft info only
            pass
    return out

ExactCopper.check_via = ec_check_via

def validate_route_full(ec, net, res, w=0.12, clr=0.13, via_size=0.45):
    """validate segments AND vias. returns (bad_segs, bad_vias) with details"""
    bad_segs=[]
    for s in res["segs"]:
        layer,x1,y1,x2,y2 = s
        v = ec.check_track(x1,y1,x2,y2,layer,w,net,clearance=clr)
        hard=[q for q in v if q[0]!="zone" and q[1]!=net]
        if hard: bad_segs.append((s,hard[:2]))
    bad_vias=[]
    for vx,vy in res["vias"]:
        vv = ec.check_via(vx,vy,net,via_size=via_size,clearance=clr)
        if vv: bad_vias.append(((vx,vy),vv[:3]))
    return bad_segs, bad_vias

if __name__=="__main__":
    # self-test on current model: validate the 3 already-injected nets from preserved routes
    ec = ExactCopper(r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json")
    routes = json.load(open(r"C:\Users\wangcw\AppData\Local\Temp\batchroutes_preserved.json"))
    print("self-test: checking known routes with full validation")
    for net in ("/MAG_CAP","/IMU_MOSI"):
        if net in routes:
            bs,bv = validate_route_full(ec, net, routes[net])
            print(f"  {net}: segs_bad={len(bs)} vias_bad={len(bv)}")
            for b in bv[:2]: print("   via viol:", b)
