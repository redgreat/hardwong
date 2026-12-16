# ripsub.py - subprocess rip worker: single-pass collect then batch-remove (swig-safe)
import sys, json
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew
from boardedit import mm
BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
man = json.load(open(sys.argv[1], encoding="utf-8"))
board = pcbnew.LoadBoard(BOARD)
# build match keys
tkeys=set(); vkeys=set()
for z in man:
    it = z["item"]
    if z["kind"]=="track":
        a=(round(it["x1"],2),round(it["y1"],2)); b=(round(it["x2"],2),round(it["y2"],2))
        tkeys.add((it["net"],it["layer"],tuple(sorted([a,b]))))
    else:
        vkeys.add((it["net"],round(it["x"],2),round(it["y"],2)))
# single pass collect
victims=[]
for t in list(board.GetTracks()):
    tn = type(t).__name__
    if tn=="PCB_TRACK":
        a=(round(mm(t.GetStart().x),2),round(mm(t.GetStart().y),2))
        b=(round(mm(t.GetEnd().x),2),round(mm(t.GetEnd().y),2))
        k=(t.GetNetname(),t.GetLayerName(),tuple(sorted([a,b])))
        if k in tkeys: victims.append(t)
    elif tn=="PCB_VIA":
        k=(t.GetNetname(),round(mm(t.GetPosition().x),2),round(mm(t.GetPosition().y),2))
        if k in vkeys: victims.append(t)
for t in victims:
    board.Remove(t)
board.Save(BOARD) if hasattr(board,"Save") else pcbnew.SaveBoard(BOARD,board)
print("ripped %d" % len(victims), flush=True)
