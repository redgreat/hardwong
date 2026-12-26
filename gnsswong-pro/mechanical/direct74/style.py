from pathlib import Path
p=Path('index.html')
s=Path('../revb74/index.html').read_text('utf8').replace('decal(-6,24.66','decal(0,24.66').replace('REV B　/　74 MM','NAV 74　/　结构试排').replace("['bezel','graphic','lens','seal']","['bezel','graphic','lens','seal','nav']").replace("g=='graphic'?62","g=='nav'?47:g=='graphic'?62").replace('225:157','240:161')
s=s[:s.index("decal(0,-12,")]+"""
decal(0,-6.7,14.44,48,6,p=>{p.textAlign='center';p.fillStyle='#e5edef';p.font='bold 3.8px Arial';p.fillText('GNSSWONG',19,4.3);p.fillStyle='#ff9140';p.font='bold 3.3px Arial';p.fillText('PRO',36.5,4.2)},'graphic')
decal(-24,-25,15.65,12,8,p=>{p.fillStyle='#f4f9fa';for(let i=0;i<3;i++)p.fillRect(3.1,1.75+i*1.9,5.8,.62)},'nav')
decal(24,-25,15.65,12,8,p=>{p.strokeStyle='#f4f9fa';p.lineWidth=.65;p.beginPath();p.moveTo(4.9,1.3);p.lineTo(3,3.2);p.lineTo(4.9,5.1);p.moveTo(3,3.2);p.lineTo(7.2,3.2);p.bezierCurveTo(9.5,3.2,9.5,6.5,7.2,6.5);p.lineTo(5,6.5);p.stroke()},'nav')
decal(0,-25,15.24,18,18,p=>{p.translate(9,9);p.fillStyle='#d2dadd';for(let i=0;i<4;i++){p.beginPath();p.moveTo(0,-8.25);p.lineTo(1.2,-6.65);p.lineTo(-1.2,-6.65);p.fill();p.rotate(Math.PI/2)}},'nav')
decal(0,-25,16.4,7,7,p=>{p.fillStyle='#301b10';p.font='bold 2.5px Arial';p.textAlign='center';p.fillText('OK',3.5,4.4)},'nav')
decal(0,-38.7,14.47,30,3,p=>{p.fillStyle='#b9c7c8';p.font='bold 1.7px monospace';p.textAlign='center';p.fillText('M U L T I   B A N D',15,2)},'graphic')
""" + s[s.index('let mode,rx'):]
s=s.replace("['tray','bond','graphic','pad','antpad']","['tray','bond','graphic','pad','antpad','art']").replace("m=='rear'?Math.PI","m=='rear'?Math.PI:m=='tail'?.34").replace("rx=m=='hero'?-.27","rx=m=='tail'?1.05:m=='hero'?-.27").replace("rear:'背仓'","rear:'背仓',tail:'机尾 LTE'").replace("m=='rear'&&","(m=='rear'||m=='tail')&&")
p.write_text(s,'utf8')
p=Path('bundle.py');p.write_text(Path('../revb74/bundle.py').read_text('utf8').replace("p('board.stl'),","p('board.stl'),p('stl/tailLTE.stl'),p('front.png'),p('tail.png'),").replace("with ZipFile('GNSSWong74-print.zip','w'","if not p('README.md').exists():quit()\nwith ZipFile('GNSSWong74-print.zip','w'"),'utf8')
