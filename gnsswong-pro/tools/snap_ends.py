"""Snap track endpoints onto coincident same-net copper.

Campaign debris: duplicate vias removed, endpoints left 0.01-0.05mm off. Any
track endpoint within <tol> of a same-net via centre (or of another same-net
track endpoint) is moved exactly onto it, which restores connectivity without
adding copper.

  python snap_ends.py [--tol 0.06] [--apply]
"""
import math
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew

BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
TOL = 0.06
if "--tol" in sys.argv:
    TOL = float(sys.argv[sys.argv.index("--tol") + 1])
APPLY = "--apply" in sys.argv
board = pcbnew.LoadBoard(BOARD)


def mm(v):
    return pcbnew.ToMM(v)


def v2(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))


vias = []
pads = []
for t in board.GetTracks():
    if type(t).__name__ == "PCB_VIA":
        p = t.GetPosition()
        vias.append((mm(p.x), mm(p.y), t.GetNetname()))
trk = [t for t in board.GetTracks() if type(t).__name__ == "PCB_TRACK"]

moves = []
for t in trk:
    net = t.GetNetname()
    for end in ("start", "end"):
        pt = t.GetStart() if end == "start" else t.GetEnd()
        x, y = mm(pt.x), mm(pt.y)
        best = None
        for vx, vy, vn in vias:
            if vn != net:
                continue
            d = math.hypot(vx - x, vy - y)
            if 1e-9 < d <= TOL and (best is None or d < best[0]):
                best = (d, vx, vy, "via")
        if best is None:
            # pads are stable anchors too; track-to-track snapping would let two
            # ends swap places and break contact, so it is not attempted
            for fp in board.GetFootprints():
                for pd in fp.Pads():
                    if pd.GetNetname() != net:
                        continue
                    pp = pd.GetPosition()
                    ox, oy = mm(pp.x), mm(pp.y)
                    d = math.hypot(ox - x, oy - y)
                    if 1e-9 < d <= TOL and (best is None or d < best[0]):
                        best = (d, ox, oy, "pad")
        if best:
            moves.append((t, end, x, y, best[1], best[2], best[3]))

print("board: %d tracks, %d vias, tol=%.3fmm" % (len(trk), len(vias), TOL), flush=True)
seen = set()
uniq = []
for t, end, x, y, tx, ty, how in moves:
    key = (t.m_Uuid.AsString(), end)
    if key in seen:
        continue
    seen.add(key)
    uniq.append((t, end, x, y, tx, ty, how))
for t, end, x, y, tx, ty, how in uniq:
    print("  %-6s %-10s (%.4f,%.4f)->(%.4f,%.4f) net=%s" % (
        end, how, x, y, tx, ty, t.GetNetname()))
print("[TOTAL] %d endpoints to snap" % len(uniq))

if APPLY and uniq:
    stamp = time.strftime("%Y%m%d.%H%M%S")
    bak = "%s.bak-pre-snap.%s" % (BOARD, stamp)
    shutil.copy2(BOARD, bak)
    for t, end, x, y, tx, ty, how in uniq:
        if end == "start":
            t.SetStart(v2(tx, ty))
        else:
            t.SetEnd(v2(tx, ty))
    pcbnew.SaveBoard(BOARD, board)
    print("backup -> %s" % os.path.basename(bak))
    print("saved: %d endpoints snapped" % len(uniq))
