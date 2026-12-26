from pathlib import Path as P
src=P('../../enclosure/source')
s=(src/'layout.py').read_text()
s=s.replace('111.8,12,-3.1,55,65','43,18,-10.5,65,55').replace('111.8,12,6.4,55,65','43,18,-1,65,55')
s=s[:s.index(" rect('OEM tail")]+""" x,y,z=61.5,18,14.4
 rect('OEM tail open',x-12.5,y+20.5,z+.02,12.5,19,.28,'e59127',3)
 for j in range(18):rect('LCD '+str(j+1),x-12.5,y+21.2+j,z,3,.6,.02,'ffda70',3)
 rect('COG',x,y,z,49.5,60,5.6,'203644',3)
 rect('AA',x+3.94,y+4.03,z+5.6,34.62,51.94,.01,'bccf87',3)
"""
P('layout.py').write_text(s)
s=(src/'step.py').read_text()
s=s[:s.index('from OCP.StlAPI')]+s[s.index('other=group'):]
s=s.replace("read('final27.step')","read('../../enclosure/source/final27.step')").replace('groups=[rear,[],[stl("deck")],[],[],[],[]]','groups=[[] for _ in range(7)]').replace(';lid=group([lid]+groups[6])','').replace('group(rear),pcb,other,battery,lcd,ant,switch,lid','pcb,other,battery,lcd,ant').replace('GNSSWong-R9.step','GNSSWong-screen-fit.step')
P('step.py').write_text(s)
s=(src/'assemble.py').read_text()
s=s[:s.index('for j,((tag,c)')]+s[s.index('import layout'):]
s=s[:s.index('for name,c,g')]+s[s.index('def write(exp)'):]
s=s.replace("open('plug.json')","open('../../enclosure/source/plug.json')").replace("list(range(7))","list(range(4))").replace("'01 Rear shell','02 KiCad PCB','03 Battery','04 COG','05 GNSS','06 Latch','07 Clear lid'","'PCB','955565','COG','GNSS'").replace("doc['nodes'][part]","doc['nodes'][part-1]").replace('[85,15,43]','[56,11,42]').replace('[0,27,27,53,52,69,91]','[0,0,-25,29,29,0,0]')
P('assemble.py').write_text(s)
