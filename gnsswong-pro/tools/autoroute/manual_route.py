# manual_route.py - waypoint-based manual routing with collision validation
import json, re, sys, math
sys.stdout.reconfigure(encoding="utf-8")

def pt_seg(px, py, x1, y1, x2, y2):
    dx, dy = x2-x1, y2-y1
    L2 = dx*dx+dy*dy
    if L2 == 0: return math.hypot(px-x1, py-y1)
    t = max(0, min(1, ((px-x1)*dx+(py-y1)*dy)/L2))
    return math.hypot(px-x1-t*dx, py-y1-t*dy)

def seg_seg_dist(a1x, a1y, a2x, a2y, b1x, b1y, b2x, b2y):
    # approximate: min of endpoint-to-segment distances (good enough for validation with margin)
    def ccw(ax, ay, bx, by, cx, cy): return (cx-ax)*(by-ay) > (bx-ax)*(cy-ay)
    def intersect(ax, ay, bx, by, cx, cy, dx, dy):
        return ccw(ax, ay, cx, cy, dx, dy) != ccw(bx, by, cx, cy, dx, dy) and ccw(ax, ay, bx, by, cx, cy) != ccw(ax, ay, bx, by, dx, dy)
    if intersect(a1x, a1y, a2x, a2y, b1x, b1y, b2x, b2y): return 0.0
    return min(
        pt_seg(a1x, a1y, b1x, b1y, b2x, b2y), pt_seg(a2x, a2y, b1x, b1y, b2x, b2y),
        pt_seg(b1x, b1y, a1x, a1y, a2x, a2y), pt_seg(b2x, b2y, a1x, a1y, a2x, a2y))

class BoardCopper:
    def __init__(self, pcbpath):
        s = open(pcbpath, encoding="utf-8").read()
        self.segs = []
        for m in re.finditer(r'\(segment\s+\(start ([\d.]+) ([\d.]+)\)\s+\(end ([\d.]+) ([\d.]+)\)\s+\(width ([\d.]+)\)\s+\(layer "([^"]+)"\)\s+\(net "([^"]+)"\)', s):
            self.segs.append({"x1": float(m.group(1)), "y1": float(m.group(2)), "x2": float(m.group(3)), "y2": float(m.group(4)),
                              "w": float(m.group(5)), "layer": m.group(6), "net": m.group(7)})
        self.vias = []
        for m in re.finditer(r'\(via\s+\(at ([\d.]+) ([\d.]+)\)\s+\(size ([\d.]+)\)[\s\S]{0,160}?\(net "([^"]+)"\)', s):
            self.vias.append({"x": float(m.group(1)), "y": float(m.group(2)), "size": float(m.group(3)), "net": m.group(4)})
        sys.path.insert(0, r"C:\Users\wangcw\AppData\Local\Temp")
        import pcbparse
        b = pcbparse.load_board(pcbpath)
        self.pads = []
        for f in b["fps"]:
            for pd in f["pads"]:
                self.pads.append({"ref": f["ref"], "x": pd["x"], "y": pd["y"], "w": pd["w"], "h": pd["h"],
                                  "net": str(pd["net"]) if pd["net"] else "", "front": f["front"]})

    def check_track(self, x1, y1, x2, y2, layer, width, net, clearance=0.15):
        """return list of violations for a candidate track segment"""
        viols = []
        hw = width / 2
        mx1, my1 = min(x1, x2) - hw - 0.6, min(y1, y2) - hw - 0.6
        mx2, my2 = max(x1, x2) + hw + 0.6, max(y1, y2) + hw + 0.6
        for sg in self.segs:
            if sg["net"] == net or sg["layer"] != layer: continue
            if max(sg["x1"], sg["x2"]) < mx1 or min(sg["x1"], sg["x2"]) > mx2: continue
            if max(sg["y1"], sg["y2"]) < my1 or min(sg["y1"], sg["y2"]) > my2: continue
            d = seg_seg_dist(x1, y1, x2, y2, sg["x1"], sg["y1"], sg["x2"], sg["y2"]) - hw - sg["w"]/2
            if d < clearance:
                viols.append(("seg", sg["net"], layer, round(d, 3), sg["x1"], sg["y1"]))
        for v in self.vias:
            if v["net"] == net: continue
            # vias span all layers
            d = pt_seg(v["x"], v["y"], x1, y1, x2, y2) - hw - v["size"]/2
            if d < clearance:
                viols.append(("via", v["net"], "ALL", round(d, 3), v["x"], v["y"]))
        for pd in self.pads:
            if pd["net"] == net: continue
            pdlayer = "F.Cu" if pd["front"] else "B.Cu"
            if pdlayer != layer: continue
            # sample points along segment, rect-dist each
            steps = max(2, int(math.hypot(x2-x1, y2-y1) / 0.1))
            bad = False
            for i in range(steps+1):
                t = i / steps
                px, py = x1 + (x2-x1)*t, y1 + (y2-y1)*t
                dx = max(abs(px - pd["x"]) - pd["w"]/2, 0)
                dy = max(abs(py - pd["y"]) - pd["h"]/2, 0)
                if math.hypot(dx, dy) - hw < clearance:
                    bad = True; break
            if bad:
                viols.append(("pad", pd["ref"], layer, 0, round(pd["x"],1), round(pd["y"],1)))
        return viols

def build_segments(waypoints, layer, width, net):
    """waypoints: list of (x,y) or (x,y,'via') tuples; returns (segs, vias)"""
    segs, vias = [], []
    cur_layer = layer
    prev = None
    for wp in waypoints:
        x, y = wp[0], wp[1]
        nl = wp[2] if len(wp) > 2 else cur_layer
        if prev is not None:
            if nl != cur_layer:
                vias.append({"x": prev[0], "y": prev[1], "net": net, "size": 0.45, "drill": 0.2})
                cur_layer = nl
            segs.append({"x1": prev[0], "y1": prev[1], "x2": x, "y2": y, "layer": cur_layer, "width": width, "net": net})
        prev = (x, y)
    return segs, vias

if __name__ == "__main__":
    print("manual_route module ready")
