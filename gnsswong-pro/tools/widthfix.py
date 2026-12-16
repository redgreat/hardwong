# widthfix.py - widen power net segments in place via pcbnew (universal, any substrate)
import sys
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew

# net -> target width mm (only widen UP, never shrink; skip locked)
TARGETS = {
    "+3V3": 0.3, "/BAT_PACK": 0.4, "/SYS_RAW": 0.4, "/CHG_PMID": 0.4,
    "/GNSS_3V3": 0.3, "/LTE_3V8": 0.4, "/LTE_BUCK_HG": 0.4,
    "/LTE_SW1": 0.4, "/LTE_SW2": 0.4, "/LTE_VDD_EXT": 0.3,
    "/MCU_CORE_1V1": 0.3, "/GNSS_PREREG": 0.3, "/GNSS_BIAS": 0.3,
}

def widen(boardpath, outpath=None, dryrun=True):
    board = pcbnew.LoadBoard(boardpath)
    stats = {}
    for t in board.GetTracks():
        cls = type(t).__name__
        net = t.GetNetname()
        if net not in TARGETS or t.IsLocked(): continue
        tgt = TARGETS[net]
        if cls == "PCB_VIA":
            continue  # vias: consider annular separately - skip for now
        cur = pcbnew.ToMM(t.GetWidth())
        if cur < tgt - 1e-6:
            stats.setdefault(net, [0,0])
            stats[net][0] += 1
            if not dryrun:
                t.SetWidth(pcbnew.FromMM(tgt))
                stats[net][1] += 1
    total = sum(v[0] for v in stats.values())
    mode = "DRYRUN" if dryrun else "APPLIED"
    print(f"{mode}: {total} segments need widening")
    for net,(need,done) in sorted(stats.items()):
        print(f"  {net}: {need} -> target {TARGETS[net]}mm")
    if not dryrun and outpath:
        pcbnew.SaveBoard(outpath, board)
        print("saved:", outpath)
    return stats

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv)>1 else r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
    dry = "--apply" not in sys.argv
    out = sys.argv[2] if len(sys.argv)>2 and not dry else None
    widen(path, out, dry)
