import sys, json
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew
BOARD = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
board = pcbnew.LoadBoard(BOARD)
conn = board.GetConnectivity()
def mm(v): return pcbnew.ToMM(v)
def pkey(pos): return (round(mm(pos.x),3), round(mm(pos.y),3))
def islands(net):
    pads=[]
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname()==net: pads.append(p)
    if len(pads)<2: return (len(pads),1,[])
    parent=list(range(len(pads)))
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    def union(a,b):
        ra,rb=find(a),find(b)
        if ra!=rb: parent[ra]=rb
    pp=[pkey(p.GetPosition()) for p in pads]
    for i in range(len(pads)):
        hits=set()
        for it in conn.GetConnectedItems(pads[i]):
            if type(it).__name__=="PAD": hits.add(pkey(it.GetPosition()))
        for j in range(i+1,len(pads)):
            if pp[j] in hits: union(i,j)
    isl={}
    for i in range(len(pads)):
        isl.setdefault(find(i),[]).append(i)
    return (len(pads), len(isl), sorted([len(v) for v in isl.values()],reverse=True)[:5])
watch = ["GND","+3V3","/SYS_RAW","/BAT_PACK","/BAT_NTC","/CHG_BATP","/CHG_ILIM","CHG_STAT_N","/LTE_REG_EN","/GNSS_PWR_EN","/IMU_MISO","/MCU_LTE_RTS","/MIC_PDM_DATA","/SWDIO","/EMMC_D3","/MAG_CAP","/SYS_BB_L1","/IMU_MOSI"]
nbroken=0; out=[]
for net in watch:
    np_,ni,sizes = islands(net)
    if ni>1:
        nbroken+=1
        out.append(net+": "+str(ni)+" islands / "+str(np_)+" pads "+str(sizes))
print("ORACLE after vipdedup: "+str(nbroken)+" broken of "+str(len(watch)))
for o in out: print(" ", o)
