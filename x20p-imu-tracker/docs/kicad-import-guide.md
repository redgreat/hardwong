# KiCad导入指南：把积累的坐标/决策落地到真实工程(2026-11-30)

本文档是整个练习项目走到现在，第一份面向"你在KiCad软件里实际操作"的指南。
之前所有文档(docs/下30+份)都是分析和决策记录，这份文档把它们串成一套可以
跟着做的步骤。kicad/下的.kicad_pro/.kicad_sch/.kicad_pcb目前仍是最初创建的
空骨架，这份指南就是用来把骨架变成真内容的。

## 零、开始前要知道的边界(复述但重要)

AI(我)没有能力在当前环境里直接驱动你电脑上的KiCad软件界面，也没有这5个器件
(ZED-X20P、MDBT50Q、BG95-M3、ICM-42688-P、W25N02KV)的真实官方.kicad_mod/
.kicad_sym文件。这份指南只能告诉你"去哪里找、怎么核对、按什么顺序做"，实际
点击操作需要你自己在KiCad里完成。

## 一、第一步：获取真实器件库(Symbol + Footprint)

### 优先去哪里找
| 器件 | 建议来源 | 说明 |
|---|---|---|
| ZED-X20P | u-blox官网设计资源区(通常提供KiCad/Altium等格式的"Design-in"文件包) | 搜索"ZED-X20P design-in" |
| MDBT50Q-1MV2 | Raytac官网，或联系support/service邮箱要KiCad库 | Raytac会提供免费Layout Review服务(之前文档提过)，順便问是否有KiCad库 |
| BG95-M3 | Quectel官网模块资源页，或SnapEDA/Ultra Librarian等第三方库站搜索 | Quectel的模块通常有第三方库站收录 |
| ICM-42688-P | TDK InvenSense官网，或SnapEDA等第三方库站 | 常见芯片，第三方库站命中率较高 |
| W25N02KV | Winbond官网，或直接用KiCad自带库里通用的WSON-8封装(搭配自建Symbol) | 存储芯片引脚少，必要时可以自己建 |

### 如果官方/第三方库都没有，怎么办
用KiCad自带的"Footprint Editor"手工建一个——这时候**之前文档里核实过的精确
尺寸就是你要用的依据**，不是瞎编：

| 器件 | 对应文档里的精确尺寸依据 |
|---|---|
| ZED-X20P | docs/x20p-footprint.md（官方Integration Manual R05/R06 Figure 26/27, Table 71/72，含17个焊盘A-Q的精确尺寸明细） |
| MDBT50Q | docs/mdbt50q-design-guide.md（官方规格书Ver.K的天线保持区尺寸等） |
| BG95-M3 | docs/bg95-physical-dimensions.md（官方Hardware Design V1.5 Figure 43） |
| ICM-42688-P | docs/imu-icm42688p.md（TDK DS-000347 Rev1.6 + EVB原理图的14脚定义） |
| W25N02KV | docs/storage-selection.md（W25N01GV数据手册的WSON-8引脚定义，W25N02KV引脚相同） |

## 二、第二步：建立工程骨架

1. 打开kicad/x20p_imu_tracker.kicad_pro（已存在，是空骨架）
2. 在Schematic Editor里，按docs/pinmap.md、docs/netlist.md的网络定义，把各器件
   symbol放上去并连线。**不要凭空编MDBT50Q的具体GPIO引脚号**——docs/pcb-coordinates-v3-routing.md
   反复强调过，MDBT50Q内部nRF52840是pin-crossbar架构，没有固定的"SPI接P0.xx"，
   具体GPIO要等你选定MDBT50Q的封装引脚排布图后才能定，这件事要在这一步做決定，
   而不是继续往后拖

## 三、第三步：在PCB Editor里按坐标摆放器件

### 板框
先画68x60mm的矩形板框(Edge.Cuts层)，原点(0,0)对应左下角——这是本项目全程坐标
文档统一使用的参照系。

### 核心器件坐标(汇总自docs/pcb-coordinates-v2.md，含后续修正)
| 器件 | 中心坐标(X,Y) | 备注 |
|---|---|---|
| X20P(U1) | (16.5, 46.3) | 旋转180°(估计值，RF_IN朝左，需按实际footprint核实) |
| MDBT50Q(U3) | (61.1, 47.2) | 旋转90°(估计值，需按实际footprint核实，天线保持区朝右) |
| BG95-M3(U5) | (51.2, 14.9) | 旋转0°(估计值，ANT_MAIN朝下，需按实际footprint核实) |
| IMU(U2) | (35.4, 30.6) | **已修正**(原30.0与Flash重叠，已上移0.6mm) |
| Flash(U8) | (35.4, 25.8) | |
| BQ24074(U6) | (13.0, 11.0) | |
| TPS7A20(U9) | (12.0, 25.0) | **已修正**(原10.0,22.0与USB-C冲突，已右移) |
| TPS7A02(U10) | (24.0, 22.0) | |
| TPS63802(U4) | (20.0, 16.0) | |
| SIM1 | (33.4, 12.95) | |
| USB-C(J1) | (6.0, 21.0) | |
| BOOT(SW1) | (53.1, 37.2) | 藏壳内，不对应外壳开孔 |
| RESET(SW2) | (53.1, 31.2) | 藏壳内，不对应外壳开孔 |
| PWR(SW3) | (7.0, 7.0) | 对应外壳唯一外露按键开孔 |
| LED_PWR/GNSS/4G | (20,2)/(26,2)/(32,2) | 对应外壳上盖LED导光孔 |

