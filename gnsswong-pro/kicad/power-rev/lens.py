import pcbnew as p,collections
b=p.LoadBoard('power_rev.kicad_pcb')
d=collections.defaultdict(float)
for t in b.GetTracks():
 n=t.GetNetname().strip('/')
 if n.startswith(('EMMC','SD_','SDMMC')) and not isinstance(t,p.PCB_VIA):d[n]+=t.GetLength()/1e6
print({k:round(v,2) for k,v in sorted(d.items())})
