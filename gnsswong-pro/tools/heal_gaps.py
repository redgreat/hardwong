"""Heal KiCad "unconnected_items" gaps by extending track endpoints.

Reads a kicad-cli DRC json report, pairs each unconnected violation's two items,
and for track<->track / track<->via / track<->pad pairs adds the missing stub
(layer compatible, clearance validated). Zone pairs are skipped - those are pour
islands, handled by plane stitching.

  python heal_gaps.py <drc.json> [--apply] [--limit-mm 0.6]
"""
import json
import math
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew
from exactcheck import ExactCopper, seg_pt_dist

BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
COPPER = os.path.join(os.environ.get("TEMP", "."), "exactcopper.json")
DRC = sys.argv[1]
APPLY = "--apply" in sys.argv
LIMIT = 0.6
if "--limit-mm" in sys.argv:
    LIMIT = float(sys.argv[sys.argv.index("--limit-mm") + 1])
W = 0.15
CLR = 0.13
LAYERMAP = {"F.Cu": pcbnew.F_Cu, "In1.Cu": pcbnew.In1_Cu, "In2.Cu": pcbnew.In2_Cu,
            "In3.Cu": pcbnew.In3_Cu, "In4.Cu": pcbnew.In4_Cu, "B.Cu": pcbnew.B_Cu}
LAYERNAME = {v: k for k, v in LAYERMAP.items()}


def mm(v):
    return pcbnew.ToMM(v)


def v2(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))


board = pcbnew.LoadBoard(BOARD)
ec = ExactCopper(COPPER)
index = {}
for t in board.GetTracks():
    index[t.m_Uuid.AsString()] = t
for fp in board.GetFootprints():
    for p in fp.Pads():
        index[p.m_Uuid.AsString()] = p
for z in board.Zones():
    index[z.m_Uuid.AsString()] = z


def item_net(it):
    try:
        return it.GetNetname()
    except Exception:
        return ""


def track_ends(it):
    return [(mm(it.GetStart().x), mm(it.GetStart().y)), (mm(it.GetEnd().x), mm(it.GetEnd().y))]


def nearest_on_track(it, px, py):
    x1, y1 = mm(it.GetStart().x), mm(it.GetStart().y)
    x2, y2 = mm(it.GetEnd().x), mm(it.GetEnd().y)
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy
    if L2 == 0:
        return (x1, y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / L2))
    return (x1 + t * dx, y1 + t * dy)


def pad_point(p, px, py):
    pos = p.GetPosition()
    cx, cy = mm(pos.x), mm(pos.y)
    hw, hh = mm(p.GetSizeX()) / 2, mm(p.GetSizeY()) / 2
    return (max(cx - hw, min(cx + hw, px)), max(cy - hh, min(cy + hh, py)))


def pad_layer(p):
    return "B.Cu" if p.IsFlipped() else "F.Cu"


report = json.load(open(DRC, encoding="utf-8"))
plans = []
skipped = []
for v in report["unconnected_items"]:
    items = v.get("items", [])
    if len(items) != 2:
        skipped.append(("items!=2", v["items"][0]["description"][:40]))
        continue
    a = index.get(items[0]["uuid"])
    b = index.get(items[1]["uuid"])
    if a is None or b is None:
        skipped.append(("missing item", items[0]["description"][:40]))
        continue
    if type(a).__name__ == "ZONE" or type(b).__name__ == "ZONE":
        skipped.append(("zone pair", items[0]["description"][:40]))
        continue
    if item_net(a) != item_net(b):
        skipped.append(("net mismatch", "%s vs %s" % (item_net(a), item_net(b))))
        continue
    net = item_net(a)
    # decide which side moves: prefer the track; pad/via stays put
    cand = []
    for mover, anchor in ((a, b), (b, a)):
        if type(mover).__name__ != "PCB_TRACK":
            continue
        lay = LAYERNAME.get(mover.GetLayer(), "?")
        kind = type(anchor).__name__
        if kind == "PAD":
            if pad_layer(anchor) != lay:
                continue
            for (ex, ey) in track_ends(mover):
                tx, ty = pad_point(anchor, ex, ey)
                cand.append((math.hypot(tx - ex, ty - ey), ex, ey, tx, ty, lay, "pad:" + kind))
        elif kind == "PCB_VIA":
            p = anchor.GetPosition()
            cx, cy = mm(p.x), mm(p.y)
            for (ex, ey) in track_ends(mover):
                cand.append((math.hypot(cx - ex, cy - ey), ex, ey, cx, cy, lay, "via"))
        elif kind == "PCB_TRACK":
            alay = LAYERNAME.get(anchor.GetLayer(), "?")
            if alay != lay:
                continue
            for (ex, ey) in track_ends(mover):
                for (ax, ay) in track_ends(anchor):
                    cand.append((math.hypot(ax - ex, ay - ey), ex, ey, ax, ay, lay, "track"))
                px, py = nearest_on_track(anchor, ex, ey)
                cand.append((math.hypot(px - ex, py - ey), ex, ey, px, py, lay, "track-on"))
    if not cand:
        skipped.append(("no compatible stub", "%s | %s" % (items[0]["description"][:38], items[1]["description"][:38])))
        continue
    cand.sort()
    d, ex, ey, tx, ty, lay, how = cand[0]
    if d > LIMIT:
        skipped.append(("gap %.2fmm > limit" % d, "%s | %s" % (items[0]["description"][:34], items[1]["description"][:34])))
        continue
    if d < 1e-6:
        skipped.append(("already touching", items[0]["description"][:40]))
        continue
    viol = ec.check_track(ex, ey, tx, ty, lay, W, net, clearance=CLR, skip_zones=True)
    if viol:
        skipped.append(("clearance %s" % (viol[:1],), "%s | %s" % (items[0]["description"][:34], items[1]["description"][:34])))
        continue
    plans.append({"net": net, "seg": (ex, ey, tx, ty, lay), "d": d, "how": how,
                  "what": "%s | %s" % (items[0]["description"][:38], items[1]["description"][:38])})

print("unconnected violations: %d" % len(report["unconnected_items"]))
print("plannable stubs: %d   skipped: %d\n" % (len(plans), len(skipped)))
for p in plans:
    ex, ey, tx, ty, lay = p["seg"]
    print("[STUB] %-18s %-9s (%.3f,%.3f)->(%.3f,%.3f) %.3fmm  %s" % (
        p["net"], lay, ex, ey, tx, ty, p["d"], p["how"]))
print()
for why, what in skipped:
    print("[SKIP] %-22s %s" % (why, what))

if APPLY and plans:
    stamp = time.strftime("%Y%m%d.%H%M%S")
    bak = "%s.bak-pre-healgaps.%s" % (BOARD, stamp)
    shutil.copy2(BOARD, bak)
    print("\nbackup -> %s" % os.path.basename(bak))
    netitem = {}
    for fp in board.GetFootprints():
        for pd in fp.Pads():
            n = pd.GetNetname()
            if n and n not in netitem:
                netitem[n] = board.GetNetInfo().GetNetItem(pd.GetNetCode())
    added = 0
    for p in plans:
        ni = netitem.get(p["net"])
        if not ni:
            continue
        ex, ey, tx, ty, lay = p["seg"]
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(v2(ex, ey))
        t.SetEnd(v2(tx, ty))
        t.SetWidth(pcbnew.FromMM(W))
        t.SetLayer(LAYERMAP[lay])
        t.SetNet(ni)
        board.Add(t)
        added += 1
    pcbnew.SaveBoard(BOARD, board)
    print("saved %d stubs" % added)
