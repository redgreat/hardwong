# batchroute.py - batch signal routing driver
import sys, json, re, math, time, uuid
sys.path.insert(0, r"C:\Users\wangcw\AppData\Local\Temp")
sys.stdout.reconfigure(encoding="utf-8")
import importlib
import gridrouter
importlib.reload(gridrouter)
from gridrouter import *

EXCLUDE = {
    "LTE_RF", "GNSS_INT_ANT", "GNSS_EXT_ANT", "/GNSS_ANT", "/GNSS_BIAS",  # RF - manual
    "/LTE_SW1", "/LTE_SW2", "/LTE_REG_COMP", "/GNSS_PREREG", "/MCU_SMPS_SW", "/LTE_COMP_RC",  # switch nodes - manual
    "GND",                                                                 # plane stitching - separate
}

def parse_unconnected(drcpath):
    d = json.load(open(drcpath, encoding="utf-8"))
    netpads = {}
    for v in d["unconnected_items"]:
        for it in v["items"]:
            desc = it["description"]
            m = re.search(r"\[([^\]]+)\]", desc)
            if not m: continue
            n = m.group(1)
            mm = re.search(r"[FB]\.Cu \u4e0a\s+(\S+?)\s+\u7684\u710a\u76d8\s+(\S+)", desc)
            if not mm: continue
            ref, pin = mm.group(1), mm.group(2)
            netpads.setdefault(n, {})
            netpads[n][(ref, pin)] = (it["pos"]["x"], it["pos"]["y"])
    return {n: sorted(ps.keys()) for n, ps in netpads.items()}
def cells_of_pad(bd, ref, pin):
    import math as _m
    for entry in bd.padinfo:
        n, pd, cells = entry[0], entry[1], entry[2]
        if pd["fp"] == ref and pd["name"] == pin:
            out = set()
            copper = [l for l in pd["layers"] if l.endswith(".Cu") or l == "*.Cu"]
            if pd["type"] in ("thru_hole", "np_thru_hole") or "*.Cu" in pd["layers"]:
                layers = ROUTE_LAYERS
            else:
                layers = [l for l in copper if l in ROUTE_LAYERS]
            hw, hh = pd["w"]/2, pd["h"]/2
            r = _m.hypot(hw, hh)
            i0 = max(0, gi(pd["x"]-r)-1); i1 = min(NX-1, gi(pd["x"]+r)+1)
            j0 = max(0, gj(pd["y"]-r)-1); j1 = min(NY-1, gj(pd["y"]+r)+1)
            aa = _m.radians(-pd["rot"])
            ca, sa = _m.cos(aa), _m.sin(aa)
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
            return out, pd
    return set(), None

def route_connection(bd, net, startpads, targetset, occ, width=0.15, start_pd=None, target_pads=None, vm=None):
    """start_pd/target_pads: pad dicts; snap only if endpoint cells lie inside them"""
    startset = {(p[0], p[1], p[2]) for p in startpads}
    targetset = set(targetset) - startset
    if not targetset:
        return None, 0
    path, expanded = astar(bd, startpads, targetset, occ=occ, vm=vm)
    if not path or len(path) < 2:
        return None, expanded
    # truncate at first entry into any target pad - prevents overshoot stubs through small pads
    if target_pads:
        from gridrouter import pad_cells_exact as _pce
        texact = set()
        for pd_t in target_pads:
            texact |= _pce(pd_t)
        cut = None
        for k, cell in enumerate(path):
            if k > 0 and (cell[0], cell[1], cell[2]) in texact:
                cut = k
                break
        if cut is not None:
            path = path[:cut+1]
    sp = simplify_path(path)
    segs, vias = path_to_copper(sp, width=width)
    if not segs:
        return None, expanded
    # no endpoint snapping: truncated path ends inside pad exact cells; snapping created
    # unvalidated jump segments crossing neighboring pads (shorts). Grid resolution suffices.
    return (segs, vias), expanded

