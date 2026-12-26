"""Mechanical cleanup of campaign debris.

Modes (combinable):
  --dups        delete co-located duplicate vias (same spot, same net) keeping one
  --dangling    delete tracks/vias that touch nothing (uses the DRC report)
  --report      just print what would go, change nothing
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

BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
APPLY = "--apply" in sys.argv
DO_DUPS = "--dups" in sys.argv
DO_DANGLING = "--dangling" in sys.argv
DRC = None
if "--drc" in sys.argv:
    DRC = sys.argv[sys.argv.index("--drc") + 1]

board = pcbnew.LoadBoard(BOARD)


def mm(v):
    return pcbnew.ToMM(v)


tracks = board.GetTracks()
vias = [t for t in tracks if type(t).__name__ == "PCB_VIA"]
segs = [t for t in tracks if type(t).__name__ == "PCB_TRACK"]


def via_xy(v):
    p = v.GetPosition()
    return (mm(p.x), mm(p.y))


def vwidth(v):
    try:
        return mm(v.GetWidth(pcbnew.F_Cu))
    except Exception:
        return 0.0


kill = []
notes = []

# ---- 1. co-located duplicate vias -------------------------------------------
if DO_DUPS:
    buckets = {}
    for v in vias:
        x, y = via_xy(v)
        key = (round(x / 0.02), round(y / 0.02), v.GetNetname())
        buckets.setdefault(key, []).append(v)
    dup_groups = 0
    dup_removed = 0
    for key, group in buckets.items():
        if len(group) < 2:
            continue
        dup_groups += 1
        group.sort(key=lambda v: (-vwidth(v), -v.GetDrillValue()))
        keep = group[0]
        for v in group[1:]:
            kill.append(v)
            dup_removed += 1
    notes.append("duplicate via groups=%d removed=%d" % (dup_groups, dup_removed))

# ---- 2. dangling items from the DRC report ----------------------------------
if DO_DANGLING and DRC:
    report = json.load(open(DRC, encoding="utf-8"))
    index = {t.m_Uuid.AsString(): t for t in tracks}
    d_tracks, d_vias = [], []
    for v in report["violations"]:
        if v["type"] not in ("track_dangling", "via_dangling"):
            continue
        for it in v.get("items", []):
            obj = index.get(it.get("uuid"))
            if obj is None:
                continue
            (d_vias if type(obj).__name__ == "PCB_VIA" else d_tracks).append(obj)
    notes.append("drc dangling: tracks=%d vias=%d" % (len(d_tracks), len(d_vias)))
    kill.extend(d_tracks)

    # a "dangling" via can still be the missing link of a 0.125mm gap - keep it
    # whenever same-net copper sits within 0.2mm of its barrel
    def near_same_net(x, y, net):
        for t in tracks:
            if t.GetNetname() != net:
                continue
            if type(t).__name__ == "PCB_VIA":
                vx, vy = via_xy(t)
                d = math.hypot(vx - x, vy - y)
                if 0.02 < d < 0.2:
                    return True
                continue
            a, b = t.GetStart(), t.GetEnd()
            for (ex, ey) in ((mm(a.x), mm(a.y)), (mm(b.x), mm(b.y))):
                d = math.hypot(ex - x, ey - y)
                if 0.02 < d < 0.2:
                    return True
        for fp in board.GetFootprints():
            if fp.GetReference() is None:
                continue
            for pad in fp.Pads():
                if pad.GetNetname() != net:
                    continue
                pp = pad.GetPosition()
                if math.hypot(mm(pp.x) - x, mm(pp.y) - y) < 0.25:
                    return True
        return False

    kept = []
    for v in (d_vias if "--dangling-vias" in sys.argv else []):
        x, y = via_xy(v)
        if near_same_net(x, y, v.GetNetname()):
            kept.append(v)
        else:
            kill.append(v)
    if kept:
        notes.append("dangling vias kept (same-net copper nearby, gap to heal): %d" % len(kept))

notes.insert(0, "board: %d tracks, %d vias" % (len(segs), len(vias)))
seen = set()
uniq = []
for it in kill:
    k = id(it)
    if k in seen:
        continue
    seen.add(k)
    uniq.append(it)

for it in uniq:
    kind = type(it).__name__
    desc = ""
    if kind == "PCB_VIA":
        x, y = via_xy(it)
        desc = "(%.3f,%.3f) net=%s" % (x, y, it.GetNetname())
    else:
        a, b = it.GetStart(), it.GetEnd()
        desc = "(%.3f,%.3f)->(%.3f,%.3f) net=%s" % (
            mm(a.x), mm(a.y), mm(b.x), mm(b.y), it.GetNetname())
    print("[DEL] %-9s %s" % (kind, desc))

for n in notes:
    print("[INFO] %s" % n)
print("[TOTAL] %d items to delete" % len(uniq))

if APPLY and uniq:
    stamp = time.strftime("%Y%m%d.%H%M%S")
    bak = "%s.bak-pre-cleanup.%s" % (BOARD, stamp)
    shutil.copy2(BOARD, bak)
    print("backup -> %s" % os.path.basename(bak))
    for it in uniq:
        board.Remove(it)
    pcbnew.SaveBoard(BOARD, board)
    print("saved: removed %d" % len(uniq))
