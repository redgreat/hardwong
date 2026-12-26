from pathlib import Path
import sys
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle,FancyBboxPatch
from matplotlib.font_manager import FontProperties
from matplotlib.backends.backend_pdf import PdfPages
D=Path(sys.argv[1])
mpl.rcParams['pdf.fonttype']=42
ink='#163448';teal='#007970';blue='#4479a0';orange='#bc572d';light='#e6eff3'
def sheet(num,title,sub):
 global f,a
 f=plt.figure(figsize=(14,9));a=f.add_axes([0,0,1,1]);a.set_xlim(0,252);a.set_ylim(162,0);a.axis('off')
 tx(11,9,'GNSSWong Pro    /    MECHANICAL     +     A'+str(num),10,teal,1)
 tx(11,18,title,20,ink,1);tx(11,26,sub,10)
 tx(241,10,'R0.7    •    1+6+1    /    mm',10,blue,0,'right')
 line(11,151,241,151);tx(11,156,'装配研究稿     /     尺寸按标注读取，请勿量图开模。壳壁通常为 2 mm，未完成密封设计。',9,blue);tx(241,156,f'{num}  /  3',9,ink,1,'right')
def tx(x,y,s,size=10,c=ink,b=0,al='left'):
 a.text(x,y,s,fontsize=size,color=c,ha=al,va='center',fontproperties=FontProperties(fname='C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc'),linespacing=1.55)
def line(x,y,u,v,c='#b2c6d0',ls='-'):a.plot([x,u],[y,v],c=c,ls=ls,lw=.85)
def rect(x,y,w,h,col,ec='none',lw=1):a.add_patch(Rectangle((x,y),w,h,facecolor=col,edgecolor=ec,lw=lw))
def dim(x,y,u,v,t):
 a.annotate('',(x,y),(u,v),arrowprops={'arrowstyle':'<->','lw':.8,'color':blue})
 tx((x+u)/2 if y==v else x-1,(y+v)/2-2.4 if y==v else (y+v)/2,t,9,blue,1,'center' if y==v else 'right')
def note(y,h,s):
 tx(181,y,h,11,teal,1);tx(181,y+9,s,9)
def save(n):
 pdf.savefig(f);f.savefig(D/f'fit-{n}.png',dpi=135);plt.close(f)
with PdfPages(D/'GNSSWong-Pro-fit.pdf') as pdf:

 sheet(1,'背置电池与直插屏幕    /    正视投影','左端朝天。原主板坐标加 (8, 6) 得图上坐标。蓝色虚线为背置电池，侧键从图下方按入。')
 X,Y=11,43
 dim(X,38,X+165,38,'165')
 for x,y,w,h in [(0,0,57,82),(57,0,52,68),(109,0,56,78),(62,68,47,8)]:rect(X+x,Y+y,w,h,light)
 rect(X+8,Y+6,100,58,'#cbe8df',teal)
 rect(X+5,Y+19,50,50,'#efdebc',ink)
 tx(X+30,Y+43,'GNSS',14,ink,1,'center')
 a.add_patch(Circle((X+78,Y+40),9,fc=ink));tx(X+78,Y+40,'SW7',10,'white',1,'center')
 rect(X+96.94,Y+34,5.25,23.2,blue)
 rect(X+99.19,Y+36.1,12.5,19,'#ffbc60')
 rect(X+111.69,Y+15.6,49.5,60,ink)
 rect(X+115.63,Y+19.63,34.62,51.94,'#c5d7a0')
 tx(X+133,Y+46,'COG',12,ink,1,'center')
 a.add_patch(Rectangle((X+65,Y+18),65,55,fill=False,edgecolor=blue,linestyle='--',lw=1.3))
 for i in range(6):rect(X+40.2+11.5*i,Y+68,7.2,1.5,orange)
 rect(X+25.8,Y+68,15.2,1.5,teal)
 note(40,'01   八层板','100 × 58，位置保持不变。\n侧壁在键区收至 Y 68。')
 note(64,'02   原厂排线','原长 12.5。J8 朝右开口，\n屏尾向左插，露铜朝主板。')
 note(88,'03   电池后移','955565 放入独立背仓。\n装壳后复测天线与热影响。')
 note(112,'04   外包络','主体 165 × 82 × 48。\n含突出件 169.14 × 82 × 55.7。')
 tx(12,138,'外包络取各方向极值，屏幕段采用下沉前窗。天线罩和电池仓在侧键附近仍有外伸。',10,orange)
 save(1)
 sheet(2,'高度与侧键    /    沿长度方向投影','基准 Z 0 沿用上一版，电池仓向负 Z 扩展。部件投影包含不同 Y 位置。')
 def bar(x,z,w,h,c):rect(12+x,111-z*1.35-h*1.35,w,h*1.35,c)
 for x,z,w,h,c in [(0,1.6,165,.4,ink),(8,7.5,100,1.6,teal),(5,15.7,50,17.3,'#e6ca91'),(65,-9.5,65,9.5,blue),(65,0,65,1.5,'#ffba87'),(62,-12,71,2,ink),(0,34,107,2,ink),(107,17.5,58,2,ink),(111.69,10.35,49.5,5.6,'#c5d7a0'),(97,9.1,5.2,1.9,blue),(99.19,10.35,12.5,.3,orange),(69.25,15.9,17.5,27.8,ink)]:bar(x,z,w,h,c)
 tx(42,78,'GNSS',12,ink,1,'center');tx(110,118,'955565',10,'white',1,'center');tx(90,69,'SW7',10,'white',1,'center')
 note(40,'01   屏幕','底面 Z 10.35，顶面 15.95。\n前盖内侧 17.5，名义差 1.55。')
 note(64,'02   背仓','电芯厚 9.5，膨胀区 1.5。\n到隔板仅余 0.1，须加裕量。')
 note(88,'03   侧键','直推杆由 18.45 缩至 4.45。\n空行程 0.15，待实配。')
 note(112,'04   USB','插口 Y 64，外壁 Y 68。\n插头和密封胶塞需打样。')
 tx(12,138,'隔板当前厚 0.4，需结合刚度、支柱、绝缘和电芯公差重新定厚。图中电池与开关引线未建模。',10,orange)
 save(2)
 sheet(3,'J8 插接方向    /    顶视放大','右侧为原厂 COG，左侧为 Molex 座。按屏厂图顺序，排线从右向左平插，触点在背面。')
 rect(21,37,34,102,blue);rect(111,37,48,102,ink);rect(37,42,74,90,'#ffbc60')
 for j in range(18):
  y=46.5+j*4.76;rect(37,y-1.2,18,2.4,'#ad5e2b')
  tx(34,y,str(18-j),8,'white',1,'right');tx(59,y,str(j+1),8,ink)
  if j+1 in [1,2,13,14,15]:tx(76,y,{1:'MOSI',2:'SCK',13:'CS',14:'GND',15:'3V3'}[j+1],8,ink,1)
 tx(134,88,'COG',14,'white',1,'center')
 note(40,'01   引脚方向','左列为插座焊盘编号。\n右列为屏尾触点编号。')
 note(64,'02   固定参数','18 针，节距 1，宽 19。\n插入端厚 0.30 ± 0.05。')
 note(88,'03   暂设尺寸','插入深度 3，触点 Z 10.35。\n需核对原厂座图及样品。')
 note(112,'04   装配','先解锁插座，插入并锁紧。\n检查背光引线和开盖空间。')
 save(3)
