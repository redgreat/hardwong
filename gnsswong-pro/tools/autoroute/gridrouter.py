# gridrouter.py - clean consolidated rewrite: rasterization + A* grid router
import sys, math, heapq
sys.path.insert(0, r"C:\Users\wangcw\AppData\Local\Temp")
import numpy as np
import importlib, pcbparse
importlib.reload(pcbparse)

GRID = 0.05  # mm
X0, Y0, X1, Y1 = 0.0, 0.0, 100.0, 58.0
NX = int((X1 - X0) / GRID) + 1
NY = int((Y1 - Y0) / GRID) + 1
ROUTE_LAYERS = ["F.Cu", "In3.Cu", "In4.Cu", "B.Cu"]
LAYER_IDX = {L: k for k, L in enumerate(ROUTE_LAYERS)}
NLAYERS = len(ROUTE_LAYERS)
CLEAR = 0.127
VIA_D = 0.45
VIA_DRILL = 0.2
HALFTRK = 0.15 / 2
INFL = CLEAR + HALFTRK + GRID * 0.5

def gi(x): return int(round((x - X0) / GRID))
def gj(y): return int(round((y - Y0) / GRID))
def gx(i): return X0 + i * GRID
def gy(j): return Y0 + j * GRID

def dilate(mask, cells):
    out = mask.copy()
    for _ in range(cells):
        padded = np.pad(out, 1, mode="constant", constant_values=False)
        acc = np.zeros_like(out)
        for dj in range(3):
            for di in range(3):
                acc |= padded[dj:dj+out.shape[0], di:di+out.shape[1]]
        out = acc
    return out

def via_masks(occ):
    need = VIA_D/2 + CLEAR - INFL  # extra beyond existing occ inflation so via centers keep clearance
    extra = max(1, int(round(need / GRID)) + 1)
    return {L: dilate(occ[L], extra) for L in ROUTE_LAYERS}

def build_full_vm(bd, occ=None):
    """via-center forbidden masks on all route layers: dilated occupancy incl.
    inner-layer (In1/In2) fixed copper tracks and extra margins around drill holes."""
    if occ is None: occ = bd.occ
    vm = via_masks(occ)
    for t in bd.b["tracks"]:
        if t["layer"] not in ("In1.Cu", "In2.Cu"): continue
        rr = t["width"]/2 + VIA_D/2 + CLEAR + GRID
        steps = max(1, int(math.hypot(t["x2"]-t["x1"], t["y2"]-t["y1"]) / (GRID*0.5)))
        for sidx in range(steps+1):
            f = sidx/steps
            x = t["x1"] + (t["x2"]-t["x1"])*f; y = t["y1"] + (t["y2"]-t["y1"])*f
            i0=max(0,gi(x-rr)-1);i1=min(NX-1,gi(x+rr)+1)
            j0=max(0,gj(y-rr)-1);j1=min(NY-1,gj(y+rr)+1)
            r2=rr*rr
            for jj in range(j0,j1+1):
                for ii in range(i0,i1+1):
                    dx=gx(ii)-x;dy=gy(jj)-y
                    if dx*dx+dy*dy<=r2:
                        for L in ROUTE_LAYERS: vm[L][jj,ii]=True
    for f in bd.b["fps"]:
        for pd in f["pads"]:
            dr = pd.get("drill") or 0
            if not dr: continue
            rr = dr/2 + VIA_D/2 + 0.15 + GRID
            i0=max(0,gi(pd["x"]-rr)-1);i1=min(NX-1,gi(pd["x"]+rr)+1)
            j0=max(0,gj(pd["y"]-rr)-1);j1=min(NY-1,gj(pd["y"]+rr)+1)
            r2=rr*rr
            for jj in range(j0,j1+1):
                for ii in range(i0,i1+1):
                    dx=gx(ii)-pd["x"];dy=gy(jj)-pd["y"]
                    if dx*dx+dy*dy<=r2:
                        for L in ROUTE_LAYERS: vm[L][jj,ii]=True
    return vm

