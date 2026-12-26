"""Route an isolated island to a legal plane-landing via.

For one net: scan a window around the island pads for through-via sites that
are clearance-clean and sit inside the net's plane fill, then A* from the pad to
each site (nearest first) on the signal layers. The first path that validates
end to end gets injected, together with the via.

Usage:
  python land_route.py <net> <plane-layer> <ref-pad>[,<ref-pad>...] [--apply] [--radius 6]
"""
import math
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
import json

import pcbnew
from astroute4 import AStarRouter4, compress
from exactcheck import ExactCopper

BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
COPPER = os.path.join(os.environ.get("TEMP", "."), "exactcopper.json")
LAYERMAP = {"F.Cu": pcbnew.F_Cu, "In1.Cu": pcbnew.In1_Cu, "In2.Cu": pcbnew.In2_Cu,
            "In3.Cu": pcbnew.In3_Cu, "In4.Cu": pcbnew.In4_Cu, "B.Cu": pcbnew.B_Cu}


def v2(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))


def mm(v):
    return pcbnew.ToMM(v)


net = sys.argv[1]
plane = sys.argv[2]
pad_spec = sys.argv[3]
PAIR = plane == "-"
GX = GY = None
if PAIR:
    if "--to" not in sys.argv:
        print("pair mode needs --to x,y")
        sys.exit(2)
    GX, GY = [float(v) for v in sys.argv[sys.argv.index("--to") + 1].split(",")]
APPLY = "--apply" in sys.argv
RADIUS = 6.0
if "--radius" in sys.argv:
    RADIUS = float(sys.argv[sys.argv.index("--radius") + 1])
MARGIN = 14
if "--margin" in sys.argv:
    MARGIN = int(sys.argv[sys.argv.index("--margin") + 1])
MINAREA = 300.0
if "--minarea" in sys.argv:
    MINAREA = float(sys.argv[sys.argv.index("--minarea") + 1])

board = pcbnew.LoadBoard(BOARD)
ec = ExactCopper(COPPER)
router = AStarRouter4(COPPER, grid=0.125, clr=0.13, w=0.15, via_size=0.3)
router.trust_start = True

planepoly = {}
for z in board.Zones():
    if z.GetIsRuleArea():
        continue
    ls = z.GetLayerSet()
    for lname, lid in LAYERMAP.items():
        try:
            if not ls.Contains(lid):
                continue
        except Exception:
            continue
        polys = z.GetFilledPolysList(lid)
        if polys.OutlineCount():
            planepoly.setdefault((z.GetNetname(), lname), []).append(polys)


_dst = json.load(open(COPPER))


def _area(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2.0


def _in_poly(px, py, pts):
    ins = False
    n = len(pts)
    j = n - 1
    for i in range(n):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-30) + xi):
            ins = not ins
        j = i
    return ins


BIG = [z for z in _dst["zones"]
       if z["net"] == net and z["layer"] == plane and _area(z["pts"]) >= MINAREA]


def in_big_plane(x, y):
    """inside a connected plane fragment (not a pour sliver), ignoring nothing"""
    for z in BIG:
        if _in_poly(x, y, z["pts"]):
            return True
    return False


HOLES = []
for _t in board.GetTracks():
    if type(_t).__name__ == "PCB_VIA":
        _p = _t.GetPosition()
        HOLES.append((mm(_p.x), mm(_p.y), mm(_t.GetDrillValue())))
for _fp in board.GetFootprints():
    for _pd in _fp.Pads():
        if _pd.GetDrillSizeX() > 0:
            _p = _pd.GetPosition()
            HOLES.append((mm(_p.x), mm(_p.y), mm(_pd.GetDrillSizeX())))


def hole_ok(x, y, drill, skip=0.02):
    """hole-to-hole 0.25mm rule against every existing hole (any net)"""
    for hx, hy, hd in HOLES:
        d = math.hypot(hx - x, hy - y)
        if d < skip:
            continue
        if d < 0.25 + (drill + hd) / 2:
            return False
    return True


