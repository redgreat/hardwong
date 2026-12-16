# boardedit.py - unified pcbnew surgery toolkit: load/add/delete/verify/save
import sys, math
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew

LAYERMAP = {"F.Cu":pcbnew.F_Cu,"In1.Cu":pcbnew.In1_Cu,"In2.Cu":pcbnew.In2_Cu,
            "In3.Cu":pcbnew.In3_Cu,"In4.Cu":pcbnew.In4_Cu,"B.Cu":pcbnew.B_Cu}

def fm(v): return pcbnew.FromMM(v)
def mm(v): return pcbnew.ToMM(v)

class BoardEdit:
    def __init__(self, path):
        self.path = path
        self.board = pcbnew.LoadBoard(path)
        self._netcache = {}
    def netitem(self, netname):
        if netname in self._netcache: return self._netcache[netname]
        ni=None
        for fp in self.board.GetFootprints():
            for p in fp.Pads():
                if p.GetNetname()==netname:
                    ni=self.board.GetNetInfo().GetNetItem(p.GetNetCode())
                    break
            if ni: break
        self._netcache[netname]=ni
        return ni
    def add_track(self, x1,y1,x2,y2,layer,net,w=0.15):
        tr=pcbnew.PCB_TRACK(self.board)
        tr.SetStart(pcbnew.VECTOR2I(fm(x1),fm(y1)))
        tr.SetEnd(pcbnew.VECTOR2I(fm(x2),fm(y2)))
        tr.SetWidth(fm(w))
        tr.SetLayer(LAYERMAP[layer])
        ni=self.netitem(net)
        if ni: tr.SetNet(ni)
        self.board.Add(tr)
        return tr
    def add_via(self, x,y,net,size=0.3,drill=0.2,lock=False):
        via=pcbnew.PCB_VIA(self.board)
        via.SetPosition(pcbnew.VECTOR2I(fm(x),fm(y)))
        via.SetWidth(fm(size))
        via.SetDrill(fm(drill))
        ni=self.netitem(net)
        if ni: via.SetNet(ni)
        if lock: via.SetLocked(True)
        self.board.Add(via)
        return via
    def delete_seg(self, net, x1,y1,x2,y2, layer=None):
        """delete track matching endpoints (order-free)"""
        cnt=0
        for t in list(self.board.GetTracks()):
            if type(t).__name__!="PCB_TRACK": continue
            if t.GetNetname()!=net: continue
            if layer and t.GetLayerName()!=layer: continue
            a=(round(mm(t.GetStart().x),2),round(mm(t.GetStart().y),2))
            b=(round(mm(t.GetEnd().x),2),round(mm(t.GetEnd().y),2))
            if {a,b}=={(round(x1,2),round(y1,2)),(round(x2,2),round(y2,2))}:
                self.board.Remove(t); cnt+=1
        return cnt
    def delete_via_at(self, x,y,net=None,tol=0.06):
        cnt=0
        for t in list(self.board.GetTracks()):
            if type(t).__name__!="PCB_VIA": continue
            if net and t.GetNetname()!=net: continue
            vx,vy=mm(t.GetPosition().x),mm(t.GetPosition().y)
            if math.hypot(vx-x,vy-y)<tol:
                self.board.Remove(t); cnt+=1
        return cnt
    def lock_net_copper(self, net):
        cnt=0
        for t in self.board.GetTracks():
            if t.GetNetname()==net and not t.IsLocked():
                t.SetLocked(True); cnt+=1
        return cnt
    def save(self, path=None):
        pcbnew.SaveBoard(path or self.path, self.board)
    def connectivity(self):
        """oracle island report: net->island count (only broken)"""
        pcbnew.ZONE_FILLER(self.board).Fill(self.board.Zones())
        conn=self.board.GetConnectivity()
        def pkey(pos): return (round(mm(pos.x),3),round(mm(pos.y),3))
        netpads={}
        for fp in self.board.GetFootprints():
            for p in fp.Pads():
                netpads.setdefault(p.GetNetname(),[]).append(p)
        broken={}
        for net,pads in sorted(netpads.items()):
            if net.startswith("unconnected") or not net or len(pads)<2: continue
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
                    if find(i)!=find(j) and pp[j] in hits: union(i,j)
            nis=len(set(find(i) for i in range(len(pads))))
            if nis>1: broken[net]=(nis,len(pads))
        return broken

if __name__=="__main__":
    print("boardedit toolkit ready")
