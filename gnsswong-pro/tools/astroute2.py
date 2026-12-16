# astroute2.py - corrected multi-layer A* router: barrel-aware vias, strict clearance
import sys, math, heapq
sys.path.insert(0, r"C:\Users\wangcw\AppData\Local\Temp")
sys.stdout.reconfigure(encoding="utf-8")
from exactcheck import ExactCopper

INNER = ["In1.Cu","In2.Cu","In3.Cu","In4.Cu"]

class AStarRouter2:
    def __init__(self, jsonpath, grid=0.25, clr=0.13, w=0.12, via_size=0.45):
        self.ec = ExactCopper(jsonpath)
        self.G = grid
        self.clr = clr
        self.w = w
        self.via_size = via_size
        self._clear_cache = {}
        self._via_cache = {}
    def cell_clear(self, cx, cy, layer, net):
        x, y = cx*self.G, cy*self.G
        key = (cx,cy,layer,net)
        if key in self._clear_cache: return self._clear_cache[key]
        h = self.G*0.5  # full cell coverage (no gaps)
        d = self.G*0.36
        hard=[]
        for ax,ay,bx,by in ((x-h,y,x+h,y),(x,y-h,x,y+h),(x-d,y-d,x+d,y+d),(x-d,y+d,x+d,y-d)):
            v = self.ec.check_track(ax,ay,bx,by,layer,self.w,net,clearance=self.clr)
            hard+=[q for q in v if q[0]!="zone" and q[1]!=net]
        ok = not hard
        self._clear_cache[key]=ok
        return ok
    def via_clear(self, cx, cy, net):
        """barrel check on ALL layers at cell center"""
        key=(cx,cy,net)
        if key in self._via_cache: return self._via_cache[key]
        x,y = cx*self.G, cy*self.G
        vv = self.ec.check_via(x,y,net,via_size=self.via_size,clearance=self.clr)
        ok = not vv
        self._via_cache[key]=ok
        return ok
    def route(self, net, p1, p2, maxiter=200000, layers=None, weight=2.0, margin=8):
        layers = layers or INNER
        G=self.G
        start=(round(p1[0]/G),round(p1[1]/G))
        goal=(round(p2[0]/G),round(p2[1]/G))
        def hfun(c):
            return (abs(c[0]-goal[0])+abs(c[1]-goal[1]))
        minx=min(start[0],goal[0])-margin; maxx=max(start[0],goal[0])+margin
        miny=min(start[1],goal[1])-margin; maxy=max(start[1],goal[1])+margin
        def inwin(cx,cy): return minx<=cx<=maxx and miny<=cy<=maxy
        li0 = 0
        openq=[(weight*hfun(start),0,(start[0],start[1],li0))]
        came={}
        gscore={(start[0],start[1],li0):0}
        cnt=0
        NL=len(layers)
        while openq and cnt<maxiter:
            cnt+=1
            f,g,cur = heapq.heappop(openq)
            cx,cy,li = cur
            if (cx,cy)==goal:
                path=[cur]
                while cur in came:
                    cur=came[cur]
                    path.append(cur)
                path.reverse()
                return self._compress(path, layers)
            if g>gscore.get(cur,1e9)+0.01: continue
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                nx,ny=cx+dx,cy+dy
                ns=(nx,ny,li)
                layer=layers[li]
                if not inwin(nx,ny): continue
                if not self.cell_clear(nx,ny,layer,net): continue
                ng=g+1
                if ng<gscore.get(ns,1e9):
                    gscore[ns]=ng
                    came[ns]=cur
                    heapq.heappush(openq,(ng+weight*hfun((nx,ny)),ng,ns))
            # via: barrel must clear ALL layers
            for li2 in range(NL):
                if li2==li: continue
                ns=(cx,cy,li2)
                if not self.cell_clear(cx,cy,layers[li2],net): continue
                if not self.via_clear(cx,cy,net): continue
                ng=g+8
                if ng<gscore.get(ns,1e9):
                    gscore[ns]=ng
                    came[ns]=cur
                    heapq.heappush(openq,(ng+8+weight*hfun((cx,cy)),ng,ns))
        return None
    def _compress(self, path, layers):
        if not path: return None
        segs=[]
        vias=[]
        run_layer=path[0][2]
        run_start=(path[0][0],path[0][1])
        prev=(path[0][0],path[0][1])
        prev_dir=None
        def emit(layer,a,b):
            if a!=b:
                segs.append((layer,round(a[0]*self.G,3),round(a[1]*self.G,3),round(b[0]*self.G,3),round(b[1]*self.G,3)))
        for i in range(1,len(path)):
            cx,cy,li=path[i]
            if li!=run_layer:
                emit(layers[run_layer],run_start,prev)
                vias.append((round(prev[0]*self.G,3),round(prev[1]*self.G,3)))
                run_layer=li
                run_start=(cx,cy)
                prev_dir=None
            else:
                d=(cx-prev[0],cy-prev[1])
                if prev_dir and d!=prev_dir:
                    emit(layers[run_layer],run_start,prev)
                    run_start=prev
                prev_dir=d
            prev=(cx,cy)
        emit(layers[run_layer],run_start,prev)
        return {"segs":segs,"vias":vias,"cells":len(path)}

def find_stitch_via(ec, net, ex, ey, G=0.25, clr=0.13, via_size=0.45, maxring=3):
    """spiral search around endpoint for barrel-valid via position. returns (vx,vy) or None"""
    bcx, bcy = round(ex/G), round(ey/G)
    for ring in range(0,maxring+1):
        for dx in range(-ring,ring+1):
            for dy in range(-ring,ring+1):
                if max(abs(dx),abs(dy))!=ring: continue
                cx,cy = bcx+dx, bcy+dy
                x,y = cx*G, cy*G
                vv = ec.check_via(x,y,net,via_size=via_size,clearance=clr)
                if not vv:
                    return (x,y)
    return None

if __name__=="__main__":
    import time
    r = AStarRouter2(r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json")
    t0=time.time()
    res = r.route("/MAG_CAP",(56.25,15.26),(59.55,14.0))
    if res:
        print(f"MAG_CAP: {len(res['segs'])} segs, {len(res['vias'])} vias ({time.time()-t0:.0f}s)")
        # validate with full check
        from astfix import validate_route_full
        bs,bv = validate_route_full(r.ec,"/MAG_CAP",res)
        print(f"validation: segs_bad={len(bs)} vias_bad={len(bv)}")
        for pos,hard in bv[:2]: print("  via:",pos,hard)
    else:
        print("no route")
