from pathlib import Path
import re
from uuid import uuid4

LIB = Path('E:/Program Files/KiCad/10.0/share/kicad/symbols')
root = uuid4()
symbols = {}
items = []

def block(text, start):
    depth = 0
    for token in re.finditer(r'"(?:\\.|[^"\\])*"|[()]', text[start:]):
        if token[0] == '(':
            depth += 1
        elif token[0] == ')':
            depth -= 1
            if depth == 0:
                return text[start:start+token.end()]
    raise ValueError('Unbalanced block')

def place(lib, ref, value, at, nets, footprint=None):
    library, name = lib.split(':')
    if lib not in symbols:
        libdir=Path('../power-rev') if library=='Navigator' else LIB
        text = (libdir/f'{library}.kicad_sym').read_text(encoding='utf8')
        sym = block(text, text.index(f'\n\t(symbol "{name}"')+2)
        symbols[lib] = sym.replace(f'(symbol "{name}"',f'(symbol "{lib}"',1)
    x,y = at
    effects = '(effects (font (size 1.27 1.27)))'
    prop = [f'(property "Reference" "{ref}" (at {x} {y-7.62} 0) {effects})',
            f'(property "Value" "{value}" (at {x} {y-5.08} 0) {effects})']
    if footprint:
        prop.append(f'(property "Footprint" "{footprint}" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    items.append(f'(symbol (lib_id "{lib}") (at {x} {y} 0) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid "{uuid4()}") {" ".join(prop)} (instances (project "tail_usb" (path "/{root}" (reference "{ref}") (unit 1)))))')
    for p in re.finditer(r'\(pin\s+\w+\s+\w+\s+\(at\s+([\d.-]+)\s+([\d.-]+)\s+(\d+)',symbols[lib]):
        pin=block(symbols[lib],p.start())
        n=re.search(r'\(number "([^"]+)"',pin)[1]
        px,py=round(x+float(p[1]),4),round(y-float(p[2]),4)
        net=nets[n]
        if net is None:
            items.append(f'(no_connect (at {px} {py}) (uuid "{uuid4()}"))')
            continue
        dx,dy={0:(-7.62,0),180:(7.62,0),90:(0,5.08),270:(0,-5.08)}[int(p[3])]
        ex,ey=round(px+dx,4),round(py+dy,4)
        items.append(f'(wire (pts (xy {px} {py}) (xy {ex} {ey})) (stroke (width 0) (type default)) (uuid "{uuid4()}"))')
        angle,align=(0,'left') if dx>=0 else (180,'right')
        if not dx: angle,align=(90,'left') if dy<0 else (270,'right')
        items.append(f'(label "{net}" (at {ex} {ey} {angle}) (effects (font (size 1.27 1.27)) (justify {align} bottom)) (uuid "{uuid4()}"))')

place('Navigator:USB4105_PowerSink','J1','USB-C 5 V',(40.64,55.88),
      {'A1':'GND','A4':'VBUS_IN','A5':'CC1','A9':'VBUS_IN','A12':'GND','B1':'GND','B4':'VBUS_IN','B5':'CC2','B9':'VBUS_IN','B12':'GND','SH':'GND'},
      'Navigator:GCT_USB4105_OuterPadCornerRelief')
for ref,net,y in [('R1','CC1',50.8),('R2','CC2',76.2)]:
    place('Device:R',ref,'5.1k 1%',(96.52,y),{'1':net,'2':'GND'},'Resistor_SMD:R_0402_1005Metric')
place('Device:Polyfuse','F1','1206L050/15YR',(142.24,50.8),{'1':'VBUS_IN','2':'USB_5V'},'Fuse:Fuse_1206_3216Metric')
for ref,net,x in [('D1','VBUS_IN',114.3),('D2','CC1',144.78),('D3','CC2',175.26)]:
    place('Device:D_TVS',ref,'TPD1E10B06DYA',(x,91.44),{'1':'GND','2':net},'Diode_SMD:D_SOD-523')
place('Connector_Generic:Conn_01x10','J2','FH12-10S-0.5SH',(231.14,58.42),
      {str(i):'GND' if i<=4 else 'USB_5V' if i>=7 else None for i in range(1,11)},
      'Tail:Hirose_FH12_10_Tail')
for i,net in enumerate(('VBUS_IN','GND')):
    place('power:PWR_FLAG',f'#FLG0{i+1}','PWR_FLAG',(193.04,50.8+25.4*i),{'1':net})
Path('tail_usb.kicad_sch').write_text(f'(kicad_sch (version 20250114) (generator "eeschema") (uuid "{root}") (paper "A4") (title_block (title "GNSSWong Pro USB-C daughterboard")) (lib_symbols {" ".join(symbols.values())}) {" ".join(items)})\n',encoding='utf8')





