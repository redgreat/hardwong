"""Plane stitching: land one legal via per isolated pad island on its plane.

GND -> In1 plane, +3V3 -> In2 plane, /SYS_RAW -> In3 plane.
Candidate = pad centre, then a spiral around it (0.1..1.2mm, 0.05 step).
A candidate is accepted when
  * the via barrel clears every other net's copper (exactcheck.check_via), and
  * the via barrel sits strictly inside the target net's filled zone on the
    plane layer (pcbnew SHAPE_POLY_SET test), and
  * if it is not the pad centre, the joining track from the pad is clear too.

Dry run by default; --apply injects and saves a backup first.
"""
import math
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew
from exactcheck import ExactCopper

BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
COPPER = os.path.join(os.environ.get("TEMP", "."), "exactcopper.json")
APPLY = "--apply" in sys.argv

PLANES = {
    "GND": ["In1.Cu", "In4.Cu"],
    "+3V3": ["In2.Cu"],
    "/SYS_RAW": ["In3.Cu"],
}

# isolated islands reported by oracle_all.py: (net, [ (ref-pad hint, x, y) ], note)
ISLANDS = [
    ("+3V3", [("U5-5", 37.5, 15.085)]),
    ("+3V3", [("U7-1", 47.237, 16.25), ("U7-10", 47.5, 16.762)]),
    ("/SYS_RAW", [("U15-3", 57.4, 49.75)]),
    ("GND", [("U16-48", 46.75, 37.663)]),
    ("GND", [("U16-70", 57.75, 37.663), ("U9-5", 55.4, 39.25)]),
    ("GND", [("U16-107", 60.663, 18.75)]),
    ("GND", [("U15-24", 56.0, 47.15)]),
]

LAYERMAP = {"F.Cu": pcbnew.F_Cu, "In1.Cu": pcbnew.In1_Cu, "In2.Cu": pcbnew.In2_Cu,
            "In3.Cu": pcbnew.In3_Cu, "In4.Cu": pcbnew.In4_Cu, "B.Cu": pcbnew.B_Cu}

board = pcbnew.LoadBoard(BOARD)
ec = ExactCopper(COPPER)


def mm(v):
    return pcbnew.ToMM(v)


def v2(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))


# ---- plane fill index -------------------------------------------------------
planepoly = {}  # (net, layer) -> [SHAPE_POLY_SET]
for z in board.Zones():
    net = z.GetNetname()
    ls = z.GetLayerSet()
    for lname, lid in LAYERMAP.items():
        try:
            if not ls.Contains(lid):
                continue
        except Exception:
            continue
        polys = z.GetFilledPolysList(lid)
        if polys.OutlineCount() == 0:
            continue
        planepoly.setdefault((net, lname), []).append(polys)


def inside_plane(net, layer, x, y, r):
    """via pad must be fully inside the net's plane fill on this layer"""
    polys = planepoly.get((net, layer), [])
    if not polys:
        return False, "no plane fill"
    probes = [(x, y)] + [(x + r * math.cos(a), y + r * math.sin(a))
                         for a in [i * math.pi / 4 for i in range(8)]]
    for ps in polys:
        if all(ps.Contains(v2(px, py)) for px, py in probes):
            return True, ""
        if ps.Contains(v2(x, y)):
            return False, "via pad straddles a plane void"
    return False, "point outside plane fill"


def find_pad(dex, name):
    ref, pad = name.split("-", 1)
    for fp in board.GetFootprints():
        if fp.GetReference() != ref:
            continue
        for p in fp.Pads():
            if p.GetPadName() == pad:
                return p
    return None


def pad_layer_name(p):
    return "B.Cu" if p.IsFlipped() else "F.Cu"


def spiral(step=0.05, rmax=1.2):
    yield (0.0, 0.0)
    r = step
    while r <= rmax + 1e-9:
        n = max(8, int(2 * math.pi * r / step))
        for i in range(n):
            a = 2 * math.pi * i / n
            yield (r * math.cos(a), r * math.sin(a))
        r += step


def seg_clear(x1, y1, x2, y2, layer, net, w):
    v = ec.check_track(x1, y1, x2, y2, layer, w, net, clearance=0.13, skip_zones=True)
    return (not v), v