def add_copper_to_board(bd, net, segs, vias):
    CLEAR = 0.127; HALFTRK = 0.15/2
    for t in segs:
        infl = t["width"]/2 + CLEAR + HALFTRK + GRID*0.5
        bd._rasterize_seg(t["layer"], t["x1"], t["y1"], t["x2"], t["y2"], infl)
        bd._mark_net_seg(net, t["layer"], t["x1"], t["y1"], t["x2"], t["y2"])
    for v in vias:
        r = v["diameter"]/2 + CLEAR + HALFTRK + GRID*0.5
        for L in ROUTE_LAYERS:
            bd._inflate_disc(L, v["x"], v["y"], r)
        rr = v["diameter"]/2
        for L in ROUTE_LAYERS:
            bd._mark_net(net, L, gi(v["x"]-rr), gi(v["x"]+rr), gj(v["y"]-rr), gj(v["y"]+rr))

def main():
    print("loading + rasterizing...", flush=True)
    bd = Board(r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb")
    # stamp footprint-embedded keepout zones (rot-0 front footprints) + top-level rule areas into master occ
    import re as _re
    raw = open(r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb", encoding="utf-8").read()
    nko = 0
    for fm in _re.finditer(r"\(footprint\s+\"([^\"]+)\"", raw):
        fstart = fm.start()
        depth = 0; fi = fstart
        while fi < len(raw):
            c = raw[fi]
            if c == "(": depth += 1
            elif c == ")":
                depth -= 1
                if depth == 0: break
            fi += 1
        fblk = raw[fstart:fi]
        if "(keepout" not in fblk: continue
        atm = _re.search(r"\(at\s+([-\d.]+)\s+([-\d.]+)(?:\s+([-\d.]+))?\)", fblk)
        fx, fy = float(atm.group(1)), float(atm.group(2))
        frot = float(atm.group(3)) if atm.group(3) else 0.0
        layerm = _re.search(r"\(layer\s+\"(F|B)\.Cu\"\)", fblk)
        back = layerm and layerm.group(1) == "B"
        import math as _math
        # embedded zones: pts are ALREADY absolute board coords in the file
        zsearch = 0
        while True:
            zi = fblk.find("(zone", zsearch)
            if zi < 0: break
            depth = 0; zj = zi
            while zj < len(fblk):
                c = fblk[zj]
                if c == "(": depth += 1
                elif c == ")":
                    depth -= 1
                    if depth == 0: break
                zj += 1
            zblk = fblk[zi:zj]
            zsearch = zj + 1
            if "(keepout" not in zblk: continue
            pts = _re.findall(r"\(xy\s+([-\d.]+)\s+([-\d.]+)\)", zblk)
            if len(pts) < 3: continue
            ap = [(float(a), float(b)) for a, b in pts]
            xs = [p2[0] for p2 in ap]; ys = [p2[1] for p2 in ap]
            for L in ROUTE_LAYERS:
                i0 = max(0, gi(min(xs))-1); i1 = min(NX-1, gi(max(xs))+1)
                j0 = max(0, gj(min(ys))-1); j1 = min(NY-1, gj(max(ys))+1)
                for j in range(j0, j1+1):
                    for i in range(i0, i1+1):
                        # point in poly
                        inside = False
                        nn = len(ap); jj2 = nn - 1
                        px, py = gx(i), gy(j)
                        for ii2 in range(nn):
                            xi, yi = ap[ii2]; xj, yj = ap[jj2]
                            if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-30) + xi):
                                inside = not inside
                            jj2 = ii2
                        if inside:
                            bd.occ[L][j, i] = True
            nko += 1
    print(f"embedded keepouts stamped: {nko}", flush=True)
    conn = parse_unconnected(r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.drc.json")
    # order: fewest pads first, then short spans
    def spanof(net):
        xs, ys = [], []
        for rp in conn[net]:
            _, pd = cells_of_pad(bd, *rp)
            if pd: xs.append(pd["x"]); ys.append(pd["y"])
        if not xs: return 999
        return math.hypot(max(xs)-min(xs), max(ys)-min(ys))
    nets = [n for n in conn if n not in EXCLUDE]
    nets.sort(key=lambda n: (len(conn[n]), spanof(n)))
    results = {}
    allsegs, allvias = [], []
    from gridrouter import via_masks, pad_cells_exact
    print("building via masks (one-time)...", flush=True)
    vm_master = build_full_vm(bd)
    print("via masks ready (full)", flush=True)
    t0 = time.time()
    for net in nets:
        pads = conn[net]
        width = 0.15
        if net in ("+3V3", "/LTE_VDD_EXT", "/MCU_CORE_1V1", "/SYS_RAW", "/LTE_3V8", "/GNSS_3V3"):
            width = 0.2
        occ = bd.occ_for_net(net)
        vm = {L: a.copy() for L, a in vm_master.items()}
        remaining = list(pads)
        progress = True
        routed_this = 0
        fails = []
        while remaining and progress:
            progress = False
            # build targets: net copper cells + other pad cells
            tset = net_target_cells(bd, net)
            padcells = {}
            allpad = set()
            for rp in remaining:
                cs, pd = cells_of_pad(bd, *rp)
                padcells[rp] = cs
                allpad |= cs
            tset = tset - allpad
            # dilated subtraction: net-copper rasterization paints a halo around each pad;
            # residual halo cells act as false targets producing degenerate 0.05mm "routes"
            for cs in padcells.values():
                for (ci, cj, cl) in cs:
                    for dj in range(-2, 3):
                        for di in range(-2, 3):
                            tset.discard((ci+di, cj+dj, cl))
            # nearest-first ordering: chain short hops before long ones
            def nn_dist(rp):
                _, pd_a = cells_of_pad(bd, *rp)
                if not pd_a: return 1e9
                best2 = 1e9
                for rp2 in remaining:
                    if rp2 == rp: continue
                    _, pd_b = cells_of_pad(bd, *rp2)
                    if pd_b:
                        best2 = min(best2, (pd_a["x"]-pd_b["x"])**2 + (pd_a["y"]-pd_b["y"])**2)
                return best2
            remaining.sort(key=nn_dist)
            best = None
            for rp in remaining:
                starts = padcells[rp]
                if not starts:
                    fails.append((rp, "pad not found"))
                    remaining.remove(rp); progress = True
                    break
                tgts = set(tset)
                for rp2 in remaining:
                    if rp2 != rp: tgts |= padcells[rp2]
                if not tgts: continue
                _, pd_s = cells_of_pad(bd, *rp)
                tpads = []
                for rp2 in remaining:
                    if rp2 == rp: continue
                    _, pd_t = cells_of_pad(bd, *rp2)
                    if pd_t: tpads.append(pd_t)
                r, expanded = route_connection(bd, net, starts, tgts, occ, width, vm=vm,
                                               start_pd=pd_s, target_pads=tpads)
                if r:
                    segs, vias = r
                    import math as _m3
                    totlen = sum(_m3.hypot(t["x2"]-t["x1"], t["y2"]-t["y1"]) for t in segs)
                    if totlen < 0.4 and not vias:
                        r = None
                if r:
                    segs, vias = segs, vias
                    allsegs.extend([(net, t) for t in segs])
                    allvias.extend([(net, v) for v in vias])
                    add_copper_to_board(bd, net, segs, vias)
                    import math as _m2
                    rvm = VIA_D/2 + 0.127 + GRID*0.5
                    for t in segs:
                        steps = max(1, int(_m2.hypot(t["x2"]-t["x1"], t["y2"]-t["y1"]) / (GRID*0.5)))
                        rr2 = rvm + t["width"]/2
                        for sidx in range(steps+1):
                            f = sidx/steps
                            x = t["x1"] + (t["x2"]-t["x1"])*f; y = t["y1"] + (t["y2"]-t["y1"])*f
                            L = t["layer"]
                            i0=max(0,gi(x-rr2)-1);i1=min(NX-1,gi(x+rr2)+1)
                            j0=max(0,gj(y-rr2)-1);j1=min(NY-1,gj(y+rr2)+1)
                            rr2q=rr2*rr2
                            for jj in range(j0,j1+1):
                                for ii in range(i0,i1+1):
                                    dx=gx(ii)-x;dy=gy(jj)-y
                                    if dx*dx+dy*dy<=rr2q: vm_master[L][jj,ii]=True
                    for v in vias:
                        rr2 = rvm + v["diameter"]/2
                        for L in ROUTE_LAYERS:
                            i0=max(0,gi(v["x"]-rr2)-1);i1=min(NX-1,gi(v["x"]+rr2)+1)
                            j0=max(0,gj(v["y"]-rr2)-1);j1=min(NY-1,gj(v["y"]+rr2)+1)
                            rr2q=rr2*rr2
                            for jj in range(j0,j1+1):
                                for ii in range(i0,i1+1):
                                    dx=gx(ii)-v["x"];dy=gy(jj)-v["y"]
                                    if dx*dx+dy*dy<=rr2q: vm_master[L][jj,ii]=True
                    # also update occ clone
                    CLEAR = 0.127; HALFTRK = 0.075
                    for t in segs:
                        infl = t["width"]/2 + CLEAR + HALFTRK + GRID*0.5
                        steps = max(1, int(math.hypot(t["x2"]-t["x1"], t["y2"]-t["y1"]) / (GRID*0.5)))
                        L = t["layer"]
                        for s in range(steps+1):
                            f = s/steps
                            x = t["x1"] + (t["x2"]-t["x1"])*f; y = t["y1"] + (t["y2"]-t["y1"])*f
                            i0=max(0,gi(x-infl)-1);i1=min(NX-1,gi(x+infl)+1)
                            j0=max(0,gj(y-infl)-1);j1=min(NY-1,gj(y+infl)+1)
                            r2=infl*infl
                            for j in range(j0,j1+1):
                                for i in range(i0,i1+1):
                                    dx=gx(i)-x;dy=gy(j)-y
                                    if dx*dx+dy*dy<=r2: occ[L][j,i]=True
                    for v in vias:
                        rr = v["diameter"]/2 + CLEAR + HALFTRK + GRID*0.5
                        for L in ROUTE_LAYERS:
                            i0=max(0,gi(v["x"]-rr)-1);i1=min(NX-1,gi(v["x"]+rr)+1)
                            j0=max(0,gj(v["y"]-rr)-1);j1=min(NY-1,gj(v["y"]+rr)+1)
                            r2=rr*rr
                            for j in range(j0,j1+1):
                                for i in range(i0,i1+1):
                                    dx=gx(i)-v["x"];dy=gy(j)-v["y"]
                                    if dx*dx+dy*dy<=r2: occ[L][j,i]=True
                    remaining.remove(rp)
                    routed_this += 1
                    progress = True
                    break
                else:
                    best = expanded
            if not progress and remaining:
                for rp in remaining:
                    fails.append((rp, "no path"))
                remaining = []
        results[net] = (routed_this, len(pads), fails)
        print(f"{net:26s} {routed_this}/{len(pads)} routed" + (f"  fails: {[f[0] for f in fails]}" if fails else ""), flush=True)
    print("total time:", round(time.time()-t0, 1), "s; segs:", len(allsegs), "vias:", len(allvias))
    json.dump({
        "segs": [dict(net=n, **t) for n, t in allsegs],
        "vias": [dict(net=n, **v) for n, v in allvias],
    }, open(r"C:\Users\wangcw\AppData\Local\Temp\routed_signals.json", "w"))
    print("saved routed_signals.json")

main()

