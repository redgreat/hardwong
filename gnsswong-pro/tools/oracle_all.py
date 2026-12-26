# oracle_all.py - full board connectivity island scan
import sys
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew

BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
board = pcbnew.LoadBoard(BOARD)
conn = board.GetConnectivity()


def mm(v):
    return pcbnew.ToMM(v)


def pkey(pos):
    return (round(mm(pos.x), 3), round(mm(pos.y), 3))


def pad_ref(p):
    parent = p.GetParent()
    # KiCad 10: pad parent may be FOOTPRINT or BOARD_ITEM_CONTAINER
    ref = "?"
    try:
        ref = parent.GetReference()
    except Exception:
        try:
            fp = p.GetParentFootprint()
            if fp:
                ref = fp.GetReference()
        except Exception:
            pass
    return "%s-%s" % (ref, p.GetPadName())


def islands(net):
    pads = []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname() == net:
                pads.append(p)
    if len(pads) < 2:
        return (len(pads), 1, [], [])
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
    isl = {}
    for i in range(len(pads)):
        isl.setdefault(find(i), []).append(i)
    details = []
    for members in isl.values():
        details.append([(pad_ref(pads[i]), pp[i]) for i in members])
    sizes = sorted([len(v) for v in isl.values()], reverse=True)
    return (len(pads), len(isl), sizes, details)


nets = set()
for fp in board.GetFootprints():
    for p in fp.Pads():
        n = p.GetNetname()
        if n:
            nets.add(n)

broken = []
connected = 0
for net in sorted(nets):
    np_, ni, sizes, details = islands(net)
    if np_ < 2:
        continue
    if ni > 1:
        broken.append((net, ni, np_, sizes, details))
    else:
        connected += 1

print("TOTAL nets with>=2 pads:", connected + len(broken))
print("CONNECTED:", connected)
print("BROKEN:", len(broken))
for net, ni, np_, sizes, details in broken:
    print(" ", net, "islands=%d pads=%d sizes=%s" % (ni, np_, sizes))
    for di, d in enumerate(details):
        print("    isl%d: %s" % (di, ", ".join("%s%s" % (r, p) for r, p in d[:10])))

print("---FOCUS---")
focus = [
    "/BAT_PACK", "/CHG_BTST2", "/CHG_SDRV", "/CHG_PROG", "/CHG_BATP",
    "/KEY_UP", "/FUEL_ALRT_N", "/WATER_ADC", "/SWCLK", "/SYS_RAW",
    "/IMU_SCK", "/BARO_INT", "/KEY_OK", "+3V3", "GND", "/CHG_ILIM",
    "/LTE_REG_EN", "/IMU_INT1",
]
for net in focus:
    np_, ni, sizes, details = islands(net)
    status = "OK" if ni <= 1 else "BROKEN"
    print("%s %s pads=%d islands=%d sizes=%s" % (status, net, np_, ni, sizes))
