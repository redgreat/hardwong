# pathassemble.py - assemble hierarchical routing result into injectable geometry
# esc paths (cell paths) + transit (straight) + junction vias + endpoint stubs
import sys, math
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")

def compress_cells(path, G):
    """cell path [(cx,cy,li),...] -> segs+vias in mm. orthogonal run compression"""
    if not path or len(path)<2:
        return {"segs":[],"vias":[]}
    LAYERS=["F.Cu","In3.Cu","In4.Cu","B.Cu"]
    segs=[]; vias=[]
    # state: current cell pos+layer
    def mmxy(c): return (c[0]*G, c[1]*G)
    # walk grouping by (layer, direction) runs
    i=0
    n=len(path)
    sx,sy = mmxy(path[0])
    slayer = path[0][2]
    runx,runy = sx,sy
    prevx,prevy = sx,sy
    pdx=pdy=0
    curlayer = slayer
    def close_run(ex,ey,layer):
        nonlocal runx,runy
        if (runx,runy)!=(ex,ey):
            segs.append((runx,runy,ex,ey,layer))
        runx,runy = ex,ey
    for i in range(1,n):
        cx,cy = mmxy(path[i])
        li = path[i][2]
        if li!=curlayer:
            # layer change happens AT previous cell: close run there, via
            close_run(prevx,prevy,curlayer)
            vias.append((prevx,prevy,curlayer,li))
            runx,runy = prevx,prevy
            curlayer = li
            pdx=pdy=0
        dx,dy = cx-prevx, cy-prevy
        ndx,ndy = (1 if dx>0 else -1 if dx<0 else 0),(1 if dy>0 else -1 if dy<0 else 0)
        if pdx or pdy:
            if (ndx,ndy)!=(pdx,pdy):
                close_run(prevx,prevy,curlayer)
        pdx,pdy = ndx,ndy
        prevx,prevy = cx,cy
    close_run(prevx,prevy,curlayer)
    return {"segs":segs,"vias":vias}

def assemble(hier_result, ep1, ep2, G=0.25):
    """full injectable geometry from hier3 result + endpoint info"""
    out={"segs":[],"vias":[],"net":hier_result["net"]}
    # 1. endpoint stub1: pad -> esc1 start (first cell)
    esc1 = hier_result["esc1"]
    esc2 = hier_result["esc2"]
    t1,t2,tlayer = hier_result["transit"]
    c1 = compress_cells(esc1,G)
    c2 = compress_cells(esc2,G)
    # stub from pad1 to esc1 start
    s1x,s1y = esc1[0][0]*G, esc1[0][1]*G
    out["segs"].append((ep1[0],ep1[1],s1x,s1y,ep1[2]))
    # esc1 internal
    out["segs"].extend(c1["segs"])
    out["vias"].extend(c1["vias"])
    # junction at esc1 end -> transit layer
    e1x,e1y = esc1[-1][0]*G, esc1[-1][1]*G
    e1layer = esc1[-1][2]
    LAYERS=["F.Cu","In3.Cu","In4.Cu","B.Cu"]
    tl = LAYERS.index(tlayer) if tlayer in LAYERS else 1
    if e1layer != tl:
        out["vias"].append((e1x,e1y,e1layer,tl))
    # transit - may need jog if x differs (t1/t2 share lane_y but different x)
    # esc1 ends near t1; link to t1 exactly
    if abs(e1x-t1[0])>0.01 or abs(e1y-t1[1])>0.01:
        out["segs"].append((e1x,e1y,t1[0],t1[1],tlayer))
    out["segs"].append((t1[0],t1[1],t2[0],t2[1],tlayer))
    # esc2 starts near t2
    s2x,s2y = esc2[0][0]*G, esc2[0][1]*G
    s2layer = esc2[0][2]
    if abs(s2x-t2[0])>0.01 or abs(s2y-t2[1])>0.01:
        out["segs"].append((t2[0],t2[1],s2x,s2y,tlayer))
    if s2layer != tl:
        out["vias"].append((s2x,s2y,tl,s2layer))
    out["segs"].extend(c2["segs"])
    out["vias"].extend(c2["vias"])
    # stub to pad2
    e2x,e2y = esc2[-1][0]*G, esc2[-1][1]*G
    e2layer = esc2[-1][2]
    LAYERN=["F.Cu","In3.Cu","In4.Cu","B.Cu"]
    e2lname = LAYERN[e2layer] if isinstance(e2layer,int) else e2layer
    if e2lname != ep2[2]:
        out["vias"].append((e2x,e2y,e2layer if isinstance(e2layer,int) else LAYERN.index(e2layer), LAYERN.index(ep2[2])))
    out["segs"].append((e2x,e2y,ep2[0],ep2[1],ep2[2]))
    return out

if __name__=="__main__":
    print("pathassemble ready")
