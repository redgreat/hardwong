from pathlib import Path as P
import base64,re
s=P('../../enclosure/source/view27.txt').read_text('utf8')
s=re.sub('<header>.*?</header>','<header><b>GNSSWong Pro</b>　前置九键 / 短尾试装　·　J8 垫高 0.8 mm 待验证</header>',s)
s=re.sub(r"of \[.后壳.*?\.entries","of ['八层主板','电池与预留','COG 与排线','GNSS 与同轴','九键板'].entries",s)
s=s.replace('[0,22,44,68,49,52,90][q.i]-45','[0,-25,29,-30,30][q.i]').replace('1.35*w/195,1.48*h/(121+77*t)','w/102,h/(96+50*t)').replace('a=-.38,b=.72','a=-1.57,b=1.35').replace('-.38,.72,36','-1.57,1.35,0').replace("front',0","front',-Math.PI/2").replace("back',0","back',Math.PI/2").replace('value="36"','value="0"')
s=re.sub('<title>.*?</title>','<title>GNSSWong Pro · 九键试装</title>',s)
P('../assembly.html').write_text(s.replace('GLBDATA',base64.b64encode(P('../assembly.glb').read_bytes()).decode()),'utf8')
