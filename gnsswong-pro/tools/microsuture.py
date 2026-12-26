# microsuture.py - inject verified short stitches for near-miss residual nets
import sys, json, math, shutil, time
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew
from boardedit import BoardEdit
from exactcheck import ExactCopper

BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
MODEL = r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json"
PY = r"E:\Program Files\KiCad\10.0\bin\python.exe"
TOOLS = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools"


def mm(v):
    return pcbnew.ToMM(v)


def pkey(pos):
    return (round(mm(pos.x), 3), round(mm(pos.y), 3))


def island_count(board, net):
    conn = board.GetConnectivity()
    pads = []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname() == net:
                pads.append(p)
    if len(pads) < 2:
        return 1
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
        for it in conn.GetConnectedItems(pads[i]):
            if type(it).__name__ == "PAD":
                hits.add(pkey(it.GetPosition()))
        for j in range(i + 1, len(pads)):
            if pp[j] in hits:
                union(i, j)
    return len({find(i) for i in range(len(pads))})


def main():
    ts = time.strftime("%H%M%S")
    shutil.copy(BOARD, BOARD + ".bak-pre-microsuture." + ts)
    print("backup .bak-pre-microsuture." + ts, flush=True)

    ec = ExactCopper(MODEL)
    # verified clear short tracks (clr 0.13)
    tracks = [
        ("/CHG_SDRV", 25.36, 26.10, 25.88, 26.50, "B.Cu", 0.12),
        ("/LTE_REG_EN", 58.67, 29.50, 58.25, 29.00, "B.Cu", 0.12),
        ("/SWCLK", 38.00, 43.81, 38.62, 43.38, "B.Cu", 0.12),
        ("/BAT_PACK", 25.40, 25.30, 25.40, 25.70, "B.Cu", 0.20),
    ]
    # CHG_PROG: pad B.Cu near existing via/In2 stub — add VIP at pad center (0.3/0.2 clear)
    vias = [
        ("/CHG_PROG", 25.40, 24.50, 0.30, 0.20),
    ]

    be = BoardEdit(BOARD)
    before = {}
    nets = sorted(set([t[0] for t in tracks] + [v[0] for v in vias]))
    for net in nets:
        before[net] = island_count(be.board, net)

    for net, x1, y1, x2, y2, lay, w in tracks:
        hits = ec.check_track(x1, y1, x2, y2, lay, w, net, clearance=0.13)
        bad = [q for q in hits if q[0] != "zone" and q[1] != net]
        if bad:
            print("SKIP track %s bad=%s" % (net, bad[:2]), flush=True)
            continue
        t = be.add_track(x1, y1, x2, y2, lay, net, w=w)
        t.SetLocked(True)
        print("ADD track %s %.2f,%.2f->%.2f,%.2f %s" % (net, x1, y1, x2, y2, lay), flush=True)

    for net, x, y, size, drill in vias:
        hits = ec.check_via(x, y, net, via_size=size, clearance=0.13)
        bad = [q for q in hits if q[0] != "zone" and q[1] != net]
        if bad:
            print("SKIP via %s bad=%s" % (net, bad[:2]), flush=True)
            continue
        be.add_via(x, y, net, size=size, drill=drill, lock=True)
        print("ADD via %s @%.2f,%.2f size%.2f" % (net, x, y, size), flush=True)

    be.save()

    board = pcbnew.LoadBoard(BOARD)
    print("ORACLE after microsuture:", flush=True)
    for net in nets:
        after = island_count(board, net)
        print("  %s %d -> %d islands %s" % (net, before[net], after, "OK" if after <= 1 else "STILL"), flush=True)


if __name__ == "__main__":
    main()
