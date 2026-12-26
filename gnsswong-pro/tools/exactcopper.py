import sys, math, json
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew

def extract(boardpath, outjson):
    board = pcbnew.LoadBoard(boardpath)
    # ZONE_FILLER crashes in this environment and fills don't change on track/via injection - skip refill
    # (MCP fill_zones is the refilling path; extraction then captures updated fills)
    data = {"tracks":[], "pads":[], "vias":[], "zones":[]}
    for t in board.GetTracks():
        tt = type(t).__name__
        if tt=="PCB_TRACK":
            data["tracks"].append({
                "x1":pcbnew.ToMM(t.GetStart().x),"y1":pcbnew.ToMM(t.GetStart().y),
                "x2":pcbnew.ToMM(t.GetEnd().x),"y2":pcbnew.ToMM(t.GetEnd().y),
                "w":pcbnew.ToMM(t.GetWidth()),"layer":t.GetLayerName(),"net":t.GetNetname(),
                "locked":bool(t.IsLocked())})
        elif tt=="PCB_VIA":
            pos=t.GetPosition()
            try: vw = pcbnew.ToMM(t.GetWidth(pcbnew.F_Cu))
            except Exception: vw = 0.45
            data["vias"].append({
                "x":pcbnew.ToMM(pos.x),"y":pcbnew.ToMM(pos.y),
                "size":vw,"drill":pcbnew.ToMM(t.GetDrillValue()),
                "net":t.GetNetname(),
                "locked":bool(t.IsLocked())})
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        for p in fp.Pads():
            pos = p.GetPosition()
            w_mm = pcbnew.ToMM(p.GetSizeX()); h_mm = pcbnew.ToMM(p.GetSizeY())
            shape_id = int(p.GetShape())
            if shape_id == 6:  # PAD_SHAPE_CUSTOM: primitives can exceed the nominal size
                bb = p.GetBoundingBox()
                w_mm = max(w_mm, pcbnew.ToMM(bb.GetWidth()))
                h_mm = max(h_mm, pcbnew.ToMM(bb.GetHeight()))
            data["pads"].append({
                "ref":ref,"pad":p.GetPadName(),"net":p.GetNetname(),
                "x":pcbnew.ToMM(pos.x),"y":pcbnew.ToMM(pos.y),
                "w":w_mm,"h":h_mm,
                "shape":shape_id,
                "rot":p.GetOrientation().AsDegrees() if hasattr(p.GetOrientation(),"AsDegrees") else 0,
                "shape":str(p.GetShape()),
                "back": p.IsFlipped(),
                "type":str(p.GetAttribute()),
            })
    LAYERS = (("F.Cu",pcbnew.F_Cu),("In1.Cu",pcbnew.In1_Cu),("In2.Cu",pcbnew.In2_Cu),
              ("In3.Cu",pcbnew.In3_Cu),("In4.Cu",pcbnew.In4_Cu),("B.Cu",pcbnew.B_Cu))
    for z in board.Zones():
        net = z.GetNetname()
        ls = z.GetLayerSet()
        for lname,lid in LAYERS:
            try:
                if not ls.Contains(lid): continue
            except Exception:
                pass
            try:
                polys = z.GetFilledPolysList(lid)
                cnt = polys.OutlineCount() if hasattr(polys,"OutlineCount") else 0
                for oi in range(cnt):
                    outl = polys.Outline(oi)
                    pts=[]
                    for pi in range(outl.PointCount()):
                        pt = outl.GetPoint(pi)
                        pts.append([round(pcbnew.ToMM(pt.x),4),round(pcbnew.ToMM(pt.y),4)])
                    if len(pts)>=3:
                        data["zones"].append({"net":net,"layer":lname,"pts":pts})
            except Exception as e:
                pass
    json.dump(data, open(outjson,"w"))
    print(f"extracted: {len(data['tracks'])}trk {len(data['pads'])}pads {len(data['vias'])}vias {len(data['zones'])}zonepolys")

extract(r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb",
        r"C:\Users\wangcw\AppData\Local\Temp\exactcopper.json")
