# evaldrive4.py - round4 SES evaluation pipeline: import->oracle compare->DRC compare->lock integrity
import sys, json, time, shutil, subprocess
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew

TMP = r"C:\Users\wangcw\AppData\Local\Temp"
KD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad"
PY = r"E:\Program Files\KiCad\10.0\bin\python.exe"
CLI = r"E:\Program Files\KiCad\10.0\bin\kicad-cli.exe"

def oracle_all(boardpath):
    """count broken nets across all nets using connectivity"""
    board = pcbnew.LoadBoard(boardpath)
    conn = board.GetConnectivity()
    def mm(v): return pcbnew.ToMM(v)
    def pkey(pos): return (round(mm(pos.x),3),round(mm(pos.y),3))
    netpads={}
    for fp in board.GetFootprints():
        for p in fp.Pads():
            netpads.setdefault(p.GetNetname(),[]).append(p)
    broken={}
    for net,pads in netpads.items():
        if len(pads)<2 or net=="": continue
        parent=list(range(len(pads)))
        def find(x):
            while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
            return x
        def union(a,b):
            ra,rb=find(a),find(b)
            if ra!=rb: parent[ra]=rb
        pp=[pkey(p.GetPosition()) for p in pads]
        for i in range(len(pads)):
            hits=set()
            for it in conn.GetConnectedItems(pads[i]):
                if type(it).__name__=="PAD": hits.add(pkey(it.GetPosition()))
            for j in range(i+1,len(pads)):
                if pp[j] in hits: union(i,j)
        nisl = len(set(find(i) for i in range(len(pads))))
        if nisl>1: broken[net]=nisl
    return broken

def evaluate(ses_path, tag):
    # import SES into copy of current board
    work = TMP+r"\eval4_work.kicad_pcb"
    shutil.copy(KD+r"\test_route.kicad_pcb", work)
    shutil.copy(KD+r"\test_route.kicad_pro", TMP+r"\eval4_work.kicad_pro")
    board = pcbnew.LoadBoard(work)
    n0 = pcbnew.ImportSpecctraSES(board, ses_path)
    print("SES imported, result:", n0, flush=True)
    pcbnew.SaveBoard(work, board)
    before = oracle_all(KD+r"\test_route.kicad_pcb")
    after = oracle_all(work)
    fixed = [n for n in before if n not in after]
    regressed = [n for n in after if n not in before]
    print("oracle before:", len(before), "after:", len(after), flush=True)
    print("fixed:", fixed, flush=True)
    print("REGRESSED:", regressed, flush=True)
    # lock integrity
    b2 = pcbnew.LoadBoard(work)
    nlocked = 0
    for t in b2.GetTracks():
        if t.IsLocked(): nlocked+=1
    print("locked pieces:", nlocked, flush=True)
    json.dump({"before":before,"after":after,"fixed":fixed,"regressed":regressed,"locked":nlocked},
              open(TMP+r"\eval4_result.json","w"), indent=1)
    print("EVAL4 DONE", flush=True)

if __name__=="__main__":
    import os
    ses = TMP+r"\tr4_out.ses"
    if os.path.exists(ses):
        evaluate(ses, "round4")
    else:
        print("no SES yet")
