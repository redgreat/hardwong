from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
p=Path
s=p('index.html').read_text('utf8')
s=s.replace('src="../landscape/three.min.js">','>\n/*'+p('../landscape/LICENSE-three.txt').read_text('utf8')+'*/\n'+p('../landscape/three.min.js').read_text('utf8')+'\n').replace('src="mesh.js">','>'+p('mesh.js').read_text())
p('GNSSWong74.html').write_text(s,'utf8')
if not p('README.md').exists():quit()
with ZipFile('GNSSWong74-print.zip','w',ZIP_DEFLATED) as z:
 for path in [p('GNSSWong74.scad'),p('board.stl'),p('stl/tailLTE.stl'),p('front.png'),p('tail.png'),p('README.md'),p('hero.png'),p('rear.png'),p('open.png'),p('GNSSWong74.html'),*p('print').glob('*.3mf')]:z.write(path)
with ZipFile('GNSSWong74-print.zip') as z:assert not z.testzip()