def pad_cells_exact(pd):
    out = set()
    copper = [l for l in pd["layers"] if l.endswith(".Cu") or l == "*.Cu"]
    if pd["type"] in ("thru_hole", "np_thru_hole") or "*.Cu" in pd["layers"]:
        layers = ROUTE_LAYERS
    else:
        layers = [l for l in copper if l in ROUTE_LAYERS]
    hw, hh = pd["w"]/2, pd["h"]/2
    r = math.hypot(hw, hh)
    i0 = max(0, gi(pd["x"]-r)-1); i1 = min(NX-1, gi(pd["x"]+r)+1)
    j0 = max(0, gj(pd["y"]-r)-1); j1 = min(NY-1, gj(pd["y"]+r)+1)
    aa = math.radians(-pd["rot"])
    ca, sa = math.cos(aa), math.sin(aa)
    for L in layers:
        li = LAYER_IDX.get(L)
        if li is None: continue
        for j in range(j0, j1+1):
            dy = gy(j) - pd["y"]
            for i in range(i0, i1+1):
                dx = gx(i) - pd["x"]
                lx = dx*ca - dy*sa
                ly = dx*sa + dy*ca
                if abs(lx) <= hw + GRID*0.5 and abs(ly) <= hh + GRID*0.5:
                    out.add((i, j, li))
    return out

def _pip(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]; xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-30) + xi):
            inside = not inside
        j = i
    return inside


