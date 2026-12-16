# freezenet.py - lock ALL copper of nets that are currently connected - monotone progress enforcement
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew
BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"

def pk(p): return (round(p.x/1e6,2),round(p.y/1e6,2))

def connected_nets(board):
    conn = board.GetConnectivity()
    nets={}
    for fp in board.GetFootprints():
        for p in fp.Pads():
            nets.setdefault(p.GetNetname(),[]).append(p)
    good=[]
    for net,pads in nets.items():
        if len(pads)<2 or not net: continue
        hits=set()
        for it in conn.GetConnectedItems(pads[0]):
            if type(it).__name__=="PAD": hits.add(pk(it.GetPosition()))
        if all(pk(p.GetPosition()) in hits for p in pads[1:]):
            good.append(net)
    return good

def main():
    board = pcbnew.LoadBoard(BOARD)
    good = set(connected_nets(board))
    n=0
    for t in board.GetTracks():
        if t.GetNetname() in good and not t.IsLocked():
            t.SetLocked(True); n+=1
    pcbnew.SaveBoard(BOARD, board)
    print("frozen %d items across %d connected nets" % (n,len(good)), flush=True)

main()
