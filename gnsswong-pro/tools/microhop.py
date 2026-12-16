# microhop.py - fine-grid micro-router for stitch hops + injection with oracle gates
import sys, math, json, time
sys.path.insert(0, r"C:\Users\wangcw\AppData\Local\Temp")
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew, shutil
from exactcheck import ExactCopper
from boardedit import BoardEdit
from injectbatch import oracle_net
import subprocess

BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
TMP = r"C:\Users\wangcw\AppData\Local\Temp"
PY = r"E:\Program Files\KiCad\10.0\bin\python.exe"

def refresh_model():
    subprocess.run([PY, TMP+r"\exactcopper.py"], capture_output=True, timeout=300)
    shutil.copy(TMP+r"\exactcopper.json", TMP+r"\exactcopper_live.json")

def route_hop(ecjson, net, p1, p2, layer, maxiter=60000):
    """fine grid micro route between two points, preferring given surface layer"""
    from astroute3 import AStarRouter3
    r = AStarRouter3(ecjson, grid=0.125, clr=0.13, via_size=0.3)
    res = r.route(net, p1, p2, margin=16, maxiter=maxiter, weight=2.2)
    return r, res

JOBS = [
 ("GND","U7-8",(48.5,16.76),"B.Cu"),
 ("GND","U16-48",(46.75,37.66),"F.Cu"),
 ("GND","U16-107",(60.66,18.75),"F.Cu"),
 ("GND","U15-24",(56.0,47.15),"B.Cu"),
 ("GND","U9-4",(52.6,39.25),"B.Cu"),
 ("+3V3","U5-5",(37.5,15.09),"B.Cu"),
]

def stitch_target_scan(ec, net, px, py, maxring=24):
    """find barrel-valid small-via positions sorted by distance"""
    G=0.125
    bcx,bcy = round(px/G), round(py/G)
    out=[]
    for ring in range(0,maxring):
        for dx in range(-ring,ring+1):
            for dy in range(-ring,ring+1):
                if max(abs(dx),abs(dy))!=ring: continue
                cx,cy = bcx+dx,bcy+dy
                x,y = cx*G,cy*G
                vv = ec.check_via(x,y,net,via_size=0.3,clearance=0.13)
                if not vv:
                    d = math.hypot(x-px,y-py)
                    out.append((d,x,y))
        if len(out)>=6: break
    return sorted(out)[:6]

def main():
    from astfix import validate_route_full
    results=[]
    for net,name,(px,py),layer in JOBS:
        t0=time.time()
        ec = ExactCopper(TMP+r"\exactcopper_live.json")
        cands = stitch_target_scan(ec, net, px, py)
        done=False
        for d,vx,vy in cands:
            r,res = route_hop(TMP+r"\exactcopper_live.json", net, (px,py), (vx,vy), layer)
            if not res: continue
            bs,bv = validate_route_full(ec, net, res, via_size=0.3)
            if bs or bv: continue
            # inject with oracle gate
            be = BoardEdit(BOARD)
            before = oracle_net(be.board, net)
            nseg=0
            for s in res["segs"]:
                lay,x1,y1,x2,y2 = s
                if math.hypot(x2-x1,y2-y1)<0.02: continue
                be.add_track(x1,y1,x2,y2,lay,net,w=0.12); nseg+=1
            for vxx,vyy in res["vias"]:
                be.add_via(vxx,vyy,net,size=0.3,drill=0.2,lock=True)
            be.add_via(vx,vy,net,size=0.3,drill=0.2,lock=True)
            after = oracle_net(be.board, net)
            if after<before:
                be.save()
                refresh_model()
                print(net+" "+name+": STITCHED "+str(before)+"->"+str(after)+" ("+str(int(time.time()-t0))+"s)", flush=True)
                results.append((net,name,"ok"))
                done=True
                break
        if not done:
            print(net+" "+name+": no clean hop ("+str(int(time.time()-t0))+"s)", flush=True)
            results.append((net,name,"fail"))
    json.dump(results, open(TMP+r"\microhoplog.json","w"))
    print("MICROHOP COMPLETE", flush=True)

if __name__=="__main__":
    main()
