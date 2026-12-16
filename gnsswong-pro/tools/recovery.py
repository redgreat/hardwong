# recovery.py - island-completion recovery campaign for collateral-broken nets
import sys, time, json
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew
import endgame2
from endgame2 import worker_route, inject, refresh_model, pads_of_net, pk, log, BOARD, LIVE

SKIPNETS = {"+3V3","GND","+5V","VBAT"}  # planes handled separately

def broken_nets(board):
    conn = board.GetConnectivity()
    nets={}
    for fp in board.GetFootprints():
        for p in fp.Pads():
            nets.setdefault(p.GetNetname(),[]).append(p)
    broken=[]
    for net,pads in sorted(nets.items()):
        if len(pads)<2 or not net: continue
        hits=set()
        for it in conn.GetConnectedItems(pads[0]):
            if type(it).__name__=="PAD": hits.add(pk(it.GetPosition()))
        nlost = sum(1 for p in pads[1:] if pk(p.GetPosition()) not in hits)
        if nlost: broken.append(net)
    return broken

def main():
    board = pcbnew.LoadBoard(BOARD)
    broken = [n for n in broken_nets(board) if n not in SKIPNETS]
    log("RECOVERY queue: %d nets" % len(broken))
    import shutil
    ts = time.strftime("%H%M%S")
    shutil.copy(BOARD, BOARD+".bak-pre-recovery."+ts)
    log("backup .bak-pre-recovery."+ts)
    results={}
    # priority: fewest pads first (simplest), signals before power
    for net in broken:
        if net in SKIPNETS: continue
        log("=== recovery "+net+" ===")
        done=False
        for attempt in range(5):
            st,detail = worker_route(net,0.12,LIVE,maxiter=60000)
            if st=="ready":
                try:
                    inject(net,0.12,detail)
                except Exception as e:
                    log(net+" inject err "+str(e)[:70]); results[net]="injecterr"; break
                log(net+" injected att%d" % attempt)
                if not refresh_model():
                    log(net+" REFRESH FAIL - halt"); results[net]="refreshfail"; return
                continue
            elif st=="connected":
                log(net+" CONNECTED att%d" % attempt)
                results[net]="connected"; done=True; break
            elif st=="lt2pads":
                results[net]="conn-ok"; done=True; break
            else:
                log(net+" att%d: %s %s" % (attempt,st,str(detail)[:60]))
                results[net]=st; break
        if not done and results.get(net) is None:
            results[net]="incomplete"
    log("RECOVERY DONE: "+json.dumps(results))

main()