def inside_plane(x, y, r):
    polys = planepoly.get((net, plane), [])
    probes = [(x, y)] + [(x + r * math.cos(a), y + r * math.sin(a))
                         for a in [i * math.pi / 4 for i in range(8)]]
    for ps in polys:
        if all(ps.Contains(v2(px, py)) for px, py in probes):
            return True
    return False


def find_pad(name):
    ref, pad = name.split("-", 1)
    for fp in board.GetFootprints():
        if fp.GetReference() != ref:
            continue
        for p in fp.Pads():
            if p.GetPadName() == pad:
                return p
    return None


pads = [find_pad(n) for n in pad_spec.split(",")]
pads = [p for p in pads if p]
if not pads:
    print("no pads found for %s" % pad_spec)
    sys.exit(2)
src = pads[0].GetPosition()
sx, sy = mm(src.x), mm(src.y)
print("net=%s plane=%s source=%s (%.3f,%.3f) radius=%.1f apply=%s" % (
    net, plane, pad_spec, sx, sy, RADIUS, APPLY))

PAD_LAYERS = []
for _p in pads:
    _ln = "B.Cu" if _p.IsFlipped() else "F.Cu"
    _i = router.layers.index(_ln) if _ln in router.layers else None
    if _i is not None and _i not in PAD_LAYERS:
        PAD_LAYERS.append(_i)
    # through-hole pads are reachable from any layer
    try:
        if _p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
            PAD_LAYERS = list(range(len(router.layers)))
            break
    except Exception:
        pass
if not PAD_LAYERS:
    PAD_LAYERS = list(range(len(router.layers)))
print("start layers: %s" % [router.layers[i] for i in PAD_LAYERS])

sites = []
if PAIR:
    sites = [(math.hypot(GX - sx, GY - sy), GX, GY, 0.0, 0.0)]
step = 0.15
n = int(RADIUS / step)
t0 = time.time()
for i in range(-n, n + 1) if not PAIR else range(0):
    for j in range(-n, n + 1):
        x, y = sx + i * step, sy + j * step
        if math.hypot(i, j) * step > RADIUS:
            continue
        if not inside_plane(x, y, 0.15):
            continue
        if not PAIR and BIG and not in_big_plane(x, y):
            continue
        for size, drill in ((0.3, 0.2),):
            if not ec.check_via(x, y, net, via_size=size, clearance=0.13) and hole_ok(x, y, drill):
                sites.append((math.hypot(i, j) * step, x, y, size, drill))
                break
print("legal landing sites: %d (scanned %.0fs, big-plane fragments=%d minarea=%.0f)" % (
    len(sites), time.time() - t0, len(BIG), MINAREA))
sites.sort()
for s in sites[:8]:
    print("   site d=%.2f (%.3f,%.3f) via %.2f/%.2f" % s)

if not sites:
    sys.exit(1)


def validate(segs, vias):
    bad = []
    for x1, y1, x2, y2, lay in segs:
        w = router.w
        lay = router.layers[lay] if isinstance(lay, int) else lay
        v = ec.check_track(x1, y1, x2, y2, lay, w, net, clearance=0.13, skip_zones=True)
        if v:
            bad.append((lay, x1, y1, x2, y2, v[:3]))
    for (x, y, size) in vias:
        v = ec.check_via(x, y, net, via_size=size, clearance=0.13)
        if v:
            bad.append(("via", x, y, size, v[:3]))
    return bad


