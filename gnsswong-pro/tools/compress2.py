# compress2.py - orthogonal-geometry-preserving path compression

def compress2(path, layers, G):
    """correct compression: walk pairwise steps, merge only strictly same-direction runs"""
    def mmf(c): return round(c*G,3)
    segs=[]; vias=[]
    # step 1: expand path into unit steps with layer transitions
    cur_layer = path[0][2]
    run_start = (path[0][0],path[0][1])
    run_dir = None
    prev = path[0]
    def flush(endpos,layer):
        segs.append([mmf(run_start[0]),mmf(run_start[1]),mmf(endpos[0]),mmf(endpos[1]),layers[layer]])
    for st in path[1:]:
        cx,cy,li = st
        if li!=cur_layer:
            # layer transition: flush current run at prev pos, place via
            flush((prev[0],prev[1]),cur_layer)
            vias.append([mmf(prev[0]),mmf(prev[1])])
            cur_layer = li
            run_start = (prev[0],prev[1])
            run_dir = None
            prev = st
            continue
        dx = cx-prev[0]; dy = cy-prev[1]
        d = (dx,dy)
        if run_dir is None:
            run_dir = d
        elif d!=run_dir:
            flush((prev[0],prev[1]),cur_layer)
            run_start = (prev[0],prev[1])
            run_dir = d
        prev = st
    flush((prev[0],prev[1]),cur_layer)
    # drop degenerate
    import math as _m
    segs=[s for s in segs if _m.hypot(s[2]-s[0],s[3]-s[1])>0.03]
    return segs,vias
