"""Place the daughterboard from its KiCad XML netlist."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import pcbnew as p

board=p.BOARD()
libroot=Path('E:/Program Files/KiCad/10.0/share/kicad/footprints')
tree=ET.parse(sys.argv[1])
placement={
    'J1': (13.5,3.725,180,False),
    'J2': (13.5,12.35,180,True),
    'D1': (5.8,7.6,0,False),
    'D2': (7.0,10,180,False),
    'D3': (19.0,11.4,0,False),
    'R1': (5.0,11.9,0,False),
    'R2': (22.0,11.9,180,False),
    'F1': (22.0,9.1,0,False),
}
parts={}
for comp in tree.findall('./components/comp'):
    ref=comp.attrib['ref']
    lib,name=comp.findtext('footprint').split(':')
    path={'Navigator':Path('../Navigator.pretty').resolve(),'Tail':Path('Tail.pretty').resolve()}.get(lib,libroot/f'{lib}.pretty')
    fp=p.FootprintLoad(str(path),name)
    if not fp:
        raise RuntimeError(f'Missing footprint {lib}:{name}')
    fp.SetFPID(p.LIB_ID(lib,name))
    fp.SetReference(ref)
    fp.SetValue(comp.findtext('value'))
    fp.SetPath(p.KIID_PATH('/'+comp.findtext('tstamps')))
    x,y,angle,bottom=placement[ref]
    fp.SetPosition(p.VECTOR2I_MM(x,y))
    board.Add(fp)
    if bottom:
        fp.Flip(fp.GetPosition(),p.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientationDegrees(angle)
    fp.Reference().SetLayer(p.B_Fab if bottom else p.F_Fab)
    fp.Value().SetLayer(p.B_Fab if bottom else p.F_Fab)

    parts[ref]=fp

for net in tree.findall('./nets/net'):
    item=p.NETINFO_ITEM(board,net.attrib['name'])
    board.Add(item)
    for node in net:
        for pad in parts[node.attrib['ref']].Pads():
            if pad.GetNumber()==node.attrib['pin']:
                pad.SetNet(item)
                pad.SetPinFunction(node.get('pinfunction',''))
                pad.SetPinType(node.get('pintype',''))

def edge(a,b):
    shape=p.PCB_SHAPE(board)
    shape.SetShape(p.SHAPE_T_SEGMENT)
    shape.SetStart(p.VECTOR2I_MM(*a))
    shape.SetEnd(p.VECTOR2I_MM(*b))
    shape.SetLayer(p.Edge_Cuts)
    shape.SetWidth(p.FromMM(.05))
    board.Add(shape)

# Lead-in corner chamfers keep the module within the housing pocket.
outline=[(1.4,0),(25.6,0),(27,1.4),(27,14.1),(25.6,15.5),(1.4,15.5),(0,14.1),(0,1.4)]
for a,b in zip(outline,outline[1:]+outline[:1]):
    edge(a,b)
for i,x in enumerate((2.5,24.5),1):
    hole=p.FootprintLoad(str(libroot/'MountingHole.pretty'),'MountingHole_2.2mm_M2')
    hole.SetReference(f'H{i}')
    hole.SetFPID(p.LIB_ID('MountingHole','MountingHole_2.2mm_M2'))
    hole.SetPosition(p.VECTOR2I_MM(x,4.8))
    hole.SetAttributes(hole.GetAttributes()|p.FP_BOARD_ONLY)
    hole.Reference().SetLayer(p.F_Fab)
    hole.Value().SetLayer(p.F_Fab)
    board.Add(hole)
p.SaveBoard('tail_usb.kicad_pcb',board)







