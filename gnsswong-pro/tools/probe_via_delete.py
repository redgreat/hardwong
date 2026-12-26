"""Probe deleting each candidate via: does connectivity regress? Fast oracle only.

Usage: python probe_via_delete.py uuid1 uuid2 ...
Restores the board in memory after each probe; never writes the live board.
"""
import os
import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew

KICAD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad"
BOARD = os.path.join(KICAD, "test_route.kicad_pcb")
uuids = [a for a in sys.argv[1:] if not a.startswith("--")]


def mm(v):
    return pcbnew.ToMM(v)


def broken_nets(conn, footprints):
    def pkey(p):
        return (round(mm(p.x), 3), round(mm(p.y), 3))
    nets = {}
    for fp in footprints:
        for p in fp.Pads():
            n = p.GetNetname()
            if n:
                nets.setdefault(n, []).append(p)
    broken = {}
    for net, pads in nets.items():
        if len(pads) < 2:
            continue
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
        pp = [pkey(p.GetPosition()) for p in pads]
        for i in range(len(pads)):
            hits = set()
            try:
                for it in conn.GetConnectedItems(pads[i]):
                    hits.add(pkey(it.GetPosition()))
            except Exception:
                pass
            for j in range(i + 1, len(pads)):
                if pp[j] in hits:
                    union(i, j)
        n_isl = len({find(i) for i in range(len(pads))})
        if n_isl > 1:
            broken[net] = n_isl
    return broken


board = pcbnew.LoadBoard(BOARD)
conn = board.GetConnectivity()
fps = list(board.GetFootprints())
index = {t.m_Uuid.AsString(): t for t in board.GetTracks()}

base = broken_nets(conn, fps)
print("BASE broken:", len(base), dict(base), flush=True)

for u in uuids:
    obj = index.get(u)
    if obj is None or type(obj).__name__ != "PCB_VIA":
        print("  [SKIP] not a via:", u); continue
    net = obj.GetNetname()
    p = obj.GetPosition()
    xy = (round(mm(p.x), 3), round(mm(p.y), 3))
    board.Remove(obj)
    conn = board.GetConnectivity()
    cur = broken_nets(conn, fps)
    board.Add(obj)
    conn = board.GetConnectivity()
    regress = [(n, base.get(n, 1), cur[n]) for n in cur if n not in base or cur[n] > base.get(n, 1)]
    verdict = "SAFE" if not regress else "REGRESS"
    print("  [%s] %s via%s net=%s -> broken=%d regress=%s" % (
        verdict, u[:8], xy, net, len(cur), regress), flush=True)
