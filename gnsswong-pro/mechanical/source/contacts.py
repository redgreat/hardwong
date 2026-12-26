import pcbnew as p
b=p.LoadBoard('test_route.kicad_pcb')
z=b.FindFootprintByReference('J8')
for i in range(1,19):
 a=z.FindPadByNumber(str(i));x,y=a.GetPosition()
 assert abs(y/1e6-(49.1-i))<1e-5
 if i in [4,5,6,17,18]:print(i,x/1e6,y/1e6,a.GetNetname())
 else:assert a.GetNetname().startswith('unconnected-')
