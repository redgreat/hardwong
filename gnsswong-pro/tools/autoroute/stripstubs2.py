import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
TMP = r"C:\Users\wangcw\AppData\Local\Temp"
PCB = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
drc = json.load(open(r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.drc.json", encoding="utf-8"))
fo = json.load(open(TMP + r"\fanout_signals.json"))
dang = set()
for v in drc["violations"]:
    if v["type"] == "via_dangling":
        for it in v["items"]:
            dang.add((round(it["pos"]["x"], 2), round(it["pos"]["y"], 2)))
deadvias = [v for v in fo["vias"] if (round(v["x"],2), round(v["y"],2)) in dang]
deadkeys = {(round(v["x"],3), round(v["y"],3)) for v in deadvias}
deadsegs = [t for t in fo["segs"] if (round(t["x2"],3), round(t["y2"],3)) in deadkeys or (round(t["x1"],3), round(t["y1"],3)) in deadkeys]

def alts(v):
    vs = {f"{v:.6f}".rstrip("0").rstrip("."), f"{v:.4f}".rstrip("0").rstrip("."), f"{v:.2f}".rstrip("0").rstrip("."), str(v)}
    return "|".join(re.escape(x) for x in vs if x)

s = open(PCB, encoding="utf-8").read()
nv = ns = 0
# remove any remaining dead vias (whitespace tolerant)
for v in deadvias:
    pat = re.compile(r'\n[ \t]*\(via\s+\(at\s+(?:' + alts(v["x"]) + r')\s+(?:' + alts(v["y"]) + r')\)\s[^()]*(?:\([^()]*\)[^()]*)*?\)', re.S)
    s, n = pat.subn("", s, count=1)
    nv += n
for t in deadsegs:
    pat = re.compile(r'\n[ \t]*\(segment\s+\(start\s+(?:' + alts(t["x1"]) + r')\s+(?:' + alts(t["y1"]) + r')\)\s+\(end\s+(?:' + alts(t["x2"]) + r')\s+(?:' + alts(t["y2"]) + r')\)\s[^()]*(?:\([^()]*\)[^()]*)*?\)', re.S)
    s, n = pat.subn("", s, count=1)
    ns += n
print("additional vias removed:", nv, "segs removed:", ns, "balance:", s.count("(") - s.count(")"))
open(PCB, "w", encoding="utf-8").write(s)
print("written")
