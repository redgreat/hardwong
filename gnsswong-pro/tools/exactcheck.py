# exactcheck.py - accurate clearance checker using pcbnew-extracted copper (tracks+pads+vias+zones)
import sys, math, json
sys.stdout.reconfigure(encoding="utf-8")

def seg_pt_dist(x1,y1,x2,y2,px,py):
    dx,dy=x2-x1,y2-y1; L2=dx*dx+dy*dy
    if L2==0: return math.hypot(px-x1,py-y1)
    t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L2))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy))

def seg_seg_dist(a,b):
    x1,y1,x2,y2=a; x3,y3,x4,y4=b
    # check intersection
    d1x,d1y=x2-x1,y2-y1; d2x,d2y=x4-x3,y4-y3
    den = d1x*d2y-d1y*d2x
    if abs(den)>1e-12:
        t=((x3-x1)*d2y-(y3-y1)*d2x)/den
        u=((x3-x1)*d1y-(y3-y1)*d1x)/den
        if 0<=t<=1 and 0<=u<=1: return 0.0
    return min(seg_pt_dist(x1,y1,x2,y2,x3,y3),seg_pt_dist(x1,y1,x2,y2,x4,y4),
               seg_pt_dist(x3,y3,x4,y4,x1,y1),seg_pt_dist(x3,y3,x4,y4,x2,y2))

def pt_in_poly(px,py,pts):
    inside=False; n=len(pts); j=n-1
    for i in range(n):
        xi,yi=pts[i]; xj,yj=pts[j]
        if ((yi>py)!=(yj>py)) and (px<(xj-xi)*(py-yi)/(yj-yi+1e-30)+xi):
            inside=not inside
        j=i
    return inside

def dist_pt_poly(px,py,pts):
    if pt_in_poly(px,py,pts): return 0.0
    best=1e9; n=len(pts)
    for i in range(n):
        x1,y1=pts[i]; x2,y2=pts[(i+1)%n]
        best=min(best,seg_pt_dist(x1,y1,x2,y2,px,py))
    return best

def dist_seg_poly(x1,y1,x2,y2,pts):
    # sample-based approximation: endpoints + midpoint checks + edge intersections
    if pt_in_poly(x1,y1,pts) or pt_in_poly(x2,y2,pts): return 0.0
    best=1e9; n=len(pts)
    for i in range(n):
        ex1,ey1=pts[i]; ex2,ey2=pts[(i+1)%n]
        d = seg_seg_dist((x1,y1,x2,y2),(ex1,ey1,ex2,ey2))
        best=min(best,d)
    return best

