# round3_fanout.py - fanout all still-unconnected pins on dense components, output fanout_signals.json
import sys, json, re, math
sys.path.insert(0, r"C:\Users\wangcw\AppData\Local\Temp")
sys.stdout.reconfigure(encoding="utf-8")
import gridrouter
from gridrouter import *

def parse_unconnected(drcpath):
    d = json.load(open(drcpath, encoding="utf-8"))
    netpads = {}
    for v in d["unconnected_items"]:
        for it in v["items"]:
            desc = it["description"]
            m = re.search(r"\[([^\]]+)\]", desc)
            if not m: continue
            n = m.group(1)
            mm = re.search(r"(?:[FB]\.Cu 上\s+)?(\S+?) 的(?:PTH )?焊盘\s+(\S+)", desc)
            if not mm: continue
            netpads.setdefault(n, {})
            netpads[n][(mm.group(1), mm.group(2))] = (it["pos"]["x"], it["pos"]["y"])
    return {n: sorted(ps.keys()) for n, ps in netpads.items()}

def main(pcbpath, drcpath, outjson):
    bd = Board(pcbpath)
    import sigfanout
    vm = build_full_vm(bd)
    occ = {L: a.copy() for L, a in bd.occ.items()}
    conn = parse_unconnected(drcpath)
    # group unconnected pins by component
    comppins = {}
    pinnet = {}
    for n, ps in conn.items():
        for rp in ps:
            comppins.setdefault(rp[0], set()).add(rp[1])
            pinnet[rp] = n
    allsegs, allvias, allfails = [], [], []
    DENSE = {"U16","U4","U3","U19","U5","U15","U8","U9","J3","J11","U1","U10","U18"}
    for comp in sorted(comppins):
        if comp not in DENSE:
            print(f"{comp}: skipped (not dense)", flush=True)
            continue
        pins = sorted(comppins[comp])
        def net_of(pd, _c=comp):
            return pinnet.get((_c, pd["name"]), pd["net"] or "?")
        segs, vias, fails = sigfanout.fanout_component(bd, occ, vm, comp, pins, net_of)
        allsegs.extend(segs); allvias.extend(vias)
        for f in fails: allfails.append((comp, f))
        print(f"{comp}: {len(vias)}/{len(pins)} fanned out" + (f"  fails: {fails}" if fails else ""), flush=True)
    json.dump({"segs": allsegs, "vias": allvias}, open(outjson, "w"))
    print(f"fanout total: {len(allsegs)} segs, {len(allvias)} vias, {len(allfails)} fails -> {outjson}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