class Board:
    def __init__(self, path):
        self.b = pcbparse.load_board(path)
        self.path = path
        self.occ = {L: np.zeros((NY, NX), dtype=bool) for L in ROUTE_LAYERS}
        self.netcells = {}
        self.padinfo = []
        self._rasterize_static()
        self._rasterize_copper()
        self._rasterize_keepouts_edges()

    def _inflate_rect(self, layer, cx, cy, w, h, rot, infl):
        hw, hh = w/2 + infl, h/2 + infl
        rr = math.hypot(hw, hh)
        i0 = max(0, gi(cx-rr)-1); i1 = min(NX-1, gi(cx+rr)+1)
        j0 = max(0, gj(cy-rr)-1); j1 = min(NY-1, gj(cy+rr)+1)
        aa = math.radians(-rot)
        ca, sa = math.cos(aa), math.sin(aa)
        arr = self.occ[layer]
        for j in range(j0, j1+1):
            dy = gy(j) - cy
            for i in range(i0, i1+1):
                dx = gx(i) - cx
                lx = dx*ca - dy*sa
                ly = dx*sa + dy*ca
                if abs(lx) <= hw and abs(ly) <= hh:
                    arr[j, i] = True

    def _inflate_disc(self, layer, cx, cy, r):
        i0 = max(0, gi(cx-r)-1); i1 = min(NX-1, gi(cx+r)+1)
        j0 = max(0, gj(cy-r)-1); j1 = min(NY-1, gj(cy+r)+1)
        r2 = r*r
        arr = self.occ[layer]
        for j in range(j0, j1+1):
            py = gy(j) - cy
            for i in range(i0, i1+1):
                px = gx(i) - cx
                if px*px + py*py <= r2:
                    arr[j, i] = True

    def _mark_net(self, net, layer, i0, i1, j0, j1):
        self.netcells.setdefault(net, []).append((layer, i0, i1, j0, j1))

    def _rasterize_static(self):
        for f in self.b["fps"]:
            for pd in f["pads"]:
                copper = [l for l in pd["layers"] if l.endswith(".Cu") or l == "*.Cu"]
                if not copper: continue
                if pd["type"] in ("thru_hole", "np_thru_hole") or "*.Cu" in pd["layers"]:
                    layers = ROUTE_LAYERS
                else:
                    layers = [l for l in copper if l in ROUTE_LAYERS]
                net = pd["net"] or "\x00NONET"
                cells = []
                for L in layers:
                    if pd["shape"] in ("circle", "oval") or pd["type"] in ("thru_hole", "np_thru_hole"):
                        rr = max(pd["w"], pd["h"])/2 + INFL
                        self._inflate_disc(L, pd["x"], pd["y"], rr)
                        i0, i1 = gi(pd["x"]-rr), gi(pd["x"]+rr)
                        j0, j1 = gj(pd["y"]-rr), gj(pd["y"]+rr)
                    else:
                        self._inflate_rect(L, pd["x"], pd["y"], pd["w"], pd["h"], pd["rot"], INFL)
                        if pd.get("rot_uncertain"):
                            self._inflate_rect(L, pd["x"], pd["y"], pd["w"], pd["h"], pd["rot"]+90, INFL)
                        hw = math.hypot(pd["w"], pd["h"])/2 + INFL
                        i0, i1 = gi(pd["x"]-hw), gi(pd["x"]+hw)
                        j0, j1 = gj(pd["y"]-hw), gj(pd["y"]+hw)
                    cells.append((L, max(0, i0), min(NX-1, i1), max(0, j0), min(NY-1, j1)))
                # exact interior cells per layer for restamping
                intcells = {}
                exact = pad_cells_exact(pd)
                for (i, j, li) in exact:
                    intcells.setdefault(ROUTE_LAYERS[li], []).append((i, j))
                self.padinfo.append((net, pd, cells, intcells))

    def _rasterize_copper(self):
        for t in self.b["tracks"]:
            L = t["layer"]
            if L not in ROUTE_LAYERS: continue
            infl = t["width"]/2 + INFL
            self._rasterize_seg(L, t["x1"], t["y1"], t["x2"], t["y2"], infl)
            self._mark_net_seg(t["net"], L, t["x1"], t["y1"], t["x2"], t["y2"])
        for v in self.b["vias"]:
            r = v["size"]/2 + INFL
            for L in ROUTE_LAYERS:
                self._inflate_disc(L, v["x"], v["y"], r)
            rr = v["size"]/2
            for L in ROUTE_LAYERS:
                self._mark_net(v["net"], L, gi(v["x"]-rr), gi(v["x"]+rr), gj(v["y"]-rr), gj(v["y"]+rr))

    def _rasterize_seg(self, L, x1, y1, x2, y2, infl):
        steps = max(1, int(math.hypot(x2-x1, y2-y1) / (GRID*0.5)))
        arr = self.occ[L]
        r2 = infl*infl
        for s in range(steps+1):
            f = s/steps
            x = x1 + (x2-x1)*f; y = y1 + (y2-y1)*f
            i0 = max(0, gi(x-infl)-1); i1 = min(NX-1, gi(x+infl)+1)
            j0 = max(0, gj(y-infl)-1); j1 = min(NY-1, gj(y+infl)+1)
            for j in range(j0, j1+1):
                dy = gy(j) - y
                for i in range(i0, i1+1):
                    dx = gx(i) - x
                    if dx*dx + dy*dy <= r2:
                        arr[j, i] = True

    def _mark_net_seg(self, net, L, x1, y1, x2, y2):
        steps = max(1, int(math.hypot(x2-x1, y2-y1) / GRID))
        for s in range(steps+1):
            f = s/steps
            x = x1 + (x2-x1)*f; y = y1 + (y2-y1)*f
            i, j = gi(x), gj(y)
            if 0 <= i < NX and 0 <= j < NY:
                self.netcells.setdefault(net, []).append((L, i, i, j, j))

    def _rasterize_keepouts_edges(self):
        # top-level rule-area keepouts
        for z in self.b.get("zones", []):
            if not z.get("keepout"): continue
            pts = z.get("pts", [])
            if len(pts) < 3: continue
            poly = list(zip([p[0] for p in pts], [p[1] for p in pts]))
            xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
            for L in ROUTE_LAYERS:
                i0 = max(0, gi(min(xs))-1); i1 = min(NX-1, gi(max(xs))+1)
                j0 = max(0, gj(min(ys))-1); j1 = min(NY-1, gj(max(ys))+1)
                arr = self.occ[L]
                for j in range(j0, j1+1):
                    for i in range(i0, i1+1):
                        if _pip(gx(i), gy(j), poly):
                            arr[j, i] = True
        # board edge margin via scanline
        edges = self.b.get("edges", [])
        if edges:
            segs = list(edges)
            poly = [(segs[0][0], segs[0][1])]
            cur = (segs[0][2], segs[0][3])
            poly.append(cur)
            used = {0}
            for _ in range(len(segs) - 1):
                found = False
                for k, sg in enumerate(segs):
                    if k in used: continue
                    a = (sg[0], sg[1]); bpt = (sg[2], sg[3])
                    if abs(a[0]-cur[0]) < 0.01 and abs(a[1]-cur[1]) < 0.01:
                        cur = bpt; used.add(k); found = True; break
                    if abs(bpt[0]-cur[0]) < 0.01 and abs(bpt[1]-cur[1]) < 0.01:
                        cur = a; used.add(k); found = True; break
                if not found: break
                poly.append(cur)
            MARGIN = 0.5 + GRID
            for L in ROUTE_LAYERS:
                arr = self.occ[L]
                n = len(poly)
                xsp = [p[0] for p in poly]; ysp = [p[1] for p in poly]
                slist = [(poly[k], poly[(k+1) % n]) for k in range(n)]
                for j in range(NY):
                    py = gy(j)
                    xin = []
                    for (a, bpt) in slist:
                        ax, ay = a; bx, by = bpt
                        if (ay <= py < by) or (by <= py < ay):
                            t = (py - ay) / (by - ay)
                            xin.append(ax + t * (bx - ax))
                    if len(xin) < 2:
                        arr[j, :] = True
                        continue
                    xin.sort()
                    ilo = gi(xin[0] + MARGIN)
                    ihi = gi(xin[-1] - MARGIN)
                    if ilo > 0: arr[j, :ilo] = True
                    if ihi < NX - 1: arr[j, ihi+1:] = True

    def occ_for_net(self, net):
        """clone occupancy; clear inflation rings+interiors of same-net pads; restamp foreign interiors overlapped"""
        occ = {L: a.copy() for L, a in self.occ.items()}
        for entry in self.padinfo:
            n, pd, cells, intcells = entry
            if n != net: continue
            copper = [l for l in pd["layers"] if l.endswith(".Cu") or l == "*.Cu"]
            if pd["type"] in ("thru_hole", "np_thru_hole") or "*.Cu" in pd["layers"]:
                layers = ROUTE_LAYERS
            else:
                layers = [l for l in copper if l in ROUTE_LAYERS]
            hwc, hhc = pd["w"]/2 + INFL, pd["h"]/2 + INFL
            ringr = math.hypot(hwc, hhc)
            ci, cj = gi(pd["x"]), gj(pd["y"])
            ri = int(ringr/GRID) + 2
            cleared = {}
            rots = (pd["rot"], pd["rot"]+90) if pd.get("rot_uncertain") else (pd["rot"],)
            for L in layers:
                cl = []
                arr = occ[L]
                for j in range(max(0, cj-ri), min(NY-1, cj+ri)+1):
                    dyx = gy(j) - pd["y"]
                    for i in range(max(0, ci-ri), min(NX-1, ci+ri)+1):
                        dxx = gx(i) - pd["x"]
                        inside = False
                        for rt in rots:
                            aa3 = math.radians(-rt)
                            lx3 = dxx*math.cos(aa3) - dyx*math.sin(aa3)
                            ly3 = dxx*math.sin(aa3) + dyx*math.cos(aa3)
                            if abs(lx3) <= hwc and abs(ly3) <= hhc:
                                inside = True
                                break
                        if inside:
                            arr[j, i] = False
                            cl.append((i, j))
                cleared[L] = set(cl)
            # restamp foreign pad interiors overlapped by cleared ring
            for e2 in self.padinfo:
                n2, pd2, c2x, ic2 = e2
                if n2 == net: continue
                if abs(pd2["x"] - pd["x"]) > ringr + math.hypot(pd2["w"], pd2["h"])/2 + 0.3: continue
                if abs(pd2["y"] - pd["y"]) > ringr + math.hypot(pd2["w"], pd2["h"])/2 + 0.3: continue
                for L, cellist in ic2.items():
                    if L not in cleared: continue
                    cset = cleared[L]
                    arr = occ[L]
                    for (i, j) in cellist:
                        if (i, j) in cset:
                            arr[j, i] = True
        return occ


