# astroute4.py - expanded-board A*: directional margins, small vias, plane-preserving layer set
import sys, math, heapq, time
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
from exactcheck import ExactCopper

# quality-first: keep In1(GND)/In2(+3V3) planes pristine - route signals on F/In3/In4/B
SIG_LAYERS = ["F.Cu","In3.Cu","In4.Cu","B.Cu"]
ALLL = SIG_LAYERS

class AStarRouter4:
    def __init__(self, jsonpath, grid=0.25, clr=0.13, w=0.12, via_size=0.3, layers=None):
        self.ec = ExactCopper(jsonpath)
        self.G = grid
        self.clr = clr
        self.w = w
        self.via_size = via_size
        self.layers = layers or ALLL
        self._clear_cache = {}
        self._via_cache = {}
    def cell_clear(self, cx, cy, layer, net):
        x, y = cx*self.G, cy*self.G
        key = (cx,cy,layer,net)
        if key in self._clear_cache: return self._clear_cache[key]
        h = self.G*0.62
        dd = self.G*0.4
        hard=[]
        for ax,ay,bx,by in ((x-h,y,x+h,y),(x,y-h,x,y+h),(x-dd,y-dd,x+dd,y+dd)):
            v = self.ec.check_track(ax,ay,bx,by,layer,self.w,net,clearance=self.clr,skip_zones=True)
            hard+=[q for q in v if q[0]!="zone" and q[1]!=net]
            if hard: break
        ok = not hard
        self._clear_cache[key]=ok
        return ok
    def via_clear(self, cx, cy, net):
        key=(cx,cy,net)
        if key in self._via_cache: return self._via_cache[key]
        x,y = cx*self.G, cy*self.G
        vv = self.ec.check_via(x,y,net,via_size=self.via_size,clearance=self.clr)
        ok = not vv
        self._via_cache[key]=ok
        return ok
    def route(self, net, p1, p2, maxiter=400000, weight=2.2,
              margin_w=8, margin_e=8, margin_n=8, margin_s=40,
              surf_cost=2, via_cost=6):
        """directional margins in cells. default south-heavy for channel diving."""
        layers = self.layers
        G=self.G
        start=(round(p1[0]/G),round(p1[1]/G))
        goal=(round(p2[0]/G),round(p2[1]/G))
        minx=min(start[0],goal[0])-margin_w; maxx=max(start[0],goal[0])+margin_e
        miny=min(start[1],goal[1])-margin_n; maxy=max(start[1],goal[1])+margin_s
        # clamp to board
        minx=max(1,minx); miny=max(1,miny)
        maxx=min(int(104/G),maxx); maxy=min(int(62/G),maxy)
        def inwin(cx,cy): return minx<=cx<=maxx and miny<=cy<=maxy
        def hfun(cx,cy):
            return (abs(cx-goal[0])+abs(cy-goal[1]))*G
        NL=len(layers)
        openq=[]
        gscore={}
        came={}
        pushed=0
        trust = getattr(self,"trust_start",False)
        seed_layers = getattr(self,"start_layers",None) or list(range(NL))
        for li in seed_layers:
            if trust or self.cell_clear(start[0],start[1],layers[li],net):
                st=(start[0],start[1],li)
                gscore[st]=0
                heapq.heappush(openq,(hfun(*start)*weight,st))
                pushed+=1
        if not pushed: return None,"start cells all blocked"
        goalhits=[]
        t0=time.time()
        it=0
        best=None
        bestd = abs(start[0]-goal[0])+abs(start[1]-goal[1])
        lastprog = 0
        while openq and it<maxiter:
            it+=1
            if it-lastprog>15000:
                return None,"stagnant iter%d %.0fs" % (it,time.time()-t0)
            f,st = heapq.heappop(openq)
            cx,cy,li = st
            dd2 = abs(cx-goal[0])+abs(cy-goal[1])
            if dd2<bestd:
                bestd=dd2; lastprog=it
            g = gscore.get(st)
            if g is None: continue
            if (cx,cy)==(goal[0],goal[1]):
                best=st; break
            if g > gscore.get(st,1e18)+0.001: continue
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                nx,ny = cx+dx,cy+dy
                if not inwin(nx,ny): continue
                if not self.cell_clear(nx,ny,layers[li],net): continue
                step = G
                if layers[li] in ("F.Cu","B.Cu"): step *= (1+surf_cost*0.1)
                nst=(nx,ny,li)
                ng = g+step
                if ng < gscore.get(nst,1e18)-1e-9:
                    gscore[nst]=ng
                    came[nst]=st
                    heapq.heappush(openq,(ng+hfun(nx,ny)*weight,nst))
            # via transitions
            if self.via_clear(cx,cy,net):
                for li2 in range(NL):
                    if li2==li: continue
                    nst=(cx,cy,li2)
                    ng = g+via_cost
                    if ng < gscore.get(nst,1e18)-1e-9:
                        gscore[nst]=ng
                        came[nst]=st
                        heapq.heappush(openq,(ng+hfun(cx,cy)*weight,nst))
        el = time.time()-t0
        if not best:
            return None,"no path iter%d %.0fs" % (it,el)

        # reconstruct
        path=[]
        cur=best
        while cur in came:
            path.append(cur)
            cur=came[cur]
        path.append(cur)
        path.reverse()
        return {"path":path,"iters":it,"elapsed":el,"cost":gscore[best]},"ok"

def compress(path, G):
    """turn cell path into segments+vias with orthogonal bending"""
    if not path: return None
    segs=[]
    vias=[]
    cur_layer=path[0][2]
    run_start=(path[0][0],path[0][1])
    prev_dir=None
    pts=[(p[0],p[1]) for p in path]
    lys=[p[2] for p in path]
    # walk and detect layer changes + direction changes
    out_segs=[]
    sx,sy = pts[0]
    px,py = sx,sy
    pdx,pdy = None,None
    for i in range(1,len(pts)):
        x,y = pts[i]
        if lys[i]!=lys[i-1]:
            # layer change at previous cell: close segment, record via
            if (px,py)!=(sx,sy):
                out_segs.append((sx,sy,px,py,lys[i-1]))
            vias.append((px,py,lys[i-1],lys[i]))
            sx,sy = px,py
            pdx,pdy = None,None
        dx,dy = x-px, y-py
        if pdx is not None and (dx,dy)!=(pdx,pdy):
            # direction change: close segment at previous cell
            out_segs.append((sx,sy,px,py,lys[i-1] if lys[i]==lys[i-1] else lys[i]))
            sx,sy = px,py
        pdx,pdy = dx,dy
        px,py = x,y
    out_segs.append((sx,sy,px,py,lys[-1]))
    # convert cell coords to mm
    def cvt(s):
        return (s[0]*G, s[1]*G, s[2]*G, s[3]*G, s[4])
    segs = [cvt(s) for s in out_segs if (s[0],s[1])!=(s[2],s[3])]
    vv = [(v[0]*G, v[1]*G) for v in vias]
    return {"segs":segs,"vias":vv}

if __name__=="__main__":
    print("astroute4 ready - plane-preserving %d-layer A*" % len(ALLL))
