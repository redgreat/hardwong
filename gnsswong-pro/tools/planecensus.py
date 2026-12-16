# planecensus.py - plane island census for +3V3/GND - read-only analysis
import sys, json
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew
BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"

def pk(p): return (round(p.x/1e6,2),round(p.y/1e6,2))

board = pcbnew.LoadBoard(BOARD)
conn = board.GetConnectivity()
for net in ("+3V3","GND"):
    pads=[]
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname()==net: pads.append(p)
    # cluster pads by connectivity island
    seen=set(); islands=[]
    for p in pads:
        k=pk(p.GetPosition())
        if k in seen: continue
        items = conn.GetConnectedItems(p)
        members=[pk(it.GetPosition()) for it in items if type(it).__name__=="PAD"]
        for m in members: seen.add(m)
        islands.append(len(set(members)) if members else 1)
    islands.sort(reverse=True)
    print("%s: %d islands, pad distribution %s" % (net,len(islands),str(islands[:12])), flush=True)
print("CENSUS DONE", flush=True)
