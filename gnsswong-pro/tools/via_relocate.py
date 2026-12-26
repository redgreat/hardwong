"""Relocate a via to a nearby barrel-clear position to resolve shorts,
then re-attach the original F.Cu/B.Cu connection with short same-net stubs.

For plane nets (GND/+3V3) the via joins surface copper to a filled plane, so a
candidate only needs: barrel clear on all layers AND inside the net's plane.
For signal nets the via joins surface tracks; we extend the two nearest same-net
surface track endpoints to the new position.

Every candidate is verified by a full DRC + connectivity-oracle gate on a
candidate board; only SAFE candidates are applied (with backup).

Usage:
  python via_relocate.py <uuid> [--rmax 1.5] [--apply]
"""
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew
from exactcheck import ExactCopper

KICAD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad"
BOARD = os.path.join(KICAD, "test_route.kicad_pcb")
MODEL = os.path.join(tempfile.gettempdir(), "exactcopper.json")
CAND = os.path.join(KICAD, "_relocate_cand.kicad_pcb")
CLI = r"E:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
PY = r"E:\Program Files\KiCad\10.0\bin\python.exe"
PRO = os.path.join(KICAD, "test_route.kicad_pro")
BASE_DRC = os.path.join(KICAD, "drc_live2.json")
DRU = os.path.join(KICAD, "test_route.kicad_dru")

LAYERMAP = {"F.Cu": pcbnew.F_Cu, "In1.Cu": pcbnew.In1_Cu, "In2.Cu": pcbnew.In2_Cu,
            "In3.Cu": pcbnew.In3_Cu, "In4.Cu": pcbnew.In4_Cu, "B.Cu": pcbnew.B_Cu}
PLANES = {"GND": ["In1.Cu", "In4.Cu"], "+3V3": ["In2.Cu"], "/SYS_RAW": ["In3.Cu"]}

uuid = sys.argv[1]
RMAX = 1.5
if "--rmax" in sys.argv:
    RMAX = float(sys.argv[sys.argv.index("--rmax") + 1])
APPLY = "--apply" in sys.argv


def mm(v):
    return pcbnew.ToMM(v)


def v2(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))


board = pcbnew.LoadBoard(BOARD)
index = {t.m_Uuid.AsString(): t for t in board.GetTracks()}
via = index.get(uuid)
if via is None or type(via).__name__ != "PCB_VIA":
    print("via not found:", uuid); sys.exit(2)
net = via.GetNetname()
p = via.GetPosition()
x0, y0 = mm(p.x), mm(p.y)
dia = mm(via.GetWidth(pcbnew.F_Cu))
drill = mm(via.GetDrillValue())
print("VIA %s net=%s at (%.3f,%.3f) dia=%.2f drill=%.2f" % (uuid[:8], net, x0, y0, dia, drill), flush=True)

# plane fill index
planepoly = {}
for z in board.Zones():
    zn = z.GetNetname()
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
        planepoly.setdefault((zn, lname), []).append(polys)


def inside_plane(netname, layer, x, y, r):
    polys = planepoly.get((netname, layer), [])
    if not polys:
        return False
    probes = [(x, y)] + [(x + r * math.cos(a), y + r * math.sin(a))
                         for a in [i * math.pi / 4 for i in range(8)]]
    for ps in polys:
        if all(ps.Contains(v2(px, py)) for px, py in probes):
            return True
    return False


# nearest same-net surface track endpoint on each of F.Cu / B.Cu (to re-attach)
def nearest_endpoint(layer_id, x, y, netcode, maxd=1.6):
    best = None
    for t in board.GetTracks():
        if type(t).__name__ != "PCB_TRACK" or t.GetLayer() != layer_id:
            continue
        if t.GetNetCode() != netcode:
            continue
        for pt in (t.GetStart(), t.GetEnd()):
            px, py = mm(pt.x), mm(pt.y)
            d = math.hypot(px - x, py - y)
            if d <= maxd and (best is None or d < best[0]):
                best = (d, px, py)
    return best


netcode = via.GetNetCode()
f_end = nearest_endpoint(pcbnew.F_Cu, x0, y0, netcode)
b_end = nearest_endpoint(pcbnew.B_Cu, x0, y0, netcode)
print("  F endpoint:", f_end, " B endpoint:", b_end, flush=True)

ec = ExactCopper(MODEL)
target_planes = PLANES.get(net, [])


def spiral(step=0.125, rmax=RMAX):
    yield (0.0, 0.0)
    r = step
    while r <= rmax + 1e-9:
        n = max(8, int(2 * math.pi * r / step))
        for i in range(n):
            a = 2 * math.pi * i / n
            yield (r * math.cos(a), r * math.sin(a))
        r += step


# collect candidate positions (fast: only check_via + plane test, no connectivity)
cands = []
for dx, dy in spiral():
    x, y = round(x0 + dx, 3), round(y0 + dy, 3)
    if abs(dx) < 1e-9 and abs(dy) < 1e-9:
        continue
    if ec.check_via(x, y, net, via_size=dia, clearance=0.13):
        continue
    if target_planes and not any(inside_plane(net, lay, x, y, dia / 2) for lay in target_planes):
        continue
    # re-attach tracks must be clear too (only for signal nets with surface endpoints;
    # plane nets connect via copper pour + filled plane, no stub needed)
    if not target_planes:
        stub_ok = True
        for ep, lid, lname in ((f_end, pcbnew.F_Cu, "F.Cu"), (b_end, pcbnew.B_Cu, "B.Cu")):
            if ep:
                vv = ec.check_track(ep[1], ep[2], x, y, lname, 0.2, net, clearance=0.13, skip_zones=True)
                if vv:
                    stub_ok = False
                    break
        if not stub_ok:
            continue
    cands.append((math.hypot(dx, dy), x, y))
    if len(cands) >= 3:
        break
