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
 tx(241,10,'R0.6    •    1+6+1    /    mm',10,blue,0,'right')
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
 sheet(1,'整机布局    /    左侧天线，右侧显示与电池','从屏幕面观察。壳体左上角为原点，X 向右、Y 向下。虚线表示下层 PCB。图下缘为手持时的左侧键。')
 X,Y=17,43
 dim(X,38,X+154,38,'154');dim(13,Y,13,Y+82,'82')
 rect(X,Y,154,82,light,ink);rect(X+2,Y+2,150,78,'white')
 rect(X+8,Y+6,100,58,'#e2f3eb')
 rect(X+8+30,Y+6,50,11,'#fce7d9');rect(X+89,Y+6,19,10.05,'#fce7d9')
 tx(X+58,Y+11,'LTE 天线区',8,orange,1,'center');tx(X+98,Y+11,'BLE',8,orange,1,'center')
 rect(X-4.14,Y+15,15,6,'#dfb558');tx(X+7,Y+11,'J6',8)
 rect(X+5,Y+19,50,50,'#b39453',ink);rect(X+10,Y+24,40,40,'#f3e6c7')
 tx(X+30,Y+38,'GNSS',14,ink,1,'center');tx(X+30,Y+45,'50 × 50 × 17.3',10,ink,0,'center')
 tx(X+30,Y+55,'J12  下接同轴',8,ink,0,'center')
 rect(X+59,Y+19,65,55,'#759dbc');rect(X+69,Y+18,49.5,60,ink)
 rect(X+72.94,Y+22.03,34.62,51.94,'#c5d7a0')
 tx(X+90.25,Y+44,'160 × 240',11,ink,1,'center');tx(X+90.25,Y+51,'COG  /  49.5 × 60',7,ink,0,'center')
 rect(X+56.5,Y+38.5,12.5,19,'#eeba6a');tx(X+62.75,Y+48,'FPC',8)
 a.add_patch(Rectangle((X+8,Y+6),100,58,fill=False,edgecolor=teal,linestyle='--',lw=1.2))
 for x,y in [(2.3,2.3),(97.7,2.3),(18.425,55.1),(97.8,48.45)]:a.add_patch(Circle((X+8+x,Y+6+y),.8,fc='white',ec=teal))
 for r,c in [(8.75,ink),(6,orange)]:a.add_patch(Circle((X+138,Y+44),r,fc=c))
 tx(X+138,Y+57,'SW7',9,ink,1,'center')
 tx(X+30,Y+76,'ADFGP.50A',9,ink,1,'center');tx(X+105,Y+11,'955565 在屏幕后',8,blue,1,'center')
 note(40,'01   壳体基准','建议 154 × 82 × 36，不含突出物。\nSMA 左伸约 4.14，开关外凸约 7.7。')
 note(63,'02   天线与电池','平面投影间隔 4，未验证射频隔离。\n天线上方只留无金属塑料窗。')
 note(86,'03   必改的屏幕连接','J8 中心 (58,58)，原排线宽 19。\n原尾 (56.5,48) 无法直插。')
 note(109,'04   屏幕逆时针转 90°','排线向左出，避开 BLE 与 LTE 区。\n保持原厂尾长，当前未接入 J8。')
 tx(17,135,'侧键中心    Y = 82.75       X = 43.8   /   55.3   /   66.8   /   78.3   /   89.8   /   101.3',10,ink,1)
 tx(17,143,'USB 凹仓口宽 14，高 7.5，深约 18。闭盖密封待验证。microSD 开盖维护。',9,orange)
 for x in [43.8,55.3,66.8,78.3,89.8,101.3]:rect(X+x-3.6,Y+82,7.2,1.5,orange)
 rect(X+25.8,Y+82,15.2,1.5,teal)
 save(1)
 sheet(2,'壳体厚度    /    分仓剖面与装配余量','示意剖面经过开关中心 Y = 44。Z 从后壳外面向屏幕方向增大。虚线为内壁，厚度方向放大显示。')
 X=17
 def bar(x,z,w,h,c):rect(X+x,103-1.8*(z+h),w,1.8*h,c)
 bar(0,0,154,2,ink);bar(0,34,154,2,ink);bar(0,2,2,32,ink);bar(152,2,2,32,ink)
 bar(8,7.5,100,1.6,teal);bar(8,3.075,100,4.425,'#dfece9');bar(8,9.1,100,3.635,'#dfece9')
 bar(5,15.7,50,17.3,'#efd69d');bar(59,15,65,9.5,'#95b9d2');bar(59,24.5,65,1.5,'#f8c99e');bar(69,26.5,49.5,5.6,'#a8c984')
 bar(132.1,15.9,11.8,16.4,grey:='#557087');bar(130,30,16,2.3,grey);bar(131.2,32.3,13.6,4.2,grey);bar(129.25,36.5,17.5,5,grey);bar(132,41.5,12,2.2,orange)
 for x,z,t in [(30,24,'GNSS    17.3'),(91.5,19.7,'955565    9.5'),(91.5,29.3,'COG    5.6')]:tx(X+x,103-1.8*z,t,10,ink,1,'center')
 tx(X+138,65,'SW7',9,'white',1,'center');tx(X+58,88.1,'PCB   1.6',7,'white',1,'center');dim(13,38.2,13,103,'36')
 note(40,'天线顶面 Z 33','距前壳内壁 1.0。预留非金属支架，\n100 mm 同轴线须安排绕线及固定。')
 note(64,'屏幕顶面 Z 32.1','至前壁 1.9，留给光学贴合与垫片。\n电池鼓胀预留 1.5，需电芯厂复核。')
 note(88,'开关安装','D 孔 Ø13.6，削平宽 12.90。\n压紧面 3.7，垫片暂按 0.5。')
 tx(17,112,'结构评审重点',11,teal,1)
 tx(17,120,'01   已加载的板上模型占 Z 3.075～12.735；至后壳内壁最小 1.075，至电池底面 2.265。',10)
 tx(17,129,'02   电池与屏幕需各自承重。电池膨胀区以上只余 0.5，独立托架优先在两侧支撑。',10)
 tx(17,138,'03   30 mm 厚的原壳不满足这组高度链。密封圈槽、螺柱、键帽、排线折弯与连接器尚须实配。',10,orange)
 save(2)

 import layout
 sheet(3,'拆掉天线本体与电池后    /    从正面看接线','橙线为同轴中心线，黄色为原厂屏尾。与蓝色 J8 在俯视图中局部重叠，两者高度不同。')
 X,Y=17,43
 rect(X,Y,154,82,light,ink);rect(X+8,Y+6,100,58,'white',teal)
 rect(X+69,Y+18,49.5,60,ink);tx(X+94,Y+45,'COG',13,'white',1,'center')
 rect(X+46,Y+55.5,24,5,blue)
 tx(X+51,Y+58,'J8',8,'white',1,'center')
 rect(X+56.5,Y+38.5,12.5,19,'#ffbc60')
 for j in range(18):line(X+56.5,Y+39.5+j,X+59.5,Y+39.5+j,orange)
 a.plot([X+30]+[X+p[0] for p in layout.path],[Y+36]+[Y+p[1] for p in layout.path],color=orange,lw=3)
 for x,y in [(30,36),(11.23,62.77)]:a.add_patch(Circle((X+x,Y+y),1.6,fc=teal))
 tx(X+30,Y+30,'J12   (30, 36)',10,teal,1,'center');tx(X+12,Y+57,'天线出线',8,ink)
 tx(X+58,Y+76,'J8 未插接',8,ink,1,'center')
 note(40,'01   GNSS 同轴','原配线标称 100。J12 垂直扣合。\n内置装 R5，外置改装 R4。')
 note(64,'02   原厂短尾','出线高度 26.5，插口约 10.35。\n仅落差已超过 12.5 的尾长。')
 note(88,'03   J8 暂保留','转向后也无法补偿高度差。\n先评估移电池或架高小板。')
 note(112,'04   六颗侧按','键头朝 +Y，直推杆长 18.45。\n预留间隙 0.15，待样件调整。')
 tx(17,138,'原厂短尾保持自然伸出。侧按改为同轴直推，取消斜面、顶柱和转向机构。',10,orange)
 save(3)
