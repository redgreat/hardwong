# barreltarget.py - targeted eviction: scan pad barrel positions, identify exact blockers at best positions
import sys, math, json
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
from exactcheck import ExactCopper

def scan_barrels(modelfile, net, padpos, radius=1.2, step=0.125):
    """scan barrel positions around pad - return positions sorted by fewest blockers with blocker inventory"""
    ec = ExactCopper(modelfile)
    px,py = padpos
    results=[]
    n = int(radius/step)
    for ix in range(-n,n+1):
        for iy in range(-n,n+1):
            vx = px+ix*step; vy = py+iy*step
            vv = ec.check_via(vx,vy,net,via_size=0.3,clearance=0.13)
            bad=[q for q in vv if q[1]!=net]
            results.append({"x":round(vx,4),"y":round(vy,4),"nbad":len(bad),"blockers":bad[:12]})
    results.sort(key=lambda z:z["nbad"])
    return results

if __name__=="__main__":
    LIVE = r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json"
    import sys as _s
    net=_s.argv[1]; px=float(_s.argv[2]); py=float(_s.argv[3])
    res = scan_barrels(LIVE, net, (px,py))
    print("barrel scan %s (%.2f,%.2f): best 5:" % (net,px,py))
    for z in res[:5]:
        print("  (%.3f,%.3f) nbad%d: %s" % (z["x"],z["y"],z["nbad"],str([(b[0],b[1],b[2] if len(b)>2 else "") for b in z["blockers"][:5]])[:90]))
    clear = [z for z in res if z["nbad"]==0]
    print("fully clear positions: %d" % len(clear))