class ExactCopper:
    def __init__(self, jsonpath):
        d = json.load(open(jsonpath))
        self.tracks = d["tracks"]; self.pads=d["pads"]; self.vias=d["vias"]; self.zones=d["zones"]
        # spatial grid index
        self.grid={}
        self.GS=2.0
        def cells(x,y,rad):
            return [(int((x+dx)//self.GS),int((y+dy)//self.GS)) for dx in (-rad,0,rad) for dy in (-rad,0,rad)]
        def add(kind,idx,xs,ys,rad=0.5):
            keys=set()
            for x in xs:
                for y in ys:
                    for c in cells(x,y,rad): keys.add(c)
            for c in keys:
                self.grid.setdefault(c,[]).append((kind,idx))
        for i,t in enumerate(self.tracks):
            add("t",i,[t["x1"],t["x2"],(t["x1"]+t["x2"])/2],[t["y1"],t["y2"],(t["y1"]+t["y2"])/2])
        for i,p in enumerate(self.pads):
            r = math.hypot(p["w"],p["h"])/2
            add("p",i,[p["x"]],[p["y"]],r+0.5)
        for i,v in enumerate(self.vias):
            add("v",i,[v["x"]],[v["y"]])
        for i,z in enumerate(self.zones):
            xs=[p[0] for p in z["pts"]]; ys=[p[1] for p in z["pts"]]
            # bbox cells
            x0,x1=min(xs),max(xs); y0,y1=min(ys),max(ys)
            for gx in range(int(x0//self.GS),int(x1//self.GS)+1):
                for gy in range(int(y0//self.GS),int(y1//self.GS)+1):
                    self.grid.setdefault((gx,gy),[]).append(("z",i))
    def _near(self,x,y,rad):
        out=[]
        for gx in range(int((x-rad)//self.GS),int((x+rad)//self.GS)+1):
            for gy in range(int((y-rad)//self.GS),int((y+rad)//self.GS)+1):
                out.extend(self.grid.get((gx,gy),[]))
        # dedupe
        seen=set(); res=[]
        for k in out:
            if k not in seen: seen.add(k); res.append(k)
        return res
    def _near_seg(self,x1,y1,x2,y2,rad):
        mx,my=(x1+x2)/2,(y1+y2)/2
        r = rad + math.hypot(x2-x1,y2-y1)/2
        return self._near(mx,my,r)
    def check_track(self,x1,y1,x2,y2,layer,W,net,clearance=0.127,zones_soft=True,skip_zones=False):
        """violations list. zones: GND pours retreat so treated as soft (only flagged if very close)"""
        out=[]
        half = W/2
        for kind,idx in self._near_seg(x1,y1,x2,y2,1.2):
            if kind=="t":
                t=self.tracks[idx]
                if t["net"]==net or t["layer"]!=layer: continue
                d = seg_seg_dist((x1,y1,x2,y2),(t["x1"],t["y1"],t["x2"],t["y2"]))
                need = half + t["w"]/2 + clearance
                if d < need: out.append(("seg",t["net"],t["layer"],round(d-need,3)))
            elif kind=="p":
                p=self.pads[idx]
                if p["net"]==net: continue
                padlayer = "B.Cu" if p.get("back") else "F.Cu"
                if layer != padlayer and p.get("type")!="0": continue
                # rect approx with rotation
                hw,hh=p["w"]/2,p["h"]/2
                rr=math.hypot(hw,hh)
                # quick reject
                d0 = seg_pt_dist(x1,y1,x2,y2,p["x"],p["y"])
                if d0 > rr+half+clearance+0.3: continue
                # rect corners rotated
                a=math.radians(-p["rot"]); ca,sa=math.cos(a),math.sin(a)
                pts=[]
                for lx,ly in ((-hw,-hh),(hw,-hh),(hw,hh),(-hw,hh)):
                    rx = lx*math.cos(a)-ly*math.sin(a); ry=lx*math.sin(a)+ly*math.cos(a)
                    pts.append((p["x"]+rx,p["y"]+ry))
                d = dist_seg_poly(x1,y1,x2,y2,pts)
                need = half + clearance
                if d < need: out.append(("pad",p["ref"],p["net"],round(d-need,3)))
            elif kind=="v":
                v=self.vias[idx]
                if v["net"]==net: continue
                d = seg_pt_dist(x1,y1,x2,y2,v["x"],v["y"])
                need = half + v["size"]/2 + clearance
                if d < need: out.append(("via",v["net"],round(d,3),round(d-need,3)))
            elif kind=="z":
                if skip_zones: continue
                z=self.zones[idx]
                if z["net"]==net or z["layer"]!=layer: continue
                d = dist_seg_poly(x1,y1,x2,y2,[tuple(p) for p in z["pts"]])
                need = half + clearance
                if d < need:
                    # zone copper CAN retreat on refill; only flag if inside poly deeply
                    out.append(("zone",z["net"],z["layer"],round(d-need,3)))
        return out

if __name__=="__main__":
    ec = ExactCopper(r"C:\Users\wangcw\AppData\Local\Temp\exactcopper.json")
    # sanity: scan the previously-failed CORE via area
    v = ec.check_track(64.75,20.75,64.1,20.43,"B.Cu",0.2,"/MCU_CORE_1V1")
    print("CORE diag recheck (should show zone/gnd issues):", v[:5])
    v2 = ec.check_track(12.86,19.05,13.85,19.05,"B.Cu",0.15,"/GNSS_PREREG")
    print("PREREG leg (should be clean):", v2[:3])

def _check_via_method(self, x, y, net, via_size=0.45, clearance=0.13):
    """check a through-via barrel at (x,y) against copper on ALL layers"""
    out=[]
    half = via_size/2
    for kind,idx in self._near(x,y,1.2):
        if kind=="t":
            t=self.tracks[idx]
            if t["net"]==net: continue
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
            a=math.radians(-p["rot"])
            pts=[]
            for lx,ly in ((-hw,-hh),(hw,-hh),(hw,hh),(-hw,hh)):
                rx = lx*math.cos(a)-ly*math.sin(a); ry=lx*math.sin(a)+ly*math.cos(a)
                pts.append((p["x"]+rx,p["y"]+ry))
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
    return out

ExactCopper.check_via = _check_via_method
