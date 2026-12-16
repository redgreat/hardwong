# drccompare4.py - run project-context DRC on two boards and compare violation categories
import sys, json, subprocess, os, shutil
sys.stdout.reconfigure(encoding="utf-8")
TMP = r"C:\Users\wangcw\AppData\Local\Temp"
CLI = r"E:\Program Files\KiCad\10.0\bin\kicad-cli.exe"

def run_drc(boardpath, tag):
    # needs project context: copy .pro alongside
    d = os.path.dirname(boardpath)
    base = os.path.splitext(os.path.basename(boardpath))[0]
    prosrc = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pro"
    prodst = os.path.join(d, base + ".kicad_pro")
    if not os.path.exists(prodst):
        shutil.copy(prosrc, prodst)
    rep = os.path.join(TMP, "drc_" + tag + ".json")
    if os.path.exists(rep): os.remove(rep)
    r = subprocess.run([CLI, "pcb", "drc", "--format", "json", "--output", rep,
                        "--severity-all", boardpath],
                       capture_output=True, text=True, timeout=1200)
    if not os.path.exists(rep):
        print(tag+": DRC failed - "+r.stdout[-200:]+r.stderr[-200:], flush=True)
        return None
    return json.load(open(rep))

def summarize(rep):
    cats={}
    sev={"error":0,"warning":0}
    unconnected = 0
    shorts = 0
    for v in rep.get("violations",[]):
        t = v.get("type","?")
        cats[t]=cats.get(t,0)+1
        s = v.get("severity","?")
        if s in sev: sev[s]+=1
        if t=="unconnected_items": unconnected+=1
        if t=="shorting_items": shorts+=1
    return {"cats":cats,"sev":sev,"unconnected":unconnected,"shorts":shorts}

if __name__=="__main__":
    boards = {
        "master": r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb",
        "eval4": TMP+r"\eval4_work.kicad_pcb",
    }
    out={}
    for tag,bp in boards.items():
        if not os.path.exists(bp): print(tag+": missing", flush=True); continue
        rep = run_drc(bp, tag)
        if rep:
            s = summarize(rep)
            out[tag]=s
            print(tag+": "+json.dumps({k:v for k,v in s.items() if k!="cats"}), flush=True)
            print("  cats: "+json.dumps(s["cats"],ensure_ascii=False), flush=True)
    json.dump(out, open(TMP+r"\drccompare4.json","w"), indent=1)
    print("DRCCOMPARE DONE", flush=True)
