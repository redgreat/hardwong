# round3.py - post-batch pipeline: inject round2 -> DRC -> fanout failed U16 pins -> report
import sys, json, re, math, uuid
sys.path.insert(0, r"C:\Users\wangcw\AppData\Local\Temp")
sys.stdout.reconfigure(encoding="utf-8")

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
            ref, pin = mm.group(1), mm.group(2)
            netpads.setdefault(n, {})
            netpads[n][(ref, pin)] = (it["pos"]["x"], it["pos"]["y"])
    return {n: sorted(ps.keys()) for n, ps in netpads.items()}

if __name__ == "__main__":
    conn = parse_unconnected(sys.argv[1] if len(sys.argv) > 1 else r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.drc.json")
    # group failing pins by component
    bycomp = {}
    for n, ps in conn.items():
        for rp in ps:
            bycomp.setdefault(rp[0], []).append((rp[1], n))
    for comp in sorted(bycomp, key=lambda k: -len(bycomp[k])):
        print(f"{comp}: {len(bycomp[comp])} unconnected pins")
