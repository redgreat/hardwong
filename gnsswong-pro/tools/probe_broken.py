"""Probe every broken net: island split, nearest pad pair, and which cheap
connection shapes are actually clear (straight, L, via-in-pad landing).

Read-only. Prints a plan table; nothing is written to the board.
"""
import json
import math
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew
from exactcheck import ExactCopper

BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
COPPER = os.path.join(tempfile.gettempdir(), "exactcopper.json")
SIG = ["F.Cu", "In3.Cu", "In4.Cu", "B.Cu"]
W = 0.15
CLR = 0.13

board = pcbnew.LoadBoard(BOARD)
ec = ExactCopper(COPPER)


def mm(v):
    return pcbnew.ToMM(v)


def pad_layer(p):
    return "B.Cu" if p.IsFlipped() else "F.Cu"


def pad_name(p):
    try:
        return "%s-%s" % (p.GetParent().GetReference(), p.GetPadName())
    except Exception:
        return "?-%s" % p.GetPadName()


def pad_xy(p):
    pos = p.GetPosition()
    return (mm(pos.x), mm(pos.y))


def islands_for(net):
    pads = [p for fp in board.GetFootprints() for p in fp.Pads() if p.GetNetname() == net]
    if len(pads) < 2:
        return []
    conn = board.GetConnectivity()
    parent = list(range(len(pads)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    key = [(round(x, 3), round(y, 3)) for x, y in (pad_xy(p) for p in pads)]
    for i in range(len(pads)):
        hits = set()
        for it in conn.GetConnectedItems(pads[i]):
            if type(it).__name__ == "PAD":
                pos = it.GetPosition()
                hits.add((round(mm(pos.x), 3), round(mm(pos.y), 3)))
        for j in range(i + 1, len(pads)):
            if key[j] in hits:
                union(i, j)
    groups = {}
    for i in range(len(pads)):
        groups.setdefault(find(i), []).append(pads[i])
    return list(groups.values())


def seg_ok(x1, y1, x2, y2, layer, net, clr=CLR):
    v = ec.check_track(x1, y1, x2, y2, layer, W, net, clearance=clr, skip_zones=True)
    return (not v), v


def via_ok(x, y, net, size=0.3, clr=CLR):
    v = ec.check_via(x, y, net, via_size=size, clearance=clr)
    return (not v), v


def l_shape(x1, y1, x2, y2, layer, net):
    """two candidate elbows"""
    for (mx, my) in ((x2, y1), (x1, y2)):
        ok1, v1 = seg_ok(x1, y1, mx, my, layer, net)
        ok2, v2 = seg_ok(mx, my, x2, y2, layer, net)
        if ok1 and ok2:
            return True, ((x1, y1, mx, my), (mx, my, x2, y2))
    return False, None


def probe(net):
    isl = islands_for(net)
    if len(isl) < 2:
        return None
    print("\n=== %s : %d islands %s" % (net, len(isl), [len(g) for g in isl]))
    best = None
    for a_i in range(len(isl)):
        for b_i in range(a_i + 1, len(isl)):
            for pa in isl[a_i]:
                for pb in isl[b_i]:
                    ax, ay = pad_xy(pa)
                    bx, by = pad_xy(pb)
                    d = math.hypot(bx - ax, by - ay)
                    if best is None or d < best[0]:
                        best = (d, pa, pb)
    d, pa, pb = best
    ax, ay = pad_xy(pa)
    bx, by = pad_xy(pb)
    la, lb = pad_layer(pa), pad_layer(pb)
    straight, sv = seg_ok(ax, ay, bx, by, la, net) if la == lb else (False, [("layer-mismatch",)])
    elbow, _ = l_shape(ax, ay, bx, by, la, net) if la == lb else (False, None)
    va_ok, va_v = via_ok(ax, ay, net)
    vb_ok, vb_v = via_ok(bx, by, net)
    print("  nearest pair %s(%.3f,%.3f,%s) <-> %s(%.3f,%.3f,%s) dist=%.2fmm" % (
        pad_name(pa), ax, ay, la, pad_name(pb), bx, by, lb, d))
    print("  straight[%s]=%s %s" % (la, straight, sv[:2] if sv else ""))
    print("  elbow[%s]=%s" % (la, elbow))
    print("  viaA(size0.3)=%s %s   viaB=%s %s" % (va_ok, va_v[:2], vb_ok, vb_v[:2]))
    return {"net": net, "a": (pad_name(pa), ax, ay, la), "b": (pad_name(pb), bx, by, lb), "d": d}


NETS = sys.argv[1:] or [
    "+3V3", "/BARO_INT", "/CHG_BTST2", "/CHG_SDRV", "/FUEL_ALRT_N",
    "/IMU_SCK", "/SYS_RAW", "GND",
]
out = []
for n in NETS:
    r = probe(n)
    if r:
        out.append(r)
json.dump(out, open(os.path.join(tempfile.gettempdir(), "broken_plan.json"), "w"), indent=1)
print("\nwritten %s" % os.path.join(tempfile.gettempdir(), "broken_plan.json"))
