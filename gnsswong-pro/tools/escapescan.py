# escapescan.py - per-pad escape-blocker analysis: what prevents first-step + barrel in escape cone
import sys, math, json
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
from exactcheck import ExactCopper
TMP = r"C:\Users\wangcw\AppData\Local\Temp"

def analyze_pad_escape(ec, d, px, py, net, padlayer, rmax=2.0):
    """classify blockers around a trapped pad: surface-step blockers vs barrel blockers"""
    # 1. surface first-step analysis (8 directions at 0.3mm)
    surf=[]
    for ang in range(0,360,45):
        a = math.radians(ang)
        x2 = px+0.35*math.cos(a); y2 = py+0.35*math.sin(a)
        vv = ec.check_track(px,py,x2,y2,padlayer,0.12,net,clearance=0.13)
        bad=[q for q in vv if q[0]!="zone" and q[1]!=net]
        surf.append((ang,bad))
    open_dirs = [a for a,b in surf if not b]
    # 2. barrel positions and their blockers
    barrels=[]
    for gx in range(-14,15):
        for gy in range(-14,15):
            x = px+gx*0.125; y = py+gy*0.125
            dd = math.hypot(x-px,y-py)
            if dd>rmax or dd<0.3: continue
            vv = ec.check_via(x,y,net,via_size=0.3,clearance=0.13)
            bad=[q for q in vv if q[0]!="zone"]
            if not bad: barrels.append((round(x,3),round(y,3),round(dd,2)))
    # 3. blocker net census within radius
    census={}
    for t in d["tracks"]:
        if t["net"]==net: continue
        mx2,my2=(t["x1"]+t["x2"])/2,(t["y1"]+t["y2"])/2
        if math.hypot(mx2-px,my2-py)<rmax:
            census.setdefault(t["net"],0); census[t["net"]]+=1
    return {"open_dirs":open_dirs,"barrels":barrels,"census":census,"surf_blocked":sum(1 for a,b in surf if b)}

if __name__=="__main__":
    d = json.load(open(TMP+r"\exactcopper_live.json"))
    ec = ExactCopper(TMP+r"\exactcopper_live.json")
    TRAPS = [
        ("/MAG_CAP","C40","1"),
        ("/EMMC_D3","U16","112"),
        ("/GNSS_PWR_EN","U16","114"),
        ("/LTE_REG_EN","U16","115"),
        ("/MIC_PDM_DATA","U16","56"),
        ("/MCU_LTE_RTS","U9","6"),
        ("/LTE_CTS_1V8","U8","3"),
        ("/CHG_ILIM","U1","17"),
    ]
    for net,ref,num in TRAPS:
        p=None
        for pp in d["pads"]:
            if pp["ref"]==ref and str(pp["pad"])==num and pp["net"]==net: p=pp
        if not p:
            print("%s %s-%s pad not found" % (net,ref,num), flush=True); continue
        pl = "B.Cu" if p.get("back") else "F.Cu"
        r = analyze_pad_escape(ec,d,p["x"],p["y"],net,pl)
        cens = sorted(r["census"].items(),key=lambda kv:-kv[1])[:4]
        print("%-14s %s-%s: opendir%d/8 barrels%d blockers %s" % (net,ref,num,8-r["surf_blocked"],len(r["barrels"]),cens), flush=True)
    print("ESCAPESCAN DONE", flush=True)
