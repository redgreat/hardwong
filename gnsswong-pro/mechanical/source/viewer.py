from pathlib import Path
import base64
d=Path('out')
s=Path('view27.txt').read_text('utf8').replace('R0.4','R0.7').replace('158.14 × 82','169.14 × 82').replace('43.7 mm','55.7 mm').replace('154 × 82 × 36','165 × 82 × 48').replace('0,22,44,68,49,52,90','0,42,16,68,68,62,98').replace('后壳与键柱','后壳与侧键').replace('enabled[i]=true','enabled[i]=el.firstChild.checked=i!==6').replace('list.push({i,vao','list.push({body:d.nodes[idx].name.startsWith("ADFGP"),i,vao').replace('if(!enabled[q.i])','if(!enabled[q.i]||(wires&&q.body))').replace('let list=[]','let wires=false;let list=[]').replace('<button id="home">','<button id="wires">查看接线</button><button id="home">').replace('onresize=()=>',"""$('wires').onclick=()=>{
 wires=!wires;$('wires').textContent=wires?'恢复装配':'查看接线';
 document.querySelectorAll('#layers input').forEach((el,i)=>enabled[i]=el.checked=i!==6&&(!wires||![0,2,5].includes(i)));
 $('spread').value=0;a=0;b=1.35;zoom=1;draw()
};
onresize=()=>""")
(d/'assembly.html').write_text(s.replace('GLBDATA',base64.b64encode((d/'assembly.glb').read_bytes()).decode()),'utf8')

