# microfix.py - micro-gap surgical repair: scan via near target copper endpoint + surface hop from pad
import sys, json, math, time
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
from exactcheck import ExactCopper

class MicroFixer:
    def __init__(self, jsonpath, w=0.12, clr=0.13, via_size=0.3, via_drill=0.2):
        self.ec = ExactCopper(jsonpath)
        self.w=w; self.clr=clr; self.vs=via_size; self.vd=via_drill
    def scan_via_near(self, net, tx, ty, maxr=1.5, step=0.125):
        """scan barrel-clear via positions within maxr of target point (tx,ty)"""
        hits=[]
        n = int(maxr*2/step)+1
        for i in range(n):
            for j in range(n):
                x = tx-maxr+i*step; y = ty-maxr+j*step
                v = self.ec.check_via(x,y,net,via_size=self.vs,clearance=self.clr)
                hard=[q for q in v if q[0]!="zone"]
                if not hard:
                    dd = math.hypot(x-tx,y-ty)
                    hits.append((round(dd,3),round(x,3),round(y,3),v))
        hits.sort()
        return hits
    def scan_hop(self, net, p1, p2, layer):
        """validate direct or L-shaped surface path p1->p2 on layer. p=(x,y)"""
        x1,y1 = p1; x2,y2 = p2
        # direct
        v = self.ec.check_track(x1,y1,x2,y2,layer,self.w,net,clearance=self.clr)
        hard=[q for q in v if q[0]!="zone"]
        if not hard: return [((x1,y1),(x2,y2),layer)]
        # L-shape via corner (x2,y1)
        bad1 = [q for q in self.ec.check_track(x1,y1,x2,y1,layer,self.w,net,clearance=self.clr) if q[0]!="zone"]
        bad2 = [q for q in self.ec.check_track(x2,y1,x2,y2,layer,self.w,net,clearance=self.clr) if q[0]!="zone"]
        if not bad1 and not bad2: return [((x1,y1),(x2,y1),layer),((x2,y1),(x2,y2),layer)]
        # L via corner (x1,y2)
        bad1 = [q for q in self.ec.check_track(x1,y1,x1,y2,layer,self.w,net,clearance=self.clr) if q[0]!="zone"]
        bad2 = [q for q in self.ec.check_track(x1,y2,x2,y2,layer,self.w,net,clearance=self.clr) if q[0]!="zone"]
        if not bad1 and not bad2: return [((x1,y1),(x1,y2),layer),((x1,y2),(x2,y2),layer)]
        return None

if __name__=="__main__":
    mf = MicroFixer(r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json")
    # MCU_LTE_RTS: pad U9-6 (55.4,39.75) B.Cu -> main copper In4 endpoint (54.35,39.55)
    net="/MCU_LTE_RTS"; pad=(55.4,39.75); tgt=(54.35,39.55)
    print(net+" microfix scan...", flush=True)
    vias = mf.scan_via_near(net,tgt[0],tgt[1],maxr=1.2)
    print("via candidates near target: %d" % len(vias), flush=True)
    for dd,x,y,v in vias[:4]:
        print("  via (%.3f,%.3f) dist%.2f" % (x,y,dd), flush=True)
    # for best via: check surface hop pad->via on B.Cu
    for dd,x,y,v in vias[:6]:
        hop = mf.scan_hop(net,pad,(x,y),"B.Cu")
        if hop:
            print("HOP OK pad->via(%.3f,%.3f): %d segs B.Cu" % (x,y,len(hop)), flush=True)
            # also validate: does the via position overlap/reach the In4 target endpoint? via barrel at target within 0.5mm of endpoint - the endpoint copper is ON In4 - via barrel contacts it if within merge distance
            print("  endpoint dist %.2fmm (barrel r%.2f+clearance)" % (dd, mf.vs/2), flush=True)
            break
    print("MICROFIX SCAN DONE", flush=True)
