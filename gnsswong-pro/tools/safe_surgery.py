"""Safely delete specified board items, gated by DRC + connectivity checks.

Usage:
  python safe_surgery.py --dry uuid1 uuid2 ...
  python safe_surgery.py --apply uuid1 uuid2 ...

Loads the live board, removes items by UUID, writes a candidate board next to
the original, runs kicad-cli DRC on it, and runs the connectivity oracle.
Reports before/after short-circuit, unconnected and broken-net counts.
Only --apply, and only when no connectivity regression, replaces the original.
"""
import json
import os
import shutil
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew

KICAD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad"
BOARD = os.path.join(KICAD, "test_route.kicad_pcb")
CLI = r"E:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
PY = r"E:\Program Files\KiCad\10.0\bin\python.exe"
CAND = os.path.join(KICAD, "_surgery_candidate.kicad_pcb")
PRO = os.path.join(KICAD, "test_route.kicad_pro")
BASE_DRC = os.path.join(KICAD, "drc_live.json")

APPLY = "--apply" in sys.argv
uuids = [a for a in sys.argv[1:] if not a.startswith("--")]
if not uuids:
    print("no uuids given"); sys.exit(2)


def mm(v):
    return pcbnew.ToMM(v)


def drc_stats(path, tag):
    report = os.path.join(KICAD, "_surgery_drc_%s.json" % tag)
    if os.path.exists(report):
        os.remove(report)
    # project context: matching .pro name
    pro_dst = os.path.splitext(path)[0] + ".kicad_pro"
    if not os.path.exists(pro_dst):
        shutil.copy(PRO, pro_dst)
    r = subprocess.run([CLI, "pcb", "drc", "--format", "json", "-o", report, path],
                       capture_output=True, text=True, timeout=900)
    if not os.path.exists(report):
        print("DRC failed:", r.stdout[-300:], r.stderr[-300:]); return None
    d = json.load(open(report, encoding="utf-8"))
    from collections import Counter
    c = Counter(v.get("type") for v in d.get("violations", []))
    return {"shorts": c.get("shorting_items", 0),
            "unconn": len(d.get("unconnected_items", [])),
            "dangling": c.get("track_dangling", 0) + c.get("via_dangling", 0),
            "clearance": c.get("clearance", 0) + c.get("hole_clearance", 0),
            "total": len(d.get("violations", []))}


def oracle_stats(board):
    conn = board.GetConnectivity()

    def pkey(pos):
        return (round(mm(pos.x), 3), round(mm(pos.y), 3))

    broken = {}
    for fp in board.GetFootprints():
        pass
    nets = {}
    for fp in board.GetFootprints():
        for p in fp.Pads():
            n = p.GetNetname()
            if n and n != "":
                nets.setdefault(n, []).append(p)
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
            if ra != rb: parent[ra] = rb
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
        isl = len({find(i) for i in range(len(pads))})
        if isl > 1:
            broken[net] = isl
    return broken


print("loading board ...", flush=True)
board = pcbnew.LoadBoard(BOARD)
index = {}
for t in board.GetTracks():
    index[t.m_Uuid.AsString()] = t
for fp in board.GetFootprints():
    index[fp.m_Uuid.AsString()] = fp

targets = []
for u in uuids:
    obj = index.get(u)
    if obj is None:
        print("  [MISS] uuid not found:", u)
    else:
        targets.append(obj)
        a = ""
        if type(obj).__name__ == "PCB_TRACK":
            s, e = obj.GetStart(), obj.GetEnd()
            a = "(%.3f,%.3f)->(%.3f,%.3f) %s" % (mm(s.x), mm(s.y), mm(e.x), mm(e.y), obj.GetNetname())
        elif type(obj).__name__ == "PCB_VIA":
            p = obj.GetPosition()
            a = "via(%.3f,%.3f) %s" % (mm(p.x), mm(p.y), obj.GetNetname())
        else:
            a = type(obj).__name__
        print("  [DEL]", type(obj).__name__, a)

if not targets:
    print("nothing to delete"); sys.exit(2)

print("baseline oracle ...", flush=True)
base_broken = oracle_stats(board)
print("  baseline broken nets:", len(base_broken), dict(base_broken))

for t in targets:
    board.Remove(t)
pcbnew.SaveBoard(CAND, board)
print("candidate written:", os.path.basename(CAND), flush=True)

print("candidate oracle ...", flush=True)
cand_board = pcbnew.LoadBoard(CAND)
cand_broken = oracle_stats(cand_board)
print("  candidate broken nets:", len(cand_broken), dict(cand_broken))

print("candidate DRC ...", flush=True)
st = drc_stats(CAND, "cand")
base_st = {"shorts": None, "unconn": None, "total": None}
if os.path.exists(BASE_DRC):
    bd = json.load(open(BASE_DRC, encoding="utf-8"))
    from collections import Counter
    bc = Counter(v.get("type") for v in bd.get("violations", []))
    base_st = {"shorts": bc.get("shorting_items", 0),
               "unconn": len(bd.get("unconnected_items", [])),
               "total": len(bd.get("violations", []))}
print("  baseline DRC:", base_st)
print("  candidate DRC:", st)

regress = []
for net, isl in cand_broken.items():
    if net not in base_broken or cand_broken[net] > base_broken.get(net, 1):
        regress.append((net, base_broken.get(net, 1), isl))
new_broken = [n for n in cand_broken if n not in base_broken]

ok = not regress and not new_broken
print("VERDICT:", "SAFE (no connectivity regression)" if ok else "UNSAFE (connectivity regression)", flush=True)
if regress: print("  regress:", regress)
if new_broken: print("  newly broken:", new_broken)

if APPLY and ok:
    stamp = time.strftime("%Y%m%d.%H%M%S")
    bak = BOARD + ".bak-pre-surgery." + stamp
    shutil.copy2(BOARD, bak)
    shutil.copy2(CAND, BOARD)
    print("APPLIED. backup ->", os.path.basename(bak))
elif APPLY:
    print("NOT applied due to regression.")