cands.sort()
print("candidates:", [(round(d, 3), x, y) for d, x, y in cands], flush=True)
if not cands:
    print("NO CANDIDATE - cannot relocate safely"); sys.exit(3)


def oracle_broken(board_obj):
    conn = board_obj.GetConnectivity()
    def pk(pos):
        return (round(mm(pos.x), 3), round(mm(pos.y), 3))
    nets = {}
    for fp in board_obj.GetFootprints():
        for pad in fp.Pads():
            n = pad.GetNetname()
            if n:
                nets.setdefault(n, []).append(pad)
    broken = {}
    for nm, pads in nets.items():
        if len(pads) < 2:
            continue
        par = list(range(len(pads)))
        def find(a):
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a
        pp = [pk(q.GetPosition()) for q in pads]
        for i in range(len(pads)):
            hits = set()
            try:
                for it in conn.GetConnectedItems(pads[i]):
                    hits.add(pk(it.GetPosition()))
            except Exception:
                pass
            for j in range(i + 1, len(pads)):
                if pp[j] in hits:
                    ra, rb = find(i), find(j)
                    if ra != rb:
                        par[ra] = rb
        ni = len({find(i) for i in range(len(pads))})
        if ni > 1:
            broken[nm] = ni
    return broken


def drc_short_count(path, tag):
    rep = os.path.join(KICAD, "_reloc_drc_%s.json" % tag)
    if os.path.exists(rep):
        os.remove(rep)
    pro_dst = os.path.splitext(path)[0] + ".kicad_pro"
    if not os.path.exists(pro_dst):
        shutil.copy(PRO, pro_dst)
    dru_dst = os.path.splitext(path)[0] + ".kicad_dru"
    if os.path.exists(DRU) and not os.path.exists(dru_dst):
        shutil.copy(DRU, dru_dst)
    subprocess.run([CLI, "pcb", "drc", "--format", "json", "-o", rep, path],
                   capture_output=True, text=True, timeout=900)
    if not os.path.exists(rep):
        return None
    d = json.load(open(rep, encoding="utf-8"))
    from collections import Counter
    c = Counter(v.get("type") for v in d["violations"])
    return {"shorts": c.get("shorting_items", 0),
            "total": len(d["violations"]),
            "unconn": len(d.get("unconnected_items", []))}


base_broken = oracle_broken(board)
bd = json.load(open(BASE_DRC, encoding="utf-8"))
from collections import Counter
bc = Counter(v.get("type") for v in bd["violations"])
base_shorts = bc.get("shorting_items", 0)
print("baseline: broken=%d shorts=%d" % (len(base_broken), base_shorts), flush=True)

best = None
for d, nx, ny in cands:
    cb = pcbnew.LoadBoard(BOARD)
    cidx = {t.m_Uuid.AsString(): t for t in cb.GetTracks()}
    cv = cidx[uuid]
    ni = cb.GetNetInfo().GetNetItem(cv.GetNetCode())
    # move via
    cv.SetPosition(v2(nx, ny))
    # re-attach surface stubs from original endpoints to new via
    for ep, lid in ((f_end, pcbnew.F_Cu), (b_end, pcbnew.B_Cu)):
        if ep and math.hypot(ep[1] - nx, ep[2] - ny) > 0.02:
            t = pcbnew.PCB_TRACK(cb)
            t.SetStart(v2(ep[1], ep[2]))
            t.SetEnd(v2(nx, ny))
            t.SetWidth(pcbnew.FromMM(0.2))
            t.SetLayer(lid)
            t.SetNet(ni)
            cb.Add(t)
    pcbnew.SaveBoard(CAND, cb)
    cb2 = pcbnew.LoadBoard(CAND)
    cur_broken = oracle_broken(cb2)
    regress = [n for n in cur_broken if n not in base_broken or cur_broken[n] > base_broken.get(n, 1)]
    if regress:
        print("  cand(%.3f,%.3f) d=%.3f -> oracle REGRESS %s (skip DRC)" % (nx, ny, d, regress), flush=True)
        continue
    # oracle clean -> now the expensive DRC gate
    st = drc_short_count(CAND, "try")
    short_ok = st is not None and st["shorts"] < base_shorts
    print("  cand(%.3f,%.3f) d=%.3f -> shorts=%s broken=%d %s" % (
        nx, ny, d, st["shorts"] if st else "?", len(cur_broken),
        "OK" if short_ok else "no"), flush=True)
    if short_ok:
        best = (d, nx, ny, st)
        break

if not best:
    print("NO SAFE RELOCATION after gate tests"); sys.exit(4)

d, nx, ny, st = best
print("BEST: relocate to (%.3f,%.3f), shorts %d->%d" % (nx, ny, base_shorts, st["shorts"]), flush=True)
if APPLY:
    stamp = time.strftime("%Y%m%d.%H%M%S")
    bak = BOARD + ".bak-pre-reloc." + stamp
    shutil.copy2(BOARD, bak)
    shutil.copy2(CAND, BOARD)
    print("APPLIED. backup ->", os.path.basename(bak), flush=True)
