# sigfanout.py - deterministic radial fanout for fine-pitch SMT components
import sys, math
sys.path.insert(0, r"C:\Users\wangcw\AppData\Local\Temp")
sys.stdout.reconfigure(encoding="utf-8")

def fanout_component(bd, occ, vm, ref, pins, net_of, width=0.15, via_d=0.45, via_drill=0.2, maxscan=4.0):
    """for each (ref,pin) in pins: extend neck along outward direction, drop via at first free cell.
    net_of: fn(pd)->net. Returns (segs, vias, fails). Mutates occ/vm by stamping new copper."""
    from gridrouter import gi, gj, gx, gy, NX, NY, ROUTE_LAYERS, GRID, LAYER_IDX
    segs, vias, fails = [], [], []
    fp = None
    for f in bd.b["fps"]:
        if f["ref"] == ref:
            fp = f
            break
    if fp is None:
        return segs, vias, [(p, "fp not found") for p in pins]
    cx, cy = fp["x"], fp["y"]
    padmap = {pd["name"]: pd for pd in fp["pads"]}
    # group pins per net irrelevant - each pin independent
    # process outward-most-first ordering: sort by distance from center descending? no - process in scan order
    for pin in pins:
        pd = padmap.get(pin)
        if pd is None:
            fails.append((pin, "pad missing"))
            continue
        net = net_of(pd)
        # outward direction: along pad long axis, away from chip center
        if pd["w"] >= pd["h"]:
            # horizontal long axis
            dy = 0.0
            dx = 1.0 if pd["x"] >= cx else -1.0
        else:
            dx = 0.0
            dy = 1.0 if pd["y"] >= cy else -1.0
        long_half = max(pd["w"], pd["h"]) / 2
        # scan for via position along rays at several angles (0, then widening), starting beyond pad tip
        padlayer = "F.Cu" if fp["front"] else "B.Cu"
        Lidx = LAYER_IDX.get(padlayer)
        startd = long_half + 0.35
        placed = None
        for ang in (0, 15, -15, 30, -30, 45, -45, 60, -60, 75, -75):
            if placed is not None: break
            ar = math.radians(ang)
            ca2, sa2 = math.cos(ar), math.sin(ar)
            adx = dx * ca2 - dy * sa2
            ady = dx * sa2 + dy * ca2
            d = startd
            while d < long_half + maxscan:
                vx = pd["x"] + adx * d
                vy = pd["y"] + ady * d
                vi, vj = gi(vx), gj(vy)
                if vi < 2 or vj < 2 or vi >= NX-2 or vj >= NY-2:
                    break
                free = True
                for L in ROUTE_LAYERS:
                    if vm[L][vj, vi]:
                        free = False
                        break
                if free:
                    # verify neck corridor along ray on pad layer using own-pad-cleared occupancy.
                    # own pad metal/ring is same-net geometry; everything else must be respected at all depths.
                    ok = True
                    import numpy as _np
                    base = occ[padlayer]
                    ring = _np.zeros_like(base)
                    rinfl = long_half + 0.227 + GRID
                    i0r = max(0, gi(pd["x"]-rinfl)-1); i1r = min(base.shape[1]-1, gi(pd["x"]+rinfl)+1)
                    j0r = max(0, gj(pd["y"]-rinfl)-1); j1r = min(base.shape[0]-1, gj(pd["y"]+rinfl)+1)
                    # rectangular ring aligned with pad (w/h are global-frame dims for rot 0/90/180/270)
                    for jj in range(j0r, j1r+1):
                        for ii in range(i0r, i1r+1):
                            ddx = gx(ii)-pd["x"]; ddy = gy(jj)-pd["y"]
                            if abs(ddx) <= pd["w"]/2 + 0.227 and abs(ddy) <= pd["h"]/2 + 0.227:
                                ring[jj, ii] = True
                    oce = base & ~ring
                    startd2 = 0.0
                    span = d - startd2
                    if span <= 0:
                        ok = True
                    else:
                        steps = max(1, int(span / GRID))
                        for s2 in range(steps + 1):
                            f2 = s2 / steps
                            nx = pd["x"] + adx * (startd2 + span * f2)
                            ny = pd["y"] + ady * (startd2 + span * f2)
                            ni, nj = gi(nx), gj(ny)
                            if oce[nj, ni]:
                                ok = False
                                break
                    if ok:
                        placed = (round(vx, 3), round(vy, 3))
                        break
                d += GRID
        if placed is None:
            fails.append((pin, "no via slot"))
            continue
        vx, vy = placed
        # neck from pad center to via on pad layer (straight radial; inside pad for first part)
        segs.append(dict(x1=round(pd["x"], 3), y1=round(pd["y"], 3), x2=vx, y2=vy,
                         layer=padlayer, width=width, net=net))
        vias.append(dict(x=vx, y=vy, diameter=via_d, drill=via_drill, net=net))
        # stamp into occ/vm so subsequent pins avoid.
        # occ: track-passage blocking radius; vm: via-center forbidden radius (incl. new via radius+clearance)
        rr = via_d/2 + 0.127 + 0.075 + GRID
        rrvm = via_d/2 + 0.127 + via_d/2 + GRID
        for L in ROUTE_LAYERS:
            i0 = max(0, gi(vx-rr)-1); i1 = min(NX-1, gi(vx+rr)+1)
            j0 = max(0, gj(vy-rr)-1); j1 = min(NY-1, gj(vy+rr)+1)
            r2 = rr*rr
            for j in range(j0, j1+1):
                for i in range(i0, i1+1):
                    ddx = gx(i)-vx; ddy = gy(j)-vy
                    if ddx*ddx+ddy*ddy <= r2:
                        occ[L][j, i] = True
            i0 = max(0, gi(vx-rrvm)-1); i1 = min(NX-1, gi(vx+rrvm)+1)
            j0 = max(0, gj(vy-rrvm)-1); j1 = min(NY-1, gj(vy+rrvm)+1)
            r2 = rrvm*rrvm
            for j in range(j0, j1+1):
                for i in range(i0, i1+1):
                    ddx = gx(i)-vx; ddy = gy(j)-vy
                    if ddx*ddx+ddy*ddy <= r2:
                        vm[L][j, i] = True
        # stamp neck
        steps = max(1, int(math.hypot(vx-pd["x"], vy-pd["y"]) / (GRID*0.5)))
        rinfl = width/2 + 0.127 + GRID*0.5
        arr = occ[padlayer]
        for s2 in range(steps+1):
            f2 = s2/steps
            nx = pd["x"] + (vx-pd["x"])*f2
            ny = pd["y"] + (vy-pd["y"])*f2
            i0 = max(0, gi(nx-rinfl)-1); i1 = min(NX-1, gi(nx+rinfl)+1)
            j0 = max(0, gj(ny-rinfl)-1); j1 = min(NY-1, gj(ny+rinfl)+1)
            r2 = rinfl*rinfl
            for j in range(j0, j1+1):
                for i in range(i0, i1+1):
                    ddx = gx(i)-nx; ddy = gy(j)-ny
                    if ddx*ddx+ddy*ddy <= r2:
                        arr[j, i] = True
    return segs, vias, fails

print("sigfanout loaded")
