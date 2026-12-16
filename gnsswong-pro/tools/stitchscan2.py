import sys
sys.path.insert(0, r"C:\Users\wangcw\AppData\Local\Temp")
sys.stdout.reconfigure(encoding="utf-8")
from exactcheck import ExactCopper
ec = ExactCopper(r"C:\Users\wangcw\AppData\Local\Temp\exactcopper_live.json")
targets = [
 ("GND","U7-8",48.5,16.76),("GND","U7-9",48.0,16.76),("GND","U16-48",46.75,37.66),("GND","U16-107",60.66,18.75),
 ("GND","U15-24",56.0,47.15),("GND","U9-4",52.6,39.25),
 ("+3V3","U5-5",37.5,15.09),("/SYS_RAW","U13-5",38.6,47.0),
]
G=0.125  # fine grid
for net,name,px,py in targets:
    bcx,bcy = round(px/G), round(py/G)
    found=None
    for ring in range(0,24):
        for dx in range(-ring,ring+1):
            for dy in range(-ring,ring+1):
                if max(abs(dx),abs(dy))!=ring: continue
                cx,cy = bcx+dx,bcy+dy
                x,y = cx*G,cy*G
                vv = ec.check_via(x,y,net,via_size=0.3,clearance=0.13)
                if not vv:
                    found=(x,y); break
            if found: break
        if found: break
    if found:
        print(net+" "+name+": SMALL-via pos ("+str(found[0])+","+str(found[1])+") dist="+str(round(((found[0]-px)**2+(found[1]-py)**2)**0.5,2))+"mm", flush=True)
    else:
        print(net+" "+name+": none within 3mm even at 0.3/0.2", flush=True)
print("RESCAN DONE", flush=True)