def net_target_cells(board, net):
    out = set()
    for (L, i0, i1, j0, j1) in board.netcells.get(net, []):
        li = LAYER_IDX.get(L)
        if li is None: continue
        for j in range(j0, j1+1):
            for i in range(i0, i1+1):
                out.add((i, j, li))
    for entry in board.padinfo:
        if entry[0] == net:
            out |= pad_cells_exact(entry[1])
    return out


def astar(board, starts, targets, max_expand=350000, min_stub=2, occ=None, vm=None):
    if occ is None: occ = board.occ
    if vm is None: vm = occ
    tset = {(t[0], t[1], t[2]) for t in targets}
    tlist = list(tset)
    if len(tlist) > 300:
        step = len(tlist)//300
        tlist = tlist[::step]
    def heur(i, j):
        best = 1e9
        for (ti, tj, tl) in tlist:
            d = abs(ti-i) + abs(tj-j)
            if d < best: best = d
        return best
    openh = []
    cnt = 0
    gscore = {}
    came = {}
    for s in starts:
        st = (s[0], s[1], s[2], 0)
        gscore[st] = 0.0
        heapq.heappush(openh, (0.0, cnt, st))
        cnt += 1
    expanded = 0
    while openh:
        f, _, cur = heapq.heappop(openh)
        i, j, li, ph = cur
        if (i, j, li) in tset:
            path = [(i, j, li)]
            while cur in came:
                cur = came[cur]
                path.append((cur[0], cur[1], cur[2]))
            path.reverse()
            return path, expanded
        expanded += 1
        if expanded > max_expand:
            return None, expanded
        g = gscore[cur]
        L = ROUTE_LAYERS[li]
        SURF_COST = 1.0 if L in ("In3.Cu", "In4.Cu") else 1.45
        for di, dj in ((1,0),(-1,0),(0,1),(0,-1)):
            ni, nj = i+di, j+dj
            if ni < 0 or nj < 0 or ni >= NX or nj >= NY: continue
            if occ[L][nj, ni] and (ni, nj, li) not in tset: continue
            ng = g + SURF_COST
            par = came.get(cur)
            if par is not None and par[2] == li:
                pdi, pdj = i - par[0], j - par[1]
                if (pdi, pdj) != (di, dj):
                    ng += 0.6
            nph = min(ph + 1, min_stub)
            st = (ni, nj, li, nph)
            if ng < gscore.get(st, 1e18):
                gscore[st] = ng
                came[st] = cur
                heapq.heappush(openh, (ng + heur(ni, nj), cnt, st))
                cnt += 1
        if ph >= min_stub and not any(vm[Lx][j, i] for Lx in ROUTE_LAYERS):
            for nl in range(NLAYERS):
                if nl == li: continue
                if (i, j, nl) in tset: continue
                L2 = ROUTE_LAYERS[nl]
                if vm[L2][j, i] and (i, j, nl) not in tset: continue
                ng = g + 18.0
                st = (i, j, nl, 0)
                if ng < gscore.get(st, 1e18):
                    gscore[st] = ng
                    came[st] = cur
                    heapq.heappush(openh, (ng + heur(i, j), cnt, st))
                    cnt += 1
    return None, expanded


def simplify_path(path):
    if len(path) < 3: return path
    out = [path[0]]
    for k in range(1, len(path)-1):
        a, b, c = path[k-1], path[k], path[k+1]
        if a[2] == b[2] == c[2]:
            d1 = (b[0]-a[0], b[1]-a[1])
            d2 = (c[0]-b[0], c[1]-b[1])
            if d1 == d2:
                continue
        out.append(b)
    out.append(path[-1])
    return out


def path_to_copper(path, width=0.15):
    segs = []
    vias = []
    for k in range(len(path)-1):
        a, b = path[k], path[k+1]
        if a[2] == b[2]:
            segs.append(dict(x1=round(gx(a[0]),3), y1=round(gy(a[1]),3),
                             x2=round(gx(b[0]),3), y2=round(gy(b[1]),3),
                             layer=ROUTE_LAYERS[a[2]], width=width))
        else:
            vias.append(dict(x=round(gx(a[0]),3), y=round(gy(a[1]),3), diameter=VIA_D, drill=VIA_DRILL))
    return segs, vias

print("gridrouter clean build loaded")