won = None
router.start_layers = PAD_LAYERS
for idx, (d, tx, ty, size, drill) in enumerate(sites[:60]):
    path, why = router.route(net, (sx, sy), (tx, ty),
                             maxiter=250000, weight=2.0,
                             margin_w=MARGIN, margin_e=MARGIN, margin_n=MARGIN, margin_s=MARGIN,
                             surf_cost=2, via_cost=6)
    if not path:
        print("  site %d (%.2f,%.2f) d=%.2f: %s" % (idx, tx, ty, d, why))
        continue
    comp = compress(path["path"], router.G)
    segs = [tuple(s) for s in comp["segs"]]
    vias = [(v[0], v[1], router.via_size) for v in comp["vias"]]
    # stitch pad centre and the landing site into the path
    if segs:
        x1, y1, x2, y2, lay = segs[0]
        if math.hypot(x1 - sx, y1 - sy) > 1e-6:
            segs.insert(0, (sx, sy, x1, y1, lay))
        x1, y1, x2, y2, lay = segs[-1]
        if math.hypot(x2 - tx, y2 - ty) > 1e-6:
            segs.append((x2, y2, tx, ty, lay))
    if size:
        # vias from the path connect layer transitions; the landing via is separate
        if not any(math.hypot(v[0] - tx, v[1] - ty) < 1e-6 for v in vias):
            vias.append((tx, ty, size))
    elif len(pads) > 1:
        gl = "B.Cu" if pads[1].IsFlipped() else "F.Cu"
        gi = router.layers.index(gl)
        arrived = segs[-1][4] if segs else None
        if arrived != gi and not any(math.hypot(v[0] - tx, v[1] - ty) < 0.02 for v in vias):
            vias.append((tx, ty, 0.3))
            print("  note: path arrives on %s, goal pad copper on %s -> landing via at goal" % (
                router.layers[arrived], gl))
    if segs and isinstance(segs[0][4], int) and segs[0][4] not in PAD_LAYERS:
        print("  site %d: path starts on %s, pad copper is on %s - rejected" % (
            idx, router.layers[segs[0][4]], [router.layers[i] for i in PAD_LAYERS]))
        continue
    bad = validate(segs, vias)
    if bad:
        print("  site %d (%.2f,%.2f): path found but %d validation violations, e.g. %s" % (
            idx, tx, ty, len(bad), bad[:2]))
        continue
    print("  site %d (%.2f,%.2f) d=%.2f: PATH OK %d segs %d vias cost=%.2f iters=%d %.0fs" % (
        idx, tx, ty, d, len(segs), len(vias), path["cost"], path["iters"], path["elapsed"]))
    won = (segs, vias, size, drill, tx, ty)
    break

if not won:
    print("no landing path found")
    sys.exit(1)

segs, vias, size, drill, tx, ty = won
for s in segs:
    print("   seg (%.3f,%.3f)->(%.3f,%.3f) %s" % s)
for v in vias:
    print("   via (%.3f,%.3f) %.2f" % v)

if APPLY:
    stamp = time.strftime("%Y%m%d.%H%M%S")
    bak = "%s.bak-pre-landroute.%s" % (BOARD, stamp)
    shutil.copy2(BOARD, bak)
    print("backup -> %s" % os.path.basename(bak))
    ni = None
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname() == net:
                ni = board.GetNetInfo().GetNetItem(p.GetNetCode())
                break
        if ni:
            break
    for x1, y1, x2, y2, lay in segs:
        lay = router.layers[lay] if isinstance(lay, int) else lay
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(v2(x1, y1))
        t.SetEnd(v2(x2, y2))
        t.SetWidth(pcbnew.FromMM(router.w))
        t.SetLayer(LAYERMAP[lay])
        if ni:
            t.SetNet(ni)
        board.Add(t)
    for x, y, sz in vias:
        if not sz:
            continue
        via = pcbnew.PCB_VIA(board)
        via.SetPosition(v2(x, y))
        via.SetWidth(pcbnew.FromMM(sz))
        via.SetDrill(pcbnew.FromMM(drill if sz == size else 0.2))
        if ni:
            via.SetNet(ni)
        board.Add(via)
    pcbnew.SaveBoard(BOARD, board)
    print("saved: %d tracks + %d vias for %s" % (len(segs), len(vias), net))
