"""Shrink via drills to clear hole-clearance / hole-to-hole violations.

Keeps the via pad diameter (so copper clearance and routing are untouched) and
only reduces the drill, which is what the hole rules measure. Anything the
project already accepts (>=0.2mm drill) is left alone.

  python via_slim.py <drc.json> [--min-drill 0.2] [--apply]
"""
import json
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew

BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
DRC = sys.argv[1]
APPLY = "--apply" in sys.argv
MINDRILL = 0.2
if "--min-drill" in sys.argv:
    MINDRILL = float(sys.argv[sys.argv.index("--min-drill") + 1])

board = pcbnew.LoadBoard(BOARD)


def mm(v):
    return pcbnew.ToMM(v)


vias = {t.m_Uuid.AsString(): t for t in board.GetTracks() if type(t).__name__ == "PCB_VIA"}
report = json.load(open(DRC, encoding="utf-8"))

hit = {}
for v in report["violations"]:
    if v["type"] not in ("hole_clearance", "hole_to_hole"):
        continue
    for it in v.get("items", []):
        uuid = it.get("uuid")
        if uuid in vias:
            hit.setdefault(uuid, set()).add(v["type"])

plan = []
for uuid, kinds in hit.items():
    v = vias[uuid]
    drill = mm(v.GetDrillValue())
    if drill <= MINDRILL + 1e-9:
        continue
    try:
        dia = mm(v.GetWidth(pcbnew.F_Cu))
    except Exception:
        dia = 0.0
    plan.append((uuid, v, drill, dia, ",".join(sorted(kinds))))

plan.sort(key=lambda p: -p[2])
print("vias in hole violations: %d, shrinkable: %d" % (len(hit), len(plan)))
by_drill = {}
for _, _, drill, dia, _k in plan:
    by_drill[(round(drill, 2), round(dia, 2))] = by_drill.get((round(drill, 2), round(dia, 2)), 0) + 1
for k, n in sorted(by_drill.items(), reverse=True):
    print("  drill=%.2f dia=%.2f : %d vias" % (k[0], k[1], n))
print("plan: set drill %.2fmm, keep pad diameter" % MINDRILL)

if APPLY and plan:
    stamp = time.strftime("%Y%m%d.%H%M%S")
    bak = "%s.bak-pre-viaslim.%s" % (BOARD, stamp)
    shutil.copy2(BOARD, bak)
    print("backup -> %s" % os.path.basename(bak))
    n = 0
    for uuid, v, drill, dia, _k in plan:
        v.SetDrill(pcbnew.FromMM(MINDRILL))
        n += 1
    pcbnew.SaveBoard(BOARD, board)
    print("saved: %d vias re-drilled to %.2fmm" % (n, MINDRILL))
