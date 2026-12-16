# round4_pipeline.py - orchestrate: inject round3 -> refill+DRC -> fanout dense -> inject -> refill+DRC
# usage: python round4_pipeline.py   (expects routed_signals.json fresh from batch)
import sys, json, subprocess, shutil, os, time
sys.path.insert(0, r"C:\Users\wangcw\AppData\Local\Temp")
sys.stdout.reconfigure(encoding="utf-8")

KICAD_CLI = r"E:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
PCB = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
DRC = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.drc.json"
TMP = r"C:\Users\wangcw\AppData\Local\Temp"

def drc_refill(tag):
    out = os.path.join(TMP, f"drc_{tag}.json")
    r = subprocess.run([KICAD_CLI, "pcb", "drc", "--format", "json", "--refill-zones",
                        "-o", out, PCB], capture_output=True, text=True, encoding="utf-8", errors="replace")
    shutil.copy(out, DRC)
    d = json.load(open(out, encoding="utf-8"))
    v = len(d.get("violations", []))
    u = d.get("unconnected_count")
    if u is None:
        u = sum(len(x.get("items", [])) for x in d.get("unconnected_items", []))
    print(f"[{tag}] violations: {v}  unconnected endpoints-ish: {u}", flush=True)
    return out

def inject(jsonpath):
    from inject_routed import inject_signals
    inject_signals(PCB, jsonpath)

if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else "inject3"
    if stage == "inject3":
        shutil.copy(PCB, PCB + ".bak-pre-r3inject")
        inject(os.path.join(TMP, "routed_signals.json"))
        drc_refill("after_r3")
    elif stage == "fanout":
        # run fanout for still-unconnected dense pins
        import round3_fanout
        round3_fanout.main(PCB, DRC, os.path.join(TMP, "fanout_signals.json"))
        shutil.copy(PCB, PCB + ".bak-pre-fanout")
        inject(os.path.join(TMP, "fanout_signals.json"))
        drc_refill("after_fanout")
    print("stage done:", stage)
