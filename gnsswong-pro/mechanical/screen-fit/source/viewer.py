from pathlib import Path as P
import base64
s=P('../../enclosure/source/view27.txt').read_text('utf8')
s=s[:s.index('<header>')]+"""<header><b>GNSSWong Pro　<small>屏幕试排 · 无外壳</small></b><small>原厂短尾 12.5 mm　·　J8 保持原位　·　未插接</small></header>
<div id="layers"></div><div id="err"></div>
<aside><b>屏幕位置</b><button id="preferred">靠近天线</button><button id="middle">主板正中心</button><button id="old">原侧置位置</button>
<label>纵向 X　<span id="xx"></span><br><input type="range" min="30" max="112" step=".01" id="sx" value="61.5"></label>
<label>横向 Y　<span id="yy"></span><br><input type="range" min="4" max="22" step=".1" id="sy" value="18"></label>
<div id="status"></div></aside>
<footer><button id="home">立体</button><button id="front">手持正面</button><button id="back">背面</button><button id="side">侧面</button><label>分解 <input type="range" id="spread" value="0" min="0" max="100"></label><small>拖动旋转　滚轮缩放</small></footer>
<style>aside{position:absolute;right:3%;top:16%;width:188px;display:grid;gap:9px}aside label{line-height:1.7}aside b{font-size:16px}#status{line-height:1.8;color:#a24918;font-size:13px}#preferred{background:#006b65;color:white}@media(max-width:800px){aside{top:28%;width:130px;font-size:11px;gap:3px}aside input{width:103px}}</style>
"""+s[s.index('<script>'):]
s=s.replace("['后壳与键柱','八层主板','955565 电池','COG 屏幕','Taoglas 天线','APEM 自锁键','前盖']","['八层主板','背置电池','COG 屏幕','陶瓷天线与同轴线']")
s=s.replace('uniform float lift','uniform vec2 shift;uniform float lift').replace('v.y+=lift','v.xz+=shift;v.y+=lift').replace('let list=[]','let list=[]').replace('a=-.38,b=.72','a=-1.19,b=1.05')
s=s.replace('function draw(){',"""function draw(){
 let x=+$('sx').value,y=+$('sy').value;
 $('xx').textContent=x.toFixed(2);$('yy').textContent=y.toFixed(1);
 let msg=x<55?'屏幕与陶瓷天线相交':x<60.2?'短尾接近或碰到同轴线':x<67.5?'短尾位于天线下方':'短尾已避开天线投影';
 if(y<17)msg+=' · 进入无线天线投影';
 $('status').innerHTML='屏体投影覆盖率 '+(100*Math.max(0,Math.min(108,x+49.5)-x)*Math.max(0,Math.min(64,y+60)-Math.max(6,y))/2970).toFixed(1)+'%<br>'+msg;
""")
s=s.replace('1.35*w/195,1.48*h/(121+77*t)','w/192,h/(169+65*t)').replace('g.uniform1f(L,([0,22,44,68,49,52,90][q.i]-45)*t);',"""g.uniform2f(U('shift'),q.i===2?x-61.5:0,q.i===2?y-18:0);g.uniform1f(L,[0,-25,29,29][q.i]*t);""")
s=s.replace('onresize=()=>',"""for(let [id,x,y] of [['preferred',61.5,18],['middle',33.25,5],['old',111.69,15.6]])$(id).onclick=()=>{$('sx').value=x;$('sy').value=y;$('spread').value=0;draw()};
$('sx').oninput=$('sy').oninput=draw;
onresize=()=>""").replace("['home',-.38,.72,36]","['home',-1.19,1.05,0]").replace("['front',0,Math.PI/2","['front',-Math.PI/2,Math.PI/2").replace("['back',0,-Math.PI/2","['back',Math.PI/2,-Math.PI/2")
P('../screen.html').write_text(s.replace('GLBDATA',base64.b64encode(P('../assembly.glb').read_bytes()).decode()),'utf8')
