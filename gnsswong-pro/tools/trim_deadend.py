"""Trim a dead-end copper branch and prove the net stays connected.

Deletes tracks of <net> whose endpoint lies within <radius> of <x>,<y>, then
recomputes the island count for that net. If the net loses connectivity the
deletion is rolled back.

  python trim_deadend.py <net> <x> <y> <radius> [--apply]
"""
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew

BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
net = sys.argv[1]
TX, TY, R = float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
APPLY = "--apply" in sys.argv


def mm(v):
    return pcbnew.ToMM(v)


def islands(board, want):
    pads = [p for fp in board.GetFootprints() for p in fp.Pads() if p.GetNetname() == want]
    if len(pads) < 2:
        return 0
    conn = board.GetConnectivity()

    def key(p):
        pos = p.GetPosition()
        return (round(mm(pos.x), 3), round(mm(pos.y), 3))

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

    keys = [key(p) for p in pads]
    for i in range(len(pads)):
        hits = set()
        for it in conn.GetConnectedItems(pads[i]):
            if type(it).__name__ == "PAD":
                hits.add(key(it))
        for j in range(i + 1, len(pads)):
            if keys[j] in hits:
                union(i, j)
    return len({find(i) for i in range(len(pads))})


board = pcbnew.LoadBoard(BOARD)
before = islands(board, net)
victims = []
for t in board.GetTracks():
    if t.GetNetname() != net or type(t).__name__ != "PCB_TRACK":
        continue
    a, b = t.GetStart(), t.GetEnd()
    for (ex, ey) in ((mm(a.x), mm(a.y)), (mm(b.x), mm(b.y))):
        if ((ex - TX) ** 2 + (ey - TY) ** 2) ** 0.5 <= R:
            victims.append(t)
            break

print("net=%s islands_before=%d  candidates=%d" % (net, before, len(victims)), flush=True)
for t in victims:
    a, b = t.GetStart(), t.GetEnd()
    print("   (%.3f,%.3f)->(%.3f,%.3f) w=%.2f" % (
        mm(a.x), mm(a.y), mm(b.x), mm(b.y), mm(t.GetWidth())))

if not APPLY:
    sys.exit(0)

stamp = time.strftime("%Y%m%d.%H%M%S")
bak = "%s.bak-pre-trim.%s" % (BOARD, stamp)
shutil.copy2(BOARD, bak)
for t in victims:
    board.Remove(t)
pcbnew.SaveBoard(BOARD, board)
# verify on a freshly loaded board: the edited one is not safe to re-query
after = islands(pcbnew.LoadBoard(BOARD), net)
if after > before:
    print("REJECTED: islands would go %d -> %d, rolling back" % (before, after), flush=True)
    shutil.copy2(bak, BOARD)
    sys.exit(1)
print("backup -> %s" % os.path.basename(bak))
print("trimmed %d tracks, islands %d -> %d" % (len(victims), before, after))