**放置后第一件事：重新跑一遍碰撞检测（KiCad自带的DRC能检查footprint重叠），
不要相信文档里的坐标是最终真相——这些坐标是基于估计尺寸算出来的，真实footprint
导入后尺寸/引脚位置可能有出入，之前就因为这样发现过IMU/Flash的真实重叠
(docs/pcb-decap-layout-2.md)。**

### 稳压芯片去耦电容坐标(docs/pcb-decap-layout.md, pcb-decap-layout-2.md)
| 电容 | 坐标 | 容值 |
|---|---|---|
| C_IN_7A20 | (9.5, 25.0) | 1uF |
| C_OUT_7A20 | (14.5, 25.0) | 1uF |
| C_IN_7A02 | (26.5, 22.0) | 1uF |
| C_OUT_7A02 | (21.5, 22.0) | 1uF |
| C_IN_63802 | (17.0, 16.0) | ≥4uF |
| L_63802 | (20.0, 19.0) | 0.47uH |
| C_OUT1/2_63802 | (23.0,17.5)/(23.0,14.5) | 22uF x2 |
| C_X20P_100nF/10uF | (24.5,43.3)/(24.5,41.3) | 100nF/10uF |
| C_IMU_VDD/VDDIO | (37.2,30.6)/(33.6,30.6) | 100nF |
| C_IMU_BULK | (35.4,32.4) | 1uF可选 |
| C_FLASH | (37.9,25.8) | 100nF |

### 螺丝柱位置(若做PCB上的安装孔，对应外壳boss坐标，docs/enclosure-v3.md)
Boss坐标(5.0,13.0)/(72.0,5.0)/(5.0,64.0)/(72.0,64.0)是**外壳坐标系**(原点同样
在左下角，但外壳比PCB四周多1.5mm装配间隙)，如果PCB上也要对应打安装孔，坐标要
减去1.5mm装配偏移换算回PCB坐标系。

## 四、第四步：层叠设置

Board Setup里设置4层板(F.Cu/In1.Cu/In2.Cu/B.Cu)，对应docs/pcb-layer-decision.md
的决策：
- L1(F.Cu)：主要信号层，含RF走线
- L2(In1.Cu)：独立地平面，整层GND（**除了蓝牙天线保持区(63.0,42.0)-(66.8,52.5)
  这一块要挖空不铺铜**，docs/pcb-ground-plane-led-btn.md有详细说明）
- L3(In2.Cu)：电源平面，按docs/pcb-power-plane-zones.md的4区域分区铺铜
  (区域0: X0-22,Y0-21；区域1: X0-31,Y21-60；区域2: X31-68,Y21-60；区域3: X22-68,Y0-21)
- L4(B.Cu)：补充信号层

## 五、第五步：走线

按docs/pcb-spi-routing.md、pcb-uart-usb-routing.md的方向原则走线，具体GPIO引脚
要等MDBT50Q封装选型确认后才能定。走线时的关键约束速查：
- 过孔不能打在三块区域：X20P keepout(0~28,37.6~55)、BG95本体(39.4~63.0,5~24.9)、
  蓝牙保持区(63.0~66.8,42~52.5)
- RF走线(X20P的RF_IN、BG95的ANT_MAIN)要做50Ω共面波导，周围密集接地过孔
- USB差分对(D+/D-)尽量减少过孔和直角拐弯，改45°或弧形

## 六、第六步：ERC/DRC检查，这是你唯一能做、AI做不到的验证

KiCad的ERC(电气规则检查)和DRC(设计规则检查)需要你自己跑。之前文档提过JLCPCB
官方案例的经验：**DRC/ERC全部通过不代表板子电气正确**——常见的坑是两个不该连的
网络标签叠在一起造成短接，ERC只给警告不报错，需要人工逐引脚核对网络表才能发现。
对照docs/netlist.md逐条核对实际连线，不要只看DRC绿灯就下结论。

## 七、这份指南覆盖不到的地方
1. 具体footprint的Pin1朝向、旋转角度精确值——必须拿到真实footprint才能定，
   本指南给的旋转角度都是"估计值"，已在各处标注
2. MDBT50Q的具体GPIO分配——必须等封装选型确定后，由你根据
   docs/pcb-coordinates-v3-routing.md的方向原则自己分配
3. 阻抗控制的精确线宽/线距计算——需要知道4层板的具体叠层厚度参数(铜厚/介质厚度)
   才能用KiCad的阻抗计算器算出来，这需要你问打样厂拿到他们的标准叠层参数
