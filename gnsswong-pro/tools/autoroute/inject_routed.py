# inject_routed.py - inject routed signals into a kicad pcb file
import sys, json, uuid
sys.stdout.reconfigure(encoding="utf-8")

def inject_signals(pcbpath, jsonpath):
    d = json.load(open(jsonpath))
    s = open(pcbpath, encoding="utf-8").read().rstrip()
    assert s.endswith(")")
    body = s[:-1]
    blocks = []
    for t in d["segs"]:
        blocks.append(f'\t(segment\n\t\t(start {t["x1"]} {t["y1"]})\n\t\t(end {t["x2"]} {t["y2"]})\n\t\t(width {t["width"]})\n\t\t(layer "{t["layer"]}")\n\t\t(net "{t["net"]}")\n\t\t(uuid "{uuid.uuid4()}")\n\t)')
    for v in d["vias"]:
        blocks.append(f'\t(via\n\t\t(at {v["x"]} {v["y"]})\n\t\t(size {v["diameter"]})\n\t\t(drill {v["drill"]})\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "{v["net"]}")\n\t\t(uuid "{uuid.uuid4()}")\n\t)')
    out = body + "\n" + "\n".join(blocks) + "\n)\n"
    assert out.count("(") == out.count(")"), "paren mismatch"
    open(pcbpath, "w", encoding="utf-8", newline="\n").write(out)
    print(f"injected {len(d['segs'])} segments + {len(d['vias'])} vias into {pcbpath.split(chr(92))[-1]}")

if __name__ == "__main__":
    inject_signals(sys.argv[1], sys.argv[2])
