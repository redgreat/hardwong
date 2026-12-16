# injsub.py - subprocess injection worker
import sys, json
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
from boardedit import BoardEdit
BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
pack = json.load(open(sys.argv[1], encoding="utf-8"))
net = pack["net"]; width = pack["width"]
be = BoardEdit(BOARD)
for s in pack["segs"]:
    t = be.add_track(s[0],s[1],s[2],s[3],s[4],net,w=width)
    t.SetLocked(True)
for vx,vy in pack["vias"]: be.add_via(vx,vy,net,size=0.3,drill=0.2,lock=True)
be.save()
print("injected %d segs %d vias" % (len(pack["segs"]),len(pack["vias"])), flush=True)

