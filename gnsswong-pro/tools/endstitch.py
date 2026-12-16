# endstitch.py - endpoint stitching: exact pad rect test + extension segment synthesis
import sys, math
sys.stdout.reconfigure(encoding="utf-8")

def pad_rect_contains(px,py,rotdeg,hw,hh, x,y, margin):
    """is point (x,y) within pad rect centered (px,py) rotated rotdeg, half extents hw+margin hh+margin"""
    a = math.radians(-rotdeg)
    dx,dy = x-px, y-py
    lx = dx*math.cos(a)-dy*math.sin(a)
    ly = dx*math.sin(a)+dy*math.cos(a)
    return abs(lx)<=hw+margin and abs(ly)<=hh+margin

def exact_pad_merge(endx,endy, width, padinfo):
    """padinfo: dict x,y,w,h,rot. merge if endpoint disc overlaps pad rect"""
    hw,hh = padinfo["w"]/2.0, padinfo["h"]/2.0
    # test endpoint center + 8 disc edge points
    r = width/2.0
    for ang in range(0,360,45):
        tx = endx + r*math.cos(math.radians(ang))*0.5  # disc edge partially inside suffices at half-radius
        ty = endy + r*math.sin(math.radians(ang))*0.5
        if pad_rect_contains(padinfo["x"],padinfo["y"],padinfo.get("rot",0),hw,hh,tx,ty,0.0):
            return True
    # center test with margin = width/2
    return pad_rect_contains(padinfo["x"],padinfo["y"],padinfo.get("rot",0),hw,hh,endx,endy,width/2.0)

def seg_pt_dist(x1,y1,x2,y2,px,py):
    dx,dy=x2-x1,y2-y1; L2=dx*dx+dy*dy
    if L2==0: return math.hypot(px-x1,py-y1)
    t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L2))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy))

def stitch_endpoint(segs, net, endlayer_target_pads, target_tracks, width, ec, clearance=0.13):
    """try to extend endpoint to merge target. pads: list of padinfo dicts on endpoint layer.
    tracks: list of foreign-island track dicts on endpoint layer.
    returns new segs list or None"""
    endx,endy = segs[-1][2],segs[-1][3]
    endlayer = segs[-1][4]
    # 1. exact merge already?
    for p in endlayer_target_pads:
        if exact_pad_merge(endx,endy,width,p): return segs
    for t in target_tracks:
        tw = t.get("w",0.15) or 0.15
        if seg_pt_dist(t["x1"],t["y1"],t["x2"],t["y2"],endx,endy) <= width/2+tw/2+0.01:
            return segs
    # 2. extension candidates: nearest pad center or track projection
    cands=[]
    for p in endlayer_target_pads:
        dd = math.hypot(endx-p["x"],endy-p["y"])
        if dd<1.2: cands.append((dd,p["x"],p["y"],"pad"))
    for t in target_tracks:
        x1,y1,x2,y2 = t["x1"],t["y1"],t["x2"],t["y2"]
        dx,dy=x2-x1,y2-y1; L2=dx*dx+dy*dy
        if L2<1e-9: continue
        tt=max(0,min(1,((endx-x1)*dx+(endy-y1)*dy)/L2))
        px,py = x1+tt*dx, y1+tt*dy
        dd = math.hypot(endx-px,endy-py)
        if dd<1.2: cands.append((dd,px,py,"trk"))
    if not cands: return None
    cands.sort()
    for dd,tx,ty,kind in cands[:4]:
        # axis-aligned L-shaped or direct extension
        ext = [[endx,endy,tx,ty,endlayer]]
        # validate direct
        ok=True
        for ex1,ey1,ex2,ey2,el in ext:
            vv = ec.check_track(ex1,ey1,ex2,ey2,el,width,net,clearance=clearance)
            bad=[q for q in vv if q[0]!="zone" and q[1]!=net]
            if bad: ok=False; break
        if ok:
            out = [list(s) for s in segs]
            out.append([endx,endy,tx,ty,endlayer])
            return out
        # L-shaped: horizontal-then-vertical
        for mx,my in [(tx,endy),(endx,ty)]:
            ok=True
            for ex1,ey1,ex2,ey2 in [(endx,endy,mx,my),(mx,my,tx,ty)]:
                if math.hypot(ex2-ex1,ey2-ey1)<0.02: continue
                vv = ec.check_track(ex1,ey1,ex2,ey2,endlayer,width,net,clearance=clearance)
                bad=[q for q in vv if q[0]!="zone" and q[1]!=net]
                if bad: ok=False; break
            if ok:
                out=[list(s) for s in segs]
                if math.hypot(mx-endx,my-endy)>0.02: out.append([endx,endy,mx,my,endlayer])
                if math.hypot(tx-mx,ty-my)>0.02: out.append([mx,my,tx,ty,endlayer])
                return out
    return None