def plan_island(net, members, rmax=1.2):
    planes = PLANES[net]
    pads = [find_pad(0, m[0]) for m in members]
    pads = [p for p in pads if p is not None]
    if not pads:
        return None, "pads not found"
    stats = {"tried": 0, "clear_fail": 0, "plane_fail": 0, "track_fail": 0}
    for size, drill in ((0.45, 0.2), (0.3, 0.2)):
        for pad in pads:
            pos = pad.GetPosition()
            px, py = mm(pos.x), mm(pos.y)
            for plane in planes:
                for dx, dy in spiral(rmax=rmax):
                    stats["tried"] += 1
                    x, y = px + dx, py + dy
                    if ec.check_via(x, y, net, via_size=size, clearance=0.13):
                        stats["clear_fail"] += 1
                        continue
                    okin, _why = inside_plane(net, plane, x, y, size / 2)
                    if not okin:
                        stats["plane_fail"] += 1
                        continue
                    if abs(dx) < 1e-9 and abs(dy) < 1e-9:
                        return {"pad": pad, "x": x, "y": y, "size": size, "drill": drill,
                                "track": None, "plane": plane}, ""
                    lay = pad_layer_name(pad)
                    w = 0.2 if net == "GND" else 0.25
                    oks, _sv = seg_clear(px, py, x, y, lay, net, w)
                    if not oks:
                        stats["track_fail"] += 1
                        continue
                    return {"pad": pad, "x": x, "y": y, "size": size, "drill": drill,
                            "track": (px, py, x, y, lay, w), "plane": plane}, ""
    return None, "candidates=%d clearance-blocked=%d off-plane=%d track-blocked=%d" % (
        stats["tried"], stats["clear_fail"], stats["plane_fail"], stats["track_fail"])


def apply_plan(net, plan):
    ni = None
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname() == net:
                ni = board.GetNetInfo().GetNetItem(p.GetNetCode())
                break
        if ni:
            break
    tr = plan["track"]
    if tr:
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(v2(tr[0], tr[1]))
        t.SetEnd(v2(tr[2], tr[3]))
        t.SetWidth(pcbnew.FromMM(tr[5]))
        t.SetLayer(LAYERMAP[tr[4]])
        if ni:
            t.SetNet(ni)
        board.Add(t)
    via = pcbnew.PCB_VIA(board)
    via.SetPosition(v2(plan["x"], plan["y"]))
    via.SetWidth(pcbnew.FromMM(plan["size"]))
    via.SetDrill(pcbnew.FromMM(plan["drill"]))
    if ni:
        via.SetNet(ni)
    board.Add(via)


print("board: %s   apply=%s" % (os.path.basename(BOARD), APPLY))
results = []
for net, members in ISLANDS:
    t0 = time.time()
    plan, why = plan_island(net, members, rmax=3.0)
    label = "%s island %s" % (net, ",".join(m[0] for m in members))
    if not plan:
        print("[MISS] %s  %s (%.0fs)" % (label, why, time.time() - t0))
        continue
    pos = plan["pad"].GetPosition()
    print("[PLAN] %s  via %.2f/%.2f@(%.3f,%.3f) on %s track=%s (%.0fs)" % (
        label, plan["size"], plan["drill"], plan["x"], plan["y"], plan["plane"],
        "none" if plan["track"] is None else "%s %.2fmm %s w%.2f" % (
            "via-on-pad" if abs(plan["x"] - mm(pos.x)) < 1e-6 and abs(plan["y"] - mm(pos.y)) < 1e-6 else "offset",
            math.hypot(plan["track"][2] - plan["track"][0], plan["track"][3] - plan["track"][1]),
            plan["track"][4], plan["track"][5]),
        time.time() - t0))
    results.append((net, members, plan))

if APPLY and results:
    stamp = time.strftime("%Y%m%d.%H%M%S")
    bak = "%s.bak-pre-planestitch.%s" % (BOARD, stamp)
    shutil.copy2(BOARD, bak)
    print("\nbackup -> %s" % os.path.basename(bak))
    for net, members, plan in results:
        apply_plan(net, plan)
    pcbnew.SaveBoard(BOARD, board)
    print("saved %d islands" % len(results))
else:
    print("\ndry run: %d islands plannable, %d unplanned" % (len(results), len(ISLANDS) - len(results)))

