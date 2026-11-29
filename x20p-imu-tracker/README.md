# X20P + IMU 个人定位器(练习项目)

练习目标:u-blox ZED-X20P(54脚LGA模块)+ TDK ICM-42688-P(6轴IMU)+ Nordic nRF52840(MCU,内置BLE)
+ Quectel BG95-M3(4G/MQTT)+ BQ24074(锂电充电管理),自己画原理图/PCB。

## 状态
- [x] 选型与引脚规划文档(docs/)
- [x] X20P官方footprint尺寸(docs/x20p-footprint.md)
- [x] 电源/天线/通信模块选型(docs/power-comm-selection.md)
- [x] KiCad 工程骨架(kicad/)——**未经 KiCad 打开验证,首次打开请先跑 ERC,并对照 docs/netlist.md 逐项核对**
- [ ] 补全原理图(全部器件、电源树、天线电路)
- [ ] PCB 布局布线(双面多层,RF与数字隔离)
- [ ] DRC/网络表核对 -> 先走嘉立创免费打样练手

## 目录
- docs/design-notes.md        核心器件设计要点与风险
- docs/pinmap.md               X20P 引脚规划(来自官方数据手册)
- docs/x20p-footprint.md       X20P 官方footprint精确尺寸(来自Integration Manual)
- docs/imu-icm42688p.md        ICM-42688-P 引脚定义与接口选型
- docs/power-comm-selection.md 电源管理/天线/4G/蓝牙/MCU选型决策
- docs/bom.csv                 完整BOM
- docs/netlist.md               网络连接清单(核对用)
- kicad/                       KiCad 工程
- datasheets/                  官方 PDF 存放处(已gitignore,ZED-X20P Integration Manual已下载)

## 系统架构(简述)
GNSS(X20P)+IMU(ICM-42688-P)做定位融合,数据经nRF52840处理后:
- 走4G(BG95-M3)实时上传坐标到MQTT队列
- 同时支持蓝牙(nRF52840内置BLE5.0)连接手机实时查看

## 重要说明
- X20P 是**模块**(17.0x22.0x2.4mm),不是裸芯片,54脚LGA封装,焊盘尺寸见x20p-footprint.md
- 板上不得直接上 5V 到 X20P VCC:VCC 范围 2.7–3.6V
- 不做RTK,已移除NEO-D9S及相关L波段修正电路
- GNSS天线/4G天线均用SMA母头,物理隔离摆放;GNSS侧额外加SAW滤波器抗4G干扰
- 双面多层板,要求RF区(GNSS/4G)与数字区(MCU/充电管理)布局分离,预留防水外壳安装孔位