def stitch_via_endpoint(segs, net, fpads_all, width, ec, clearance=0.13, via_size=0.3):
    """handle layer-mismatched pad targets: place via at/near endpoint overlapping target pad horizontally.
    fpads_all: foreign-island pads regardless of layer (dicts with x,y,w,h,rot,back).
    returns (segs, vias_add) or (None,None)"""
    endx,endy = segs[-1][2],segs[-1][3]
    # candidate pads within 1.0mm horizontally
    for p in fpads_all:
        hw,hh = p["w"]/2.0,p["h"]/2.0
        dd = math.hypot(endx-p["x"],endy-p["y"])
        if dd > max(hw,hh)+0.8: continue
        # candidate via positions: endpoint itself + grid around pad center area
        cands = [(endx,endy)]
        for gx in range(-3,4):
            for gy in range(-3,4):
                cands.append((p["x"]+gx*0.125, p["y"]+gy*0.125))
        for vx,vy in cands:
            # via must horizontally overlap pad rect
            if not pad_rect_contains(p["x"],p["y"],p.get("rot",0),hw,hh,vx,vy,via_size/2-0.02): continue
            vv = ec.check_via(vx,vy,net,via_size=via_size,clearance=clearance)
            bad=[q for q in vv if q[0]!="zone"]
            if bad: continue
            out=[list(s) for s in segs]
            # if via not at endpoint, need connecting segment on endpoint layer
            if math.hypot(vx-endx,vy-endy)>0.05:
                vv2 = ec.check_track(endx,endy,vx,vy,segs[-1][4],width,net,clearance=clearance)
                bad2=[q for q in vv2 if q[0]!="zone" and q[1]!=net]
                if bad2: continue
                out.append([endx,endy,vx,vy,segs[-1][4]])
            return out, [(vx,vy)]
    return None,None


def stitch_via_copper(segs, net, fpads_all, ftracks_all, width, ec, clearance=0.13, via_size=0.3):
    """generalized via stitch: via near endpoint connects to ANY foreign copper (track or pad) on ANY layer.
    returns (segs, vias_add) or (None,None)"""
    endx,endy = segs[-1][2],segs[-1][3]
    endlayer = segs[-1][4]
    ALL6 = ["F.Cu","In1.Cu","In2.Cu","In3.Cu","In4.Cu","B.Cu"]
    # scan candidate via positions: endpoint + rings up to 1.2mm
    cands = [(endx,endy,0.0)]
    for ring in range(1,10):
        rr = ring*0.125
        for ang in range(0,360,30):
            vx = endx+rr*math.cos(math.radians(ang))
            vy = endy+rr*math.sin(math.radians(ang))
            cands.append((vx,vy,rr))
    for vx,vy,rr in cands:
        # 1. via valid?
        vv = ec.check_via(vx,vy,net,via_size=via_size,clearance=clearance)
        bad=[q for q in vv if q[0]!="zone"]
        if bad: continue
        # 2. endpoint-to-via link on endlayer (if displaced)
        link=None
        if rr>0.04:
            vv2 = ec.check_track(endx,endy,vx,vy,endlayer,width,net,clearance=clearance)
            bad2=[q for q in vv2 if q[0]!="zone" and q[1]!=net]
            if bad2: continue
            link=[endx,endy,vx,vy,endlayer]
        # 3. foreign copper overlap at via position on ANY layer
        vrad = via_size/2.0
        hit=False
        for t in ftracks_all:
            tw = t.get("w",0.15) or 0.15
            dd = seg_pt_dist(t["x1"],t["y1"],t["x2"],t["y2"],vx,vy)
            if dd <= vrad+tw/2.0-0.01:
                hit=True; break
        if not hit:
            for p in fpads_all:
                hw,hh = p["w"]/2.0,p["h"]/2.0
                if pad_rect_contains(p["x"],p["y"],p.get("rot",0),hw,hh,vx,vy,vrad-0.02):
                    hit=True; break
        if not hit: continue
        out=[list(s) for s in segs]
        if link: out.append(link)
        return out, [(vx,vy)]
    return None,None
