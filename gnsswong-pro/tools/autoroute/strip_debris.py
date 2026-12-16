# strip_debris.py - remove all dangling tracks/vias per DRC report (post-routing cleanup)
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")

def strip(pcb, drcpath, dry=True):
    d = json.load(open(drcpath, encoding="utf-8"))
    # collect endpoints of dangling tracks and via positions
    trkpts = set()
    viapts = set()
    for v in d["violations"]:
        if v["type"] == "track_dangling":
            for it in v["items"]:
                trkpts.add((round(it["pos"]["x"],2), round(it["pos"]["y"],2)))
        elif v["type"] == "via_dangling":
            for it in v["items"]:
                viapts.add((round(it["pos"]["x"],2), round(it["pos"]["y"],2)))
    src = open(pcb, encoding="utf-8").read()
    # remove segments having ANY endpoint in the dangling set (iteratively they cascade; single pass here)
    pat = re.compile(r"\t\(segment\s*\n\t\t\(start ([\d.]+) ([\d.]+)\)\s*\n\t\t\(end ([\d.]+) ([\d.]+)\)\s*\n\t\t\(width ([\d.]+)\)\s*\n\t\t\(layer \"([^\"]+)\"\)\s*\n\t\t\(net \"([^\"]+)\"\)\s*\n\t\t\(uuid [^)]+\)\s*\n\t\)\s*\n")
    nv = ns = 0
    def repseg(m):
        nonlocal ns
        x1,y1,x2,y2 = round(float(m.group(1)),2), round(float(m.group(2)),2), round(float(m.group(3)),2), round(float(m.group(4)),2)
        if (x1,y1) in trkpts or (x2,y2) in trkpts:
            ns += 1
            return ""
        return m.group(0)
    out = pat.sub(repseg, src)
    patv = re.compile(r"\t\(via\s*\n\t\t\(at ([\d.]+) ([\d.]+)\)\s*\n(?:\t\t[^\n]*\n)*?\t\)\s*\n")
    def repvia(m):
        nonlocal nv
        x,y = round(float(m.group(1)),2), round(float(m.group(2)),2)
        if (x,y) in viapts:
            nv += 1
            return ""
        return m.group(0)
    out = patv.sub(repvia, out)
    print(f"dangling trk pts {len(trkpts)}, via pts {len(viapts)}; remove segs {ns} vias {nv}; balance {out.count('(')-out.count(')')}")
    if not dry:
        open(pcb, "w", encoding="utf-8").write(out)
        print("WRITTEN")
    return ns, nv

if __name__ == "__main__":
    strip(r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb",
          r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.drc.json", dry=True)
