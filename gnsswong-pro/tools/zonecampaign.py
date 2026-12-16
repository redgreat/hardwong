# zonecampaign.py - eviction doctrine automation:
# 1. rip pass-through segments in zone (midpoint-in-zone criterion)
# 2. the ripped nets + trapped nets go into campaign queue (ripped ones first become broken - they get rerouted by the same machine, channels empty)
# 3. batch machinery handles routing; orchestrator sequences: rip -> route trapped -> route ripped -> oracle
import sys, json, math, time, subprocess, shutil, os
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew

TMP = r"C:\Users\wangcw\AppData\Local\Temp"
TOOLS = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools"
BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
PY = r"E:\Program Files\KiCad\10.0\bin\python.exe"

def log(m): print("[%s] %s" % (time.strftime("%H:%M:%S"),m), flush=True)

def rip_zone_segments(zone, passthru_nets, lock_nets_extra=(), dryrun=False):
    """delete segments of passthru_nets whose midpoint is inside zone. returns report"""
    X0,Y0,X1,Y1 = zone
    board = pcbnew.LoadBoard(BOARD)
    def mm(v): return pcbnew.ToMM(v)
    ripped=[]
    for t in list(board.GetTracks()):
        if type(t).__name__!="PCB_TRACK": continue
        if t.GetNetname() not in passthru_nets: continue
        if t.IsLocked(): continue
        mx = (mm(t.GetStart().x)+mm(t.GetEnd().x))/2
        my = (mm(t.GetStart().y)+mm(t.GetEnd().y))/2
        if X0<=mx<=X1 and Y0<=my<=Y1:
            ripped.append((t.GetNetname(),round(mm(t.GetStart().x),2),round(mm(t.GetStart().y),2),round(mm(t.GetEnd().x),2),round(mm(t.GetEnd().y),2),t.GetLayerName()))
            if not dryrun: board.Remove(t)
    if not dryrun:
        pcbnew.SaveBoard(BOARD, board)
    return ripped

if __name__=="__main__":
    # dry-run test on sensor row zone
    zone = (46.0,37.0,58.0,42.5)
    PTS = ["/LCD_SCK","/LTE_COMP_RC","/ALARM_PIEZO_PWM","/LCD_MOSI","/KEY_DOWN","RGB_DIN","/KEY_BACK","/KEY_OK"]
    ripped = rip_zone_segments(zone, PTS, dryrun=True)
    log("sensor-row dry-run: %d segments would rip" % len(ripped))
    pernet={}
    for r in ripped: pernet.setdefault(r[0],0); pernet[r[0]]+=1
    for n,c in sorted(pernet.items()): log("  %s: %d" % (n,c))
    log("ZONECAMP DRYRUN DONE")
