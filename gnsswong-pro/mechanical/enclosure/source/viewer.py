from pathlib import Path
import base64
d=Path('../assembly')
s=Path('view27.txt').read_text('utf8').replace('R0.4','R0.9').replace('158.14 × 82','178.14 × 87.5').replace('43.7 mm','42 mm').replace('154 × 82 × 36','174 × 85.5 × 42').replace('0,22,44,68,49,52,90','0,27,27,53,52,69,91').replace('后壳与键柱','后壳与侧键').replace('enabled[i]=true','enabled[i]=el.firstChild.checked=true').replace('list.push({i,vao','list.push({body:d.nodes[idx].name.startsWith("ADFGP"),i,vao').replace('if(!enabled[q.i])','if(!enabled[q.i]||(wires&&q.body))').replace('let list=[]','let wires=false;let list=[]').replace('<button id="home">','<button id="wires">查看接线</button><button id="home">').replace('onresize=()=>',"""$('wires').onclick=()=>{
 wires=!wires;$('wires').textContent=wires?'恢复装配':'查看接线';
 document.querySelectorAll('#layers input').forEach((el,i)=>enabled[i]=el.checked=!wires||![0,2,5,6].includes(i));
 $('spread').value=0;a=0;b=1.35;zoom=1;draw()
};
onresize=()=>""")
(d/'assembly.html').write_text(s.replace('955565 电池','电池与托板').replace('value="36"','value="0"').replace('GLBDATA',base64.b64encode((d/'assembly.glb').read_bytes()).decode()),'utf8')

