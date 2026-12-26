import pcbnew as p
b=p.LoadBoard('power_rev.kicad_pcb')
for z in b.Zones():
 if z.GetNetname() not in ('GND','/LTE_3V8'):continue
 pl=z.GetFilledPolysList(z.GetLayer());print(z.GetZoneName(),pl.OutlineCount())
 if z.GetNetname()=='GND':continue
 for j in range(pl.OutlineCount()):
  print(j,[p.ToMM(t.GetStart()) for t in b.GetTracks() if isinstance(t,p.PCB_VIA) and t.GetNetname()==z.GetNetname() and pl.Contains(t.GetStart(),j)])
