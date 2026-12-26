import pcbnew as p,math,collections,heapq
b=p.LoadBoard('power_rev.kicad_pcb')
layers=[b.GetLayerID(n) for n in ['F.Cu']+['In%d.Cu'%k for k in range(1,7)]+['B.Cu']]
def xy(a):return tuple(p.ToMM(a))
def solve(net):
 ts=[t for t in b.GetTracks() if t.GetNetname().strip('/')==net]
 pads=[(f.GetReference(),a) for f in b.GetFootprints() for a in f.Pads() if a.GetNetname().strip('/')==net]
 pts=collections.defaultdict(list);seg=[];graph=collections.defaultdict(list)
 def edge(x,y,w):
  graph[x].append((y,w));graph[y].append((x,w))
 for t in ts:
  if isinstance(t,p.PCB_VIA):
   n=xy(t.GetStart())
   for l in layers:
    if t.IsOnLayer(l):
     pts[l].append(n);edge((n,l),(n,-1),0)
  else:
   l=t.GetLayer();x,y=xy(t.GetStart()),xy(t.GetEnd());pts[l].extend([x,y]);seg.append((l,x,y))
 for ref,a in pads:
  for u in set(pts[a.GetParentFootprint().GetLayer()]):
   if a.HitTest(p.VECTOR2I_MM(*u)):edge(ref,(u,a.GetParentFootprint().GetLayer()),0)
 for l,x,y in seg:
  dx,dy=y[0]-x[0],y[1]-x[1];length=math.hypot(dx,dy)
  if length==0:continue
  for u in set(pts[l]):
   k=max(0,min(length,((u[0]-x[0])*dx+(u[1]-x[1])*dy)/length))
   if math.dist(u,(x[0]+dx*k/length,x[1]+dy*k/length))<.065:
    edge((x,l),(u,l),k);edge((u,l),(y,l),length-k)
 start,end=next((a,c) for a,c in [('U16','U30'),('U16','U31'),('U16','U28'),('U30','U17'),('U31','U17'),('U28','J11')] if {a,c}<={r for r,_ in pads})
 q=[(0,0,start,0)];seen=set();idx=0
 while q:
  d,_,x,v=heapq.heappop(q)
  if x in seen:continue
  seen.add(x)
  if x==end:return round(d,2),v
  for u,w in graph[x]:
   idx+=1;heapq.heappush(q,(d+w,idx,u,v+int(isinstance(u,tuple) and u[1]==-1)))
 return 'check',len(ts)
for n in 'EMMC_CK EMMC_CMD EMMC_D0 EMMC_D1 EMMC_D2 EMMC_D3 SD_SCK SD_CS SD_MISO SD_MOSI'.split():print(n,solve(n),solve(n+'_D'))

