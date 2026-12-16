# final_integrate.py - post-batch: inject -> DRC -> analyze -> report
import sys, json, subprocess, shutil, os, collections, re
sys.path.insert(0, r"C:\Users\wangcw\AppData\Local\Temp")
sys.stdout.reconfigure(encoding="utf-8")
PCB = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
TMP = r"C:\Users\wangcw\AppData\Local\Temp"
KCLI = r"E:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
DRC = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.drc.json"

def wait_valid_json(path, tries=10):
    import time
    for _ in range(tries):
        try:
            if os.path.getsize(path) > 1000:
                json.load(open(path, encoding="utf-8"))
                return True
        except Exception:
            pass
        time.sleep(2)
    return False

if __name__ == "__main__":
    from inject_routed import inject_signals
    shutil.copy(PCB, PCB + ".bak-pre-final2")
    print("[1/3] inject batch copper", flush=True)
    inject_signals(PCB, os.path.join(TMP, "routed_signals.json"))
    print("[2/3] refill+DRC", flush=True)
    if os.path.exists(DRC): os.remove(DRC)
    subprocess.run([KCLI, "pcb", "drc", "--format", "json", "--refill-zones", "-o", DRC, PCB],
                   capture_output=True, timeout=900)
    if not wait_valid_json(DRC):
        print("DRC output invalid - retry needed", flush=True); sys.exit(1)
    print("[3/3] analyze", flush=True)
    d = json.load(open(DRC, encoding="utf-8"))
    byt = collections.Counter(v["type"] for v in d["violations"])
    sev = collections.Counter(v["severity"] for v in d["violations"])
    print("violations:", len(d["violations"]), dict(sev))
    print("types:", dict(byt.most_common()))
    print("unconnected:", len(d["unconnected_items"]))
    # stub usage analysis
    fo = json.load(open(os.path.join(TMP, "fanout_signals.json")))
    foxy = {(round(v["x"],2), round(v["y"],2)) for v in fo["vias"]}
    dang = set()
    for v in d["violations"]:
        if v["type"] == "via_dangling":
            for it in v["items"]:
                dang.add((round(it["pos"]["x"],2), round(it["pos"]["y"],2)))
    print(f"stub usage: {len(foxy - dang)}/{len(foxy)} connected, {len(foxy & dang)} still dangling")
    # top remaining unconnected nets
    nets = collections.Counter()
    for it in d["unconnected_items"]:
        for ii in it["items"]:
            m = re.search(r"\[([^\]]+)\]", ii["description"])
            if m: nets[m.group(1)] += 1
    print("top unconnected:", dict(nets.most_common(8)))
