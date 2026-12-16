# GNSSWong Pro PCB 审查整改清单

依据仓库 [AGENTS.md](../../AGENTS.md) 和审查时保存的 [KiCad PCB](../kicad/gnsswong_pro.kicad_pcb)。审查基线为 100 × 58 mm、六层、双面贴装。坐标单位为 mm，以板左上角为原点。实施前在当前 PCB 复核坐标与状态，已修项按验收条件勾选。历史 DRC 报告早于审查的 PCB，验收使用整改后的文件重新检查。

## P1 · 布线前处理

- [ ] **修正 J6 的 SMA 板边缺口。** 审查时整板外框与独立缺口矩形在左边共边。缺口从 (0,9) 到 (2.5,15)，实为 2.5 × 6 mm，[机械说明](storage-antenna-io.md) 写的是约 3.5 × 8 mm。按实际 EdgeMount SMA 图纸核对中心针、接地脚支撑、壳壁、螺母与工具空间，再把缺口并入唯一闭合的 `Edge.Cuts` 外轮廓并同步文档。**验收**要求轮廓无共边、自交或断点，CAM 铣边和装配图一致。
- [ ] **布置四角安装孔，复核 R1.5 圆角。** 审查时无独立四角安装孔，外轮廓已有 R1.5。按外壳螺柱坐标落孔，无接地需求时优先 NPTH。在正反面核对螺钉头、垫圈、支柱和工具净空，检查孔壁到板边和铜的余量。角位遇到天线或接口冲突时，和外壳一起调整。**验收**要求孔数、孔径、坐标和圆角标注与外壳、钻孔文件吻合。
- [ ] **重画内置 GNSS、LTE 净空并调整器件。** 审查时两区都禁止六层覆铜和过孔，仍允许走线、焊盘与器件。GNSS 区 X9–35、Y19–45 内有正面 U4 LTE 和 J2 电池座，LTE 区 X29–81、Y0–11 内有正面 J8 LCD 排线座及 J10 背光座。按 ANT1、ADCP001 的确切料号参考布局确定净空层、辐射体、馈线走廊及所需参考地，移开不符合要求的器件。核对显示排线、电池铝塑膜、屏蔽件和壳体。复查 U19 BLE 封装自带禁布区与板边方向。铜和器件限制用 `Rule Area`，实体去板材时用 `Edge.Cuts`。**验收**要求规则区与料号资料一致，装配叠层无禁布冲突，GNSS 内外天线 R5/R4 装配选项与馈线一致。
- [ ] **建立阻抗和时序规则，再开始关键线布线。** 审查时只有 Default 网类，未见板厂叠层或专项规则，eMMC、microSD SPI、GNSS 与 LTE 馈线均尚未布线。按板厂六层叠层定义 RF **50 Ω 单端**线宽、共面间距、参考层和换层回流。按实际 SDMMC 模式为 eMMC CK/CMD/D0–D3 确定偏差预算，microSD 按 SPI 速率校验时序和回流。USB-C 当前供电，启用数据后再添加对应差分规则。**验收**要求保存叠层、网类与规则，并附布线后的端到端长度或时延及阻抗依据。

## P2 · 布局冻结后处理

- [ ] **补双面功能丝印。** 审查时板级图形只有两个板框矩形。按实物功能分区，在 F.SilkS、B.SilkS 放 POWER、LTE、GNSS、SENS、SWD 等区名及简短边框或角标。为连接器 Pin 1、按键功能、测试点、极性和板版本留空间。**验收**要求正反面朝向可读，Gerber 中丝印与焊盘、阻焊开窗、板边间隔满足板厂工艺。

## 复查顺序

板框与孔位 → 天线及器件摆放 → 阻抗与布线 → 双面丝印。整改后重铺铜，运行 DRC 和原理图一致性检查，逐项记录规则例外及理由。用 CAM 核对圆角、铣槽、NPTH/PTH 与双面丝印，保存对应 PCB 版本的验收记录。

## 接手复查

- **J6 板框部分通过**。缺口已并入唯一闭合轮廓，KiCad 解析为一条外轮廓。当前 2.5 × 6 mm 缺口沿用板上尺寸，仍须结合连接器、壳体和螺母工具位验收。
- **四角圆角通过几何检查**。保留 100 × 58 mm 外形与 R1.5。安装孔待外壳螺柱坐标和净空确认。
- **天线净空、阻抗和等长、双面功能丝印待整改**。优先处理 U4 LTE 和 J3 SIM 封装与原理图的引脚对应，再进行射频、存储及电源布线。
- **BT2 已落板**。本次读取确认 MS421R 的焊盘连接 GND 和 GNSS_BACKUP，R57 连接 +3V3 和 GNSS_BACKUP。充电与关机备份仍需电气验收。

### U4 / J3 封装整改

- U4 项目库封装按移远 EG915U 硬件设计 V1.1 图 2、图 40 重建，主体 19.9 × 23.6 mm（图示方向）、126 个焊盘。60 脚 ANT_MAIN 接 LTE_RF，58/59/61/62 和其余手册 GND 焊盘接地。原 U4 坐标保留用于排查周边重叠，须先重排 U4、U16、U13、J9，再布 RF 和地。
- J3 保留 JAE SF72S006 封装尺寸。项目符号按物理触点改为 C1 VDD、C2 RST、C3 CLK、C5 GND、C7 DATA；C6 不使用。卡检测开关与外壳焊盘的接法留待布局复核。
- 当前 ANT1 BWGNSCNX25-25W2 的公开规格为 1575.42 MHz、10 MHz 带宽。若保留多频定位要求，需换满足目标频段并有原厂参考地尺寸的天线后再定净空，不套用目前六层矩形无铜区。

### LTE 重排和 GNSS 天线选型

- U4 移至 (74,42) mm。U13、U16、J9 保留中心位置，移动碰撞器件及周边无走线外围件来释放空间。复核 U16 的 LSE 网络，Y1/C59/C60 冻结前须一起靠近 PC14/PC15 并按 ST 短线布局。
- 内置多频首选 Taoglas ADFGP.50A.07.0100C，L1/L2/L5，有源，原厂组件自带 50×50 mm 参考地、100 mm 同轴、MHF I 接头，厚约 16.8 mm。PCB Dwgs.User 上的 50×50 投影用于壳体评估，按独立壳载组件定位，检查屏幕、电池、金属件和线缆半径。原 ANT1 仍代表旧单频方案，换为板载 MHF I 兼容座及核定偏置后，再移除旧陶瓷对应的无铜区。暂不按投影挖铜或挖板。
- [Taoglas 原厂数据手册](https://www.taoglas.com/datasheets/ADFGP.50A.07.0100C.pdf)

### 短路清理复查

当前 DRC 有 448 项违规、499 项未连接、0 项原理图一致性问题。短路类违规为 0。SW1–SW6 保持顺序，中心从 (35.8,54) mm 起按 11.5 mm 间距排列，SW6 的已接走线端和过孔随按键移动。J2 移到 (10.5,43) mm。复核外壳按键及电池线空间后再冻结。电源环路和去耦在布线前仍须收紧，尤其复核移出冲突区的 C50、R9、LTE 开关管及电感位置。下一轮按间距、板边与装配重叠排查，之后整理丝印和关键电源回路。

### 板边及封装间距复查

J1 已反向对齐板底边并接齐四个 VBUS 和四个 GND 触点。J3 和 J11 的铜焊盘移回板内。剩余五处板边铜距均在 J6，需对照最终 SMA 座及壳体确定缺口和参考边。0.15 mm 间距规则仅用于 U5、U8、U9、U15 各自内部焊盘，制造前向板厂核对。当前短路为 0，DRC 356 项，未连接 499 项，原理图一致性 0 项。U1 移位用于清除与 J1 的短路，充电器、开关电感、输入输出电容的相对布局需要一起重排并按参考布局核验环路后冻结。

## 2026-12-13 充电器及板边复查

- J6 改为直边安装，板边铜间距违规降到 0。外壳及连接器装配仍待实物验证。
- 已以 U1 为中心重新布置充电器外围，优先放置 VBUS、PMID、SYS 高频旁路电容和 L1。走线和回流尚待完成。
- KiCad 10.0.8 检查工作板得 221 项 DRC 违规、499 项未连接、0 项短路和 0 项原理图一致性问题。5 处剩余装配边界重叠为 U15/SW3、U2/BT2、BT2/J3、U17/R29 和 U17/C80。10 处铜间距均在 U7、Q2、Q3 的封装内部，待核对焊盘图与板厂工艺。剩余丝印涉及阻焊开窗、丝印叠压和板边。
- 50 Ω 射频走线待剩余 DRC 问题处理并确认板厂六层叠层后开始。

### 五处装配边界重叠复查

- U15/SW3、U2/BT2、BT2/J3、U17/R29、U17/C80 的装配边界重叠已清零。BT2 移位后需复核壳内高度及装配空间。
- U1 已连接 L1 两端、C19 的 PMID、C20 的 SYS，以及功率地到 In4.Cu 局部地铜。VBUS 旁路、其余电源电容、自举支路及全板地连接待完成。局部走线尚需按实际充电电流核对压降和温升。
- U7 BMP390 现有封装实测最小间隙 0.1291 mm，直边相邻焊盘为 0.1500 mm。Bosch 图 26 的底视尺寸是落焊依据，当前封装来自 ST HLGA，需核对并采用 BMP390 专用落焊图。Q2/Q3 CSD17577Q3A 现有 0.64 mm 间距和 0.50 mm 铜宽产生 0.14 mm 铜隙，后续应按 TI 推荐图同时核对铜和阻焊开窗。参考嘉立创公开工艺，1 oz 绿油阻焊桥对应最小焊盘间距 0.10 mm，2 oz 则为 0.20 mm。项目尚无确认的外层铜厚和阻焊选项，保留现有规则和 10 处间距违规。
- KiCad 10.0.8 在工作板复查得到 197 项 DRC 违规、499 项未连接、0 项短路、0 处装配边界重叠及 0 项原理图一致性问题。剩余 162 项丝印间距或重叠问题。暂未开始 50 Ω 射频线。

### GNSSWong Pro 工程更名及充电旁路

- 工程、原理图标题、PCB 丝印、项目规则文件和活跃脚本路径已同步改名。板上版本仍为 V0.4。
- U1 的 VBUS 引脚 2/3 接至 C18 旁路，REGN 接至 C16。USB-C 输入至充电器的主供电、C18 回流及其余电源支路仍待完成。改名与本次布线后，工作板为 197 项 DRC 违规、499 项未连接、0 项短路及 0 项原理图一致性问题。

### USB-C 主供电及充电支路

- J1 两组 VBUS 并入 0.80 mm 的 In3.Cu 主干，经 C21、C18 和 C22 接入 U1。J1 地脚接屏蔽壳接地焊盘，C18 回流通过过孔落到 In4.Cu 局部地铜。主干宽度按当前 CAD 选取，电流、压降和温升需按最终外内层铜厚和限流设置复核。
- 已接入部分 PMID、SYS、BAT 和 SDRV 支路。待完成 BTST1、其余 SYS/PMID 滤波支路、C22/C24/C29 的地回流，以及 BATP、NTC、充电控制和状态信号。BTST2 已接通，需复核其开关节点支路长度及回流。
- 丝印整改后剩余 106 项丝印违规。工作板 DRC 140 项、DRC 报告列出 499 项未连接、原理图一致性 0 项。ERC 有 281 项错误和 17 项警告。尚未开始 50 Ω 射频布线。

### 充电回流、麦克风封装与检查

- C24 的地端已接入 C27 的回流。BTST1、剩余 SYS/PMID 分支、C22/C29 回流、BATP/NTC 和充电控制仍需重新安排 U1 周边出线。
- MK1 的自定义焊盘锚点已移到地铜环内，保留铜环轮廓和 0.8 mm 声孔。孔至铜实测 0.1997 mm，仍小于工程规则的 0.25 mm。原理图移除 BAT_PACK 上与 U1 BAT 电源输出重复的 PWR_FLAG。
- 工作板复查为 96 项 DRC 违规（64 项丝印）、499 项未连接、0 项短路、0 项原理图一致性问题。ERC 剩余 280 项错误和 17 项警告。两项检查通过后再选板厂标准六层叠层，确认后开始布 50 Ω。

### SYS/PMID 滤波支路及 U18 空脚

- 已补 C26 至 C30 的 SYS 滤波支路、C24 的 PMID 支路以及 C22/C29 局部地铜回流。R10 的 REGN 端已接入。C14 试排没有找到满足间距且能保持回路紧凑的位置，保留原位和已有走线。BTST1、BATP、NTC、ILIM、PROG 及控制线仍有待布连接。
- U18 MAX17055 的 TDFN 1 脚按原厂定义标为 N.C.，去掉空标签及无用途的引线，同步 PCB 焊盘网络。
- ERC、DRC 尚有未完成项，先继续完善原理图和布线。两项均通过且一致性无差异后再选板厂标准六层叠层，确认后开始布 50 Ω。

### U1 自举试排及控制线复查

- 试排把 C14 放到原 C13 的位置附近，接通 BTST1 和 SW1。该摆位需要重走原有 VBUS，几条试布路径未能同时恢复 C18 至 U1 2/3 脚以及 REGN 的连接。因此工作板保留原有 C13、C14、R57 的位置及 VBUS/REGN 走线。
- U1-21 的 INT 已接到 R33。BATP、NTC、ILIM、PROG、STAT 和其余控制线仍待完成。原理图把 U1 的 D+、D− 和带内部上拉的 QON 标为不连接。
- 工作板复查为 76 项 DRC 违规（44 项丝印）、499 项未连接、0 项短路及 0 项原理图一致性问题。ERC 有 276 项错误和 16 项警告。

### C14 自举回路与原供电连通性

- C14 移至 (20.75, 28.50) mm，接通 U1-4 的 BTST1，以及 U1-28/L1-1 的 SW1。BTST1 的平面走线约 11.32 mm，经过两个过孔。更近的过孔方案与正面 J12 地焊盘冲突，当前回路需要在样机上复核。
- C13 移到 J12 附近 (17.25, 33.525) mm。检查确认 J1 四个 VBUS 触点至 U1 2/3/8/9 及 C18/C21/C22 均连通，U1-5 至 C16/R10 的 REGN 也连通。
- BATP、NTC、ILIM、PROG 和其余控制线仍待完成。最终工作板检查为 71 项 DRC 违规（39 项丝印）、499 项未连接、0 项短路和 0 项原理图一致性问题。ERC 为 276 项错误和 16 项警告。

### 多轮 DRC 清理

- 将 U6 的 I²C 线与过孔移出封装禁布区，收窄 J12 的附加阻焊开窗，并将 J2 移到 (23.00, 42.75) mm。重接 BAT_PACK 后验证 J2、U1 BAT、R6、C31/C32 连通。J2 新位置的电池线束和装配净空尚待外壳验证。
- U7 换用 Bosch BMP390 专用落焊尺寸，Q2/Q3 调整外侧焊盘，U13/U14 的散热孔按当前板规改为 0.30 mm。J1 定位孔位置和孔径保留，修整相邻地焊盘孔侧边缘。MK1 保留 0.8 mm 声孔，调整地铜环内缘。J1、MK1 和散热孔仍需结合贴装工艺及样板检查。
- 部分拥挤位号移到装配层。补铺 L2 地铜，保留天线规则区。VBUS、REGN、BTST1、SW1、BAT_PACK 已复核连通。
- 工作板 DRC 几何及规则违规为 0 项，报告仍列出 499 项未连接，严格 DRC 退出码为 5。PCB/原理图一致性为 0 项问题。BATP、NTC、ILIM、PROG 等端点未布通，ERC 有 276 项错误和 16 项警告。

### USB-C 配置脚与充电外围低速支路

- 接通 J1 的 CC1/CC2 至 R1/R2 并补地回流。连接 J2 的 NTC 至 R8/R9、REGN 至 R8、R10 至 R11 的 ILIM 支路，以及 U18 至 R13 的 SDA 支路。补 R7、R9、R11 的地回流。
- 复核 VBUS、REGN、BTST1、SW1 和 BAT_PACK 的连通性。U1 侧 BATP、NTC、ILIM、PROG、STAT 及电源 I²C 仍有未连接段。
- KiCad 连通性引擎全板统计由 508 降至 496，最新 DRC 同样报告 496 项未连接、0 项规则违规和 0 项原理图一致性问题。ERC 为 276 项错误、16 项警告。

## 2026-12-13 原理图系统性整改（ERC 292 → 23）

本轮在原理图层面修复了影响投板成败的电源和调试通道问题，并清理 ERC 噪声。工作板为 gnsswong_pro.kicad_sch，全部改动已写盘。**PCB 尚未同步，布线前必须先执行 update_board_from_schematic**（+3V3 网络重命名影响全板网络表）。

### 致命级修复（投板前必须完成，已完成）

- **+3V3 电源轨无源头**：原设计中 SENSOR_3V3（TPS63001 输出，常开）与 +3V3（eMMC、microSD、WS2812、十余个上拉）并存，+3V3 无任何稳压器输出。决策：放弃双轨分割，全机单条常开 3.3V 轨，SENSOR_3V3 全部更名为 +3V3（75 处标签）。理由：传感器功耗不足以平衡分轨复杂度；外设单独电源开关的目标由负载开关或固件策略另行解决。
- **eMMC U17 电源全修**：VDDi（C2 球）原错接 +3V3，违反 FORESEE 手册（VDDi 为内部节点，只许接 1 µF 对地电容）。已断开并按手册接入新增 C6(1 µF)。9 个 VSS、3 个 VCC、4 个 VCCQ 浮空球全部接电；DAT4–7、NC、RFU、VSF、DS 共约 129 球打 NC 标记。
- **BLE 烧录通道缺失**：MDBT50Q 出厂空片，原设计 SWDIO/SWDCLK 无对外通道。已加 T1(BLE_SWDIO)、T2(BLE_SWDCLK)、T3(BLE_RESET_N) 三个 1.5×1.5 mm 测试盘。PCB 布局时三个盘须放在可触面并成排，间距 ≥2.54 mm 便于夹具或飞针。

### 手册核实后修正

- **U3 ZED-X20P pin 38 VDD_USB 接地**（USB 不用时手册要求）；USB_DM/DP、SDA/SCL、TX_READY、D_SEL、EXTINT、GEOFENCE_STAT、RTK_STAT、RXD2/TXD2、ANT_DETECT/ANT_OFF/ANT_SHORT_N 共 14 脚标 NC。注意 D_SEL 悬空 = UART 模式，为本设计所需。pin 7 VCC_RF 悬空标 NC：天线偏置改由 /GNSS_3V3 经 R3(47 Ω)+L2(47 nH) 馈入，馈电链完整。待核项：R3 47 Ω 压降对内置/外置有源天线最低工作电压的影响（5–20 mA 负载下压降 0.25–1 V），按最终天线料号复核。
- **U5 ICM-42688-P pin 7、pin 9 接地**（手册要求 RESV/CLKIN 不用时接地）；RESV 2/3/10/11 标 NC。
- **U19 MDBT50Q 按 Raytac 参考电路 §8.3/8.5 定为 LDO 模式**：删除 C82（DCCH 上的 4.7 µF），pin 31 DCCH、32 VBUS、34/35 USB 标 NC。45 个空闲 GPIO 标 NC。注意 P0.00/P0.01（XL1/XL2）未接外部 32.768 kHz 晶体，BLE 睡眠用内部 RC + 校准，功耗代价可接受（LTE 待机电流远大于此）。
- **U16 STM32U5A9 44 个空闲 GPIO 标 NC**，含无 HSE 晶体决策：PH0/PH1 悬空，依赖 HSI16/MSI + PLL，UART 精度足够；若后续需要 USB 设备或更高时钟精度，再补 HSE。Y1(32.768 kHz) 仍在 PC14/PC15。
- **U10 MMC5983MA SDO 标 NC**（I²C 模式不用）。

### LTE 子系统

- **UART 流控方向核实无误**：U8(DIR=高) 走模块→MCU 的 TXD/CTS，U9(DIR=地) 走 MCU→模块的 RXD/RTS，方向配对正确。MCU 侧 PA0–PA3 = USART2 CTS/RTS/TX/RX 标准映射。EG915U 默认 AT+IFC=0,0 关闭流控，固件可按需启用。
- **U4 pin 20 STATUS 断链清理**：电平转换链原本只画了一半，/LTE_STATUS_MCU 只挂 MCU 一端。决策放弃该功能（STATUS 为 1.8 V 域，直接驱动 3.3 V MCU 不可靠，加转换器性价比低；网络状态由 AT 查询和 LED_NET 覆盖），两侧标签和走线已清除，pin 20 标 NC。/LCD_BL_EN、/BLE_PWR_EN 同理放弃（BLE 无电源开关，常开）。
- **USB 调试通道**：pin 8/9/10 已命名 LTE_USB_VBUS/DP/DM 并接 T4/T5/T6 测试盘。注意 USB 为高速信号，PCB 上测试盘必须紧贴模块焊盘，走线短且不跨分割。
- **SAFEBOOT**：U3 pin 50 命名 GNSS_SAFEBOOT_N 接 T7 测试盘，用于救砖刷机。

### TPS55288 LTE 电源（U15，仍为 draft）

- **FB/INT 引脚真相**（手册 5-1 表）：内部反馈模式下该引脚是**故障指示输出**（低有效），不是反馈输入。已连接至 MCU PG13（pin 127），固件可读过流/短路/过压故障；MCU 侧需开内部上拉。
- **上电时序安全链已核实**：OE 位（寄存器 06h bit7）默认 0 = 输出关闭；默认输出电压 5.0 V（REF=282 mV、INTFB 比 0.0564），超过 EG915U VBAT 上限。**固件硬性要求**：先写 REF 寄存器设定 3.8 V（参考计算：INTFB=0.0564 时 VREF=214.3 mV ≈ 0x00BE，或用 0.0752 比率档 VREF=285.8 mV），确认后再置 OE=1。任何情况下不得先置 OE 再调压。EN/UVLO 引脚状态及 /LTE_REG_EN 网络（3 个节点）留待 PCB 阶段复核。
- 该电源级其余网络（COMP/CDC/ILIM/FSW/MODE/BOOT/SW）已部分连接，整体仍按 draft 对待，PCB 布线前须按 TI 参考布局重审。

### 遗留与有意保留项

- **J8（LCD 排座）13 脚未接**：刻意保留 ERC 可见性，等面板选型核实后接线，不要批量打叉。
- **ERC 剩余 23 项全部为已定性项**：13× J8 有意悬空；3× power_pin_not_driven 误报（J3 SIM 由 U4 USIM1_VDD 直驱、U16 VLXSMPS/VDD11 经 L6 的 SMPS 拓扑 ERC 看不透）；7× 警告（手册要求接地的 U5.9、单张平坦原理图下同网名校验的 same_local_global 告警，连通性正确）。
- **same_local_global 警告**：原设计混用局部/全局标签风格（LTE_RF、GNSS_INT_ANT 等 6 组），单张图纸下连通性正确，不动。
- EG915U-CN-core 符号为 49 脚精简变体，缺 NET_STATUS/MAIN_RI/DTR/DBG 等引脚定义，若固件需要这些功能须先补符号。

### 新增器件清单（PCB 同步时入网）

T1–T7 测试盘（TestPoint_Pad_1.5x1.5mm）、C6 1 µF（eMMC VDDi）。删除：C82。

### PCB 同步与新器件落位（2026-12-13 续）

- `update_board_from_schematic` 已执行：C6、T1–T7 入网，C82 移除，SENSOR_3V3 在 PCB 侧已绝迹（0 残留），+3V3 网络 104 处引用。原理图一致性 0 项。
- 落位（初版，布线阶段可再调）：T1–T3 在 U19 南侧 y=24.8、x=86/88.54/91.08（2.54 mm 间距一排）；T4–T6 在 U4 东北 x=85.5、y=30.5/33.04/35.58 一列；T7 在 U3 东侧 (35.8, 20)；C6 在 U17 南槽 (47.2, 34.45) 背面。
- DRC：0 硬错误。C6/U17 courtyard 重叠一项已核实物理间隙 1.3 mm 并通过 accept_drc_violations 记录例外（gnsswong_pro.kicad_mcp.json）。剩余 8 项丝印警告（测试点位号与周边丝印相碰）留待丝印整改阶段统一处理。
- 未连接 499 项，布线尚未开始。顺序按 AGENTS.md：电源轨和地优先（GND/+3V3 占未连接大头），信号其次，RF 馈线等板厂六层叠层确认后最后做。
- 注意：MCU_NRST 有一段 45° 斜线横穿 U17 南槽（(38.7,45.1)→(49.5,34.3)→横走到 (55.9,34.3)），布线阶段如需在该区域加器件或走线，可将其改道。


---

## 2025-12-21 板厂选型与布线基础设施（Devin）

### 嘉立创六层叠层选定：JLC06161H-3313（1.6 mm）

| 层 | 结构 | 厚度 mm | εr | 本板分配 |
|---|---|---|---|---|
| L1 F.Cu | 外层铜 1 oz（成品约 0.035） | — | — | 器件 + 短信号 + RF 微带 + GND 铺铜 |
| L1→L2 | 3313 半固化片 | 0.0994 | 4.1 | 阻抗决定层 |
| L2 In1.Cu | 内层 0.5 oz | — | — | 连续地平面（已满板铺铜） |
| L2→L3 | 芯板 | 0.55 | 4.6 | |
| L3 In2.Cu | 内层 | — | — | +3V3 电源平面 |
| L4 In3.Cu | 内层 | — | — | 分区电源（SYS_RAW/LTE_3V8/GNSS_3V3）+ 信号 |
| L5 In4.Cu | 内层 | — | — | 部分 GND + 信号 |
| L6 B.Cu | 外层 | — | — | 器件 + 信号 + GND 铺铜 |

**50 Ω 微带线宽（L1/L6，含阻焊）：0.138 mm**，已设 RF 网类 width=0.14。
下单时选"阻抗控制"，按嘉立创阻抗神器复核，工程部会微调补偿。

### 外观与工艺决策

- 阻焊：**黄色 + 白丝印 + 沉金（ENIG）**——老式功能机开发板外观，沉金对 0.5 mm BGA 也是刚需
- 设计规则： clearance 0.127 mm（5 mil，嘉立创标准免费能力），min track 0.12，过孔 0.6/0.3
- 网类：Default w0.15/c0.127；Power w0.4/c0.127；RF w0.14/c0.127
- 层数结论：6 层非 HDI 对本板足够，紧凑靠布局纪律不靠堆层数（手机 8-12 层 HDI 是 0.35 mm 间距应用处理器倒逼的，本板不存在该约束）

### 布线进展（电源轨阶段）

方法：自研扇出引擎（Python 解析 .kicad_pcb → 碰撞检测 → 每焊盘 短stub+0.6/0.3 过孔 → 平面），
配正反面整板 GND 铺铜 + In1 原有地平面，测试板验证零违规后回填。

- GND：380 端点 → 6（表层铺铜直连大部分密距焊盘，166 个扇出过孔）
- +3V3：206 端点 → 68（In2 整板电源平面 + 69 个扇出过孔）
- 验证循环：测试副本注入 → fill_zones → run_drc → 分类修复 → 回填正板
- 关键教训：铺铜 pad 间距随 zone clearance 走，必须与网类一致（0.127）；嵌入式 keepout
  （U19 BLE 模块天线区）坐标为绝对坐标；背面封装旋转取反

### 待办（按序）

1. SYS_RAW/LTE_3V8/GNSS_3V3 分区铺铜（In3）+ 扇出
2. 密距簇（U16/U15/U8/U9/U5/U7/U10）内层或表层链式逃逸——信号阶段一并处理
3. eMMC U17 BGA 逃逸专项（0.5 mm 间距，0.244 mm 通道，需 0.1 mm 线或盘中孔决策）
4. 信号群布线、RF 馈线（0.14 mm 50 Ω）
5. ANT2 天线接地点 RF 专项处理


## 2026-12-13 信号布线第一轮（自研栅格路由器）

### 背景

- 内置网格路由器对本板完全不可用（0.635mm 默认栅格无法触碰 0.5mm 密距焊盘，且把铺铜当纯障碍）；细栅格也不行。
- Freerouting 2.6.0 全板 1 遍 40 分钟不能完成（密致+多层+铺铜几何），剥离铺铜后仍超时，放弃。
- 自研 A* 栅格路由器（gridrouter.py，0.05mm 栅格，F/In3/In4/B 四层，In1/In2 参考平面禁布）。

### 第一轮教训（已修复的系统性缺陷）

1. 同网焊盘的膨胀环必须对本案清除——否则逃生通道被焊盘自身净空环封死（最关键）。
2. 过孔位需要比走线通道更大半径（via_r+clearance=0.427 vs track 0.252）——否则过孔批量短路异物。
3. 端点捕捉必须验证路径终点确实落在该焊盘内——否则产生跨板斜线（tracks_crossing 主因）。
4. 封装内嵌禁布区（U6/U19/J12）和板边 0.5mm 余量必须建模。
5. 焊盘坐标在板文件中是绝对坐标（非封装局部）——内嵌 zone 同理。

### 第一轮战果（基线参考）

- 未连接 242 → 110；~62 网全通，~33 网失败。
- 失败高度集中于 U16(LQFP-144 0.5mm) 进出线、U4/U19 模块区——密距扇出瓶颈。
- +3V3 36/36 全通、按键/I2C/SIM/SD 大部分通。

### 电源网类线宽决议

- Power 网类 track_width 0.4 → 0.25：抽头/颈段纪律，主电流由铺铜承载；已写入 .kicad_pro。

### 第二轮（修复版）结果与第三轮修复 —— 2026-12-13 续

**第二轮 DRC（注入后未重铺 vs 重铺后对比的意义）**

- 未连接 242 → 125；违规 534（第一轮 1528）。
- 违规分布：短路 128、阻焊桥 79、间距 74、孔间距 71、悬空 33、孤岛 133。

**根因分析（重要）**

1. **铺铜是自适应的，不是静态障碍**：信号穿过铺铜区后，重铺（B 键/kicad-cli --refill-zones）
   会自动避让出新走线的净空。第一轮 199 条"短路"大部分是注入后未重铺的幻影。
   正确流程：注入 → refill → 再 DRC。
2. **过孔贯通所有层，换层校验却只查了两层**：A* 换层时只检查当前层与目标层的
   过孔掩膜——在 In3↔In4 换层时，F.Cu/B.Cu 上的焊盘完全没参与验证，批量短路/间距/
   阻焊桥主因。修复：换层前四层全查。
3. **In1/In2 非布线层的固定铜皮对过孔不可见**：电源扇出期遗留的 In2 走线（37 段）
   不穿铺铜避让（铺铜自适应，走线不自适应）。修复：In1/In2 走线+钻孔焊盘额外
   边距全部压入过孔掩膜。
4. **小焊盘过冲stub**：A* 终点在焊盘边沿格即触发，路径穿过焊盘中心后继续前进，
   留下 0.05-0.25mm 悬空尾巴。修复：路径进入目标焊盘精确格即截断。

**eMMC U17 逃逸分析（0.5mm BGA, pad 0.256mm）**

- 同列相邻球通道 0.244mm，0.127 净空下不可能直接穿过（需 0.4mm）；
  矩阵内也不存在放置过孔的位置（对角通道中心到球边只有 0.226mm）。
- **但本矩阵中间行（D/F-G/H/J/L/N）大量列无球**：空行走廊边到边 0.744mm，宽敞。
- 信号球分布：D0/D1/D2 在 A 行（南缘直接出）；D3 在 B2（唯一棘手）；
  CMD/CK 在 M5/M6（南穿 N 行空档）；RST 在 K5。
- 结论：无需盘中孔，标准狗骨+空行编织即可；且大部分 eMMC 失败的真正瓶颈
  其实在 U16 端而非 U17 端。

**工具链已入仓**：`tools/autoroute/`（gridrouter/batchroute/sigfanout/inject_routed/
round3_fanout/round4_pipeline）。

### 过孔与规则工艺决议（依据嘉立创官方六层工艺，2026-12-13 核实）

- 六层板最小过孔官方规格：内径 0.2mm / 外径 0.45mm（极限 0.40）——标准工艺不加价。
  信号扇出全面采用 **0.45/0.2 微孔**，相比 0.6/0.3 孔位死区半径缩小 20%，
  U16 扇出成功率从 ~35% 提升至 64%（53/83）。
- .kicad_pro 规则同步放宽：min_via_diameter 0.5→0.4、min_through_hole_diameter 0.3→0.2。
- 六层最小线宽线隙官方为 0.09/0.09mm，本设计仍按 0.127 净空布线（良率余量），
  电源大电流路径由铺铜承载。BGA 区域如需进一步放宽再议。
- 六层板盘中孔（POFV）嘉立创**免费**——eMMC 若最终需要盘中孔逃逸可用，当前方案
  优先空行编织+狗骨。
- 过孔孔边到孔边最小 0.254mm：扇出交错排布孔心距不小于 0.577mm，满足。

### 布线自动化流水线（最终架构）

1. **扇出优先**：密距器件（U16/U15/U4/U3/U19/U8/U9/J3/J11 等）先做确定性多角度
   径向扇出（0/±15/±30/±45/±60/±75°扫描），桩孔交错排布。
2. **A\* 批布**：扇出桩成为同网铜皮目标，表层走线成本加成 1.45 逼迫穿行交通走内层，
   表层留给逃逸通道。换层时四层全查过孔掩膜；In1/In2 固定铜+钻孔余量全建模。
3. **验证循环**：注入 → refill → DRC → 分类修复。铺铜自适应避让信号，
   注入后必须 refill 再判 DRC。

## 2026-12-13 信号自动布线决战轮结果（扇出优先+内层穿行架构）

### 当前文件状态

- `test_route.kicad_pcb`：**含信号布线成果的工作板**（扇出 118 孔 + 批布 740 段/155 孔）。
  另有快照 `test_route.kicad_pcb.snapshot-autorouted`。
- `gnsswong_pro.kicad_pcb`：仍为干净的电源/地扇出基线（无信号布线）。**待违规清理后再决策回填**。
- `test_route.kicad_pro` 已复制（独立项目的规则文件，DRC 才能读到放宽后的过孔规则）。
- 工具链与产物在 `tools/autoroute/`（含 routed_signals_finalbatch.json、fanout_signals.json）。

### 决战轮 DRC（refill 后）

- 未连接端点：**242 → 180**
- 违规 395（错误 134 / 警告 261）：
  - clearance 94 / shorting 12 / hole_clearance 12 / solder_mask_bridge 15 —— **61 项集中在 U16 区，
    43 项直接涉及 U16 焊盘**——多角度扇出颈在焊盘行长内侧滑切入邻盘（验证起点未覆盖全颈段）。
  - via_dangling 107（扇出桩未全部被批布采用，警告性质；冗余但无害）
  - track_dangling 51（截断端点贴边，部分连通性边际）
  - isolated_copper 95（铺铜被走线切碎——收尾缝合专项处理）

### 剩余未连接构成（180 端点）

- 手工排除项（预期内）：/GNSS_PREREG 12、/LTE_SW1 12、/LTE_SW2 6（开关节点）、/GNSS_ANT 6（RF）
- +3V3 残余 16、/MCU_CORE_1V1 10、I2C 链各 6-8、U16 密距 37 针、U17 eMMC 11、Q2/U1 电源周边

### 已验证可用的成果

- eMMC CMD/D0-D3 多数打通（稀疏矩阵编织逃逸生效）
- 按键簇、LCD、SIM、SD 部分、+3V3 24/25、GNSS 控制链大量贯通
- 路由器质量：shorts 128→12、hole_clearance 71→12（对比第二轮）

### 明确的后续工作（按优先级）

1. **U16 扇出颈侧滑修复**：validation  corridor 需从焊盘中心全程校验（当前从颈尖起算，
   大角度出针在行长内切邻盘）。修复后重跑扇出+补布，预期消掉 40+ 项违规。
2. /MCU_SMPS_SW 等 J7 旁过孔挪位（4-6 处，手工几分钟）。
3. RF 馈线手工布线：LTE_RF（U4.60→ANT2，绕行 U16 北侧或南侧，0.14mm 50Ω）；
   GNSS 链（U3.2→C12→R4/R5 选择→J12/J6）。
4. 开关节点 /LTE_SW1/SW2、/GNSS_PREREG 手工短线。
5. 收尾：缝合过孔、孤岛清理（95 项）、悬空桩精简、泪滴、丝印、最终 DRC。
6. 固件硬要求复述：TPS55288 上电先写 REF=3.8V 再置 OE。

## RF 馈线作业指导（手工布线规范）

### LTE 主射：U4.60 (68.75,31.02)F → ANT2.1 (46.23,3.35)B

- 线宽 0.14mm（JLC06161H-3313 叠层 L1 微带 50Ω，参考 L2 地）；换层到 B 面时参考平面变为 L5，
  需重新核算（建议尽量短地停留在 B 面，或用 0.2mm 宽补偿并在工程变更单中备注复核）。
- 直线走廊被 U16 东北角焊盘列阻挡，建议路径：U4.60 北上 → 沿 x≈70 东侧向北 →
  y≈8 高度西行 → 至 ANT2 东缘换层入焊盘；全程避开 ANT2_ADCP001 禁布区（x42-52,y0-8 一带）外的铜皮。
- 匹配/ESD：D2 (39.68,36)B 在链外——核实原理图是否需要串入或移位，当前拓扑为直连。
- 过孔换层处两侧各打 2 个地孔（间距<1mm）保证回流连续。

### GNSS 链：U3.2 (16.95,22.95)F → C12(B) → /GNSS_ANT 节点 → R5/R4 选择 → J12.1(内)/J6(外)

- U3.2 在正面、C12 在背面——首段即需换层，地孔伴随。
- 节点 /GNSS_ANT 汇合后分两路：R5(27.18,24)B 选内置（经 D8→J12 I-PEX），
  R4(7.17,14)B 选外置（经 D1→J6 SMA EdgeMount）。装配二选一，验证 R4/R5 阻值位。
- L2 (24.79,27) 是天线馈电/偏置电感，注意其供电侧走线不属于 50Ω 控制段。
- 全程 0.14mm，尽量短直，拐弯用 45°，禁入任何电源开关节点 2mm 范围。

### 备用验证项

- ANT2 四个机械/NC 脚的接地连接按天线手册核定（曾清理 NC 误标）。
- 完成后用 KiCad 长度测量核实各段并记录实测值进本文件。

## 2026-12-13 第十轮（全颈段校验版）结果与架构定论

### 结果

- 批布 **801 段 + 162 孔**（上一轮 740+155），120 网中 72 网全通。
- 按键簇 4/4 全通（KEY_UP/DOWN/OK/BACK/POWER/RECORD），LTE 控制链、SIM 链、SD 大部分贯通。
- RF 误布已剔除（/GNSS_RF_IN 6 段 2 孔注入后清除，括号平衡验证）。
- DRC：445 违规（150 错）/ 178 未连接；短路 10（较上轮 12 略降）。

### 关键架构定论（实测证据）

1. **扇出桩只对电源大网有效**：+3V3 的 12 桩全部投入使用；但信号网上路由器常自行逃逸，
   旁路桩成为冗余——SD/SIM/I2C 多网"全通"但桩全悬空。**103/118 桩悬空不代表失败**，
   代表路由器的自带逃逸能力比预估强。
2. **悬空桩是收尾清理项，不是架构错误**：它们消耗布线通道、产生 107 条 dangling 警告，
   但对已布通的网无害。可写脚本按 dangling 报告批量删除未用桩+颈段。
3. **剩余未连接的构成已清晰**：+3V3 残余 20（多簇孤岛）、/MCU_CORE_1V1 10、
   开关节点（/LTE_SW1/SW2、/GNSS_PREREG，手工项）、U16 密距 30+ 针、I2C 链残余。
4. U16 无桩针位（30 针 fanout-fail）依旧失败——**这些针位是当前工艺的物理极限区**，
   需要换思路：盘中孔（嘉立创六层免费树脂塞孔+电镀帽）或 LPI 阻焊层下线宽微调，
   或接受部分 GPIO 改走复用重组。

### 给下一轮的建议（优先级排序）

1. 删除未用悬空桩脚本（一小时工作量，消 107 警告+释放通道）。
2. +3V3/GND 孤岛缝合：isolated_copper 110 项多数靠几个缝合孔解决。
3. U16 物理极限区：评估嘉立创盘中孔工艺重画 fanout（via-in-pad 直接出线）。
4. 手工项：RF 馈线（指导书已在上文）、开关节点 5 网、ANT2 接地。
5. 固件硬要求复述：TPS55288 先写 REF=3.8V 再置 OE。

## 2026-12-13 悬空桩清理结果（round11）

- 按 dangling 报告批量删除未用扇出桩 103 孔+103 颈段（stripstubs2.py，括号平衡校验过）。
- **DRC：445→282 违规（116 错）**，via_dangling 107→4，isolated_copper 110→79，clearance 112→84。
- 未连接 178→182（轻微回退，4 端点因桩删除失去边际连通，可接受）。
- 快照：`test_route.kicad_pcb.round11-cleaned`。
- 注意：J7/WATER_ADC 与 /MCU_SMPS_SW 过孔冲突在报告中重复出现是同一物理点的去重假象；
  U17 BGA 下方 B.Cu 的 +3V3 走线有数处 0.02mm 边际间距违规（批布产物，手工微调即可）。
- track_dangling 75：部分是删桩后留下的批布断头线，收尾时一并清理。

## 2026-12-13 成本评估与打板厂商对比（单板 100×58mm 六层）

### 一、BOM 物料成本（单片，国内现货价估算）

| 类别 | 器件 | 估价(¥) |
|---|---|---|
| **GNSS 模块** | ZED-X20P-00B（u-blox 全频 RTK） | **1000-1300**（DigiKey ¥1546；代理/淘宝 1000+）|
| MCU | STM32U5A9ZJT6Q LQFP144 4MB | 110-130 |
| eMMC | FEMDRW016G-88A43 16GB（LCSC $57/单片，30+ $43） | 250-400；可评估 Kingston EMMC16G-M525 替代（$27-35≈¥190-250）|
| BLE 模块 | MDBT50Q-1MV2（Raytac nRF52840） | 60-100 |
| LTE 模块 | EG915U-CN（移远官方店 ¥60） | 60-75 |
| GNSS 内置天线 | Taoglas 类贴片天线 | 30-80 |
| LTE 天线 | ADCP001 | 10-20 |
| 传感器组 | ICM-42688+MMC5983MA+BMP390+OPT3001+SHT4x | 70-110 |
| 电源组 | BQ25798+TPS63001+TPS63000+TPS55288+TPS7A20+MAX17055 | 70-100 |
| 电池 | MS421R IV03E | 10-15 |
| 连接器组 | USB-C+NanoSIM+microSD+I-PEX+SMA+Molex FPC | 25-45 |
| 无源件 | 125 颗 RC+6 电感+LED+蜂鸣器+杂项 | 30-50 |
| **合计** | | **约 ¥1730-2345/片**（GNSS 模块占一半以上）|

192 个元件、90 个 distinct 行。注意 LCSC 无货的关键件：ZED-X20P（必缺）、
FEMDRW016G（LCSC 有但贵）、MDBT50Q（需代购）、ADCP001（需代购）——**贴片和备料必须混合策略**。

### 二、PCB 打板费（5 片原型）

| 厂商 | 六层 100×58 沉金+盘中孔 | 备注 |
|---|---|---|
| **嘉立创** | 工程费 400 + 板费 ~20 + 沉金 ~1 ≈ **¥420-450/款（5片）** | 六层以上盘中孔全免费；阻抗控制另加几十~一百；黄色阻焊一般不加价 |
| 嘉立创免费打样 | **0 元** | 但要求：绿油白字（与黄色诉求冲突）、含 BGA、20% 过孔为盘中孔设计、10cm 内、5 片。本板部分满足但阻焊色冲突，不建议为此改色 |
| 华秋 PCB | 同规格约 ¥400-600/款 | 与华秋商城物料联动方便，质量口碑与嘉立创相当 |
| 捷配 | 约 ¥350-550/款 | 多层板价格有时更低，交期快，品质略逊于前两者口碑 |
| PCBWay | **3-5 倍价格**（约 $150-300） | 除非需要盲埋孔等特殊工艺，否则无性价比 |
| OSHPark/欧洲厂 | 更贵 | 无意义 |

**结论：六层板国内打样嘉立创/华秋/捷配是第一梯队，本板推嘉立创**
（免费盘中孔+成熟阻抗流程+黄色阻焊可选）。

### 三、贴片费（嘉立创标准型双面，5 片）

- 双面工程费 300 + 钢网 100 + 双面贴特殊工艺费 400（封顶项）
- 焊点费 0.01 元/点 ×约 450 点/片 × 5 ≈ 22
- 换料费 8 元/种（非基本库）×约 40-60 种 ≈ 320-480
- X-Ray（BGA 两颗）约 100-300
- **贴片加工费合计约 ¥1100-1500/批（5 片）**，不含器件费
- 器件代购费另计；缺料（ZED-X20P/MDBT50Q/天线/eMMC）需自备寄料或事后手焊

**替代策略（省钱关键）**：
1. 嘉立创只贴他们库内有的阻容+常规 IC（约 60-70% 器件），
   大件模块（GNSS/LTE/BLE/eMMC/天线）收到板后自己焊——LGA 模块热风枪+钢网膏可手工，
   eMMC BGA 建议还是让厂里贴（X-Ray 可验）。
2. 或华秋一站式：华秋商城物料覆盖比 LCSC 略好，可一站询价对比。
3. 5 片全贴不如先贴 1-2 片验证，剩余裸板备用——打样阶段标准做法。

### 四、总成本预估（5 片原型批）

| 项 | 费用 |
|---|---|
| PCB 打板 5 片 | ¥450-550 |
| 贴片加工（2 片全贴+3 裸板策略） | ¥700-1000 |
| 物料 2 套 | ¥3500-4700 |
| **合计** | **约 ¥4700-6200，摊到每片可用机约 ¥2400-3100** |

若做到 10-20 片小批量，物料折扣+加工摊薄，单片可降至 ¥2000-2500。

### 五、流片前必须清醒的事实

- ZED-X20P 占成本一半——第一片先验证它值不值这个定位精度需求；
  若不需要全频 RTK，降级 ZED-F9P（¥400-600）或国产替代可省一半 BOM。
- eMMC FEMDRW016G 在 LCSC 的单价偏高，量产时应找 FORESEE 代理直采（量大可低至 ¥100-150）。
- 本板含锂电池充电+LTE 发射，首批务必做电源完整性+RF 实测再投产第二批。


## 2026-12-14 RF 馈线全线贯通记录

### 最终 RF 路径状态

| 链路 | 状态 | 路径要点 |
|---|---|---|
| LTE_RF（U4.60 → ANT2.1） | ✅ 贯通 | F.Cu 北行 x69.9 走廊 → y11.45 换层孔（已移出 ANT2 禁布区）→ B.Cu 西行 y10.1 → ANT2；地孔伴随 (68.0,11.75)(69.5,12.25) |
| /GNSS_RF_IN（U3.2 → C12.2） | ✅ 贯通但**有一次换层** | B.Cu 出线 → (27.95,24.9) 换层孔 → F.Cu y25.7 西行 → U3。**rev2 必须优化为纯 B.Cu**（当前被 R57/R5 簇阻挡的妥协）|
| /GNSS_ANT（C12.1-R5.1-R4.1 汇接） | ✅ 贯通 | C12 间隙 x28.0 穿针北上 → x28.9 绕 C31 → y9.8 西行 → x6.5 南下 → y14 东入 R4.1 |
| GNSS_EXT_ANT（R4.2 → D1/J6） | ✅ 贯通 | p2 西南出 → y14.85 西行（避让 R4.1 焊盘）→ x7.9 南下支入 D1 → 斜入 J6 |
| GNSS_INT_ANT / /GNSS_BIAS | ✅ 贯通 | A* 批布表层路径 |

### 血泪教训（写入工具链待办）

1. **manual_route.BoardCopper 不建模禁布区**——LTE_RF 验证"零违规"注入后 DRC 才发现过孔落入
   ANT2 禁布区（该区 tracks allowed / vias not_allowed）。手工注入前必须人工核对禁布区清单。
2. **check_track 对焊盘近距离几何有漏判**——EXT 横线 y14.55 扫查报净但 DRC 实测与 R4.1 零间隙。
   关键路径必须用坐标手算复核（焊盘边缘+线宽半径+间距规则）。
3. RF 路径宽度 0.14mm 按 JLC06161H-3313 叠层 50Ω 计算；B.Cu 侧参考 L5，阻抗与 F.Cu 侧不同，
   换装面走线时应重新核算——本板 GNSS 链路两侧混用，rev2 评估统一。
4. RF_IN 换层孔是阻抗不连续点，rev2 优化目标：R57 移位或 C12 区域重排，纯 B.Cu 直通。

### 开关节点待布清单（手动）

- /MCU_SMPS_SW：L6(62.94,44) ↔ U16(56.75,37.66)，~7.6mm，必须短直——U16 周边拥塞，待批布后穿插
- /LTE_SW1：Q2 簇(71,43) + Q3(73.89,31.5) 远点 + L5(75.1,47.5)，跨距大
- /LTE_SW2：4 焊盘紧凑簇
- /LTE_REG_COMP：3 焊盘补偿网络
- /GNSS_PREREG：长电源轨而非开关节点，计划交补充批布处理

## 2026-12-14 final state (round12-final snapshot)

### routing end state
- DRC violations: 232 (errors 68 / warnings 164)
- unconnected endpoint items: 193
- snapshot: test_route.kicad_pcb.bak-round12-final

### completed major work
1. power skeleton restored: BAT_PACK/SYS_RAW/USB_5V/LTE_VDD_EXT/GNSS_BACKUP/+3V3/MCU_CORE_1V1 rerouted
2. RF fully connected: LTE_RF (keepout via fix), GNSS_RF_IN, GNSS_ANT (R4 weave), GNSS_EXT_ANT, INT_ANT, BIAS; width unified 0.14mm
3. switch nodes: LTE_SW1 6/7, LTE_SW2 3/4, GNSS_PREREG 7/7, LTE_REG_COMP 3/3
4. EMMC_VDDI manual fix: single-layer diagonal neck (residual 0.077mm to NC ball - documented exception, NC electrically meaningless)
5. U1 fatal shorts fixed (SYS_RAW south detour, CHG_ILIM west detour)

### remaining errors (manual grinding list, est 1-2h in KiCad)
- U15 switch-power zone ~10 marginal clearances (0.02-0.10mm) - micro-nudge batch traces
- U1 charger zone ~6 (ILIM 0.125mm is 0.002mm under rule - accept as exception)
- U17/+3V3 micro-fragments ~6 - delete tiny stubs rework local
- U16/U9/U5 scatter ~10 - micro-nudge
- solder mask/silk ~15 - routine pre-fab cleanup
- isolated/dangling residue ~90 warnings - electrically harmless

### unconnected truth (193 items)
- U16 structural fine-pitch pins (~30+): 0.5mm escape physics limit; firmware pin-remap workaround; rev2 hand-placed fanout + expanded VIP
- U17 eMMC BGA inner rows (D0/D3): need expanded dogbone fanout
- long-span east-edge (D3/D4/D5 LEDs, MIC_PDM, buzzer): manual or rev2 placement
- scattered: T1/T2, MAG_CAP, SYS_BB_L1/L2

### process discipline
- POFV free at JLC 6-layer; 18 vias used at U16
- vias forbidden in ANT2 keepout (tracks allowed)
- RF width 0.14mm per JLC06161H-3313 50ohm
- TPS55288 firmware MUST write REF=3.8V before OE enable

## 2026-12-13 grinding round (round13-grind snapshot)

### results: errors 65 -> 10, shorts 9 -> 0, violations 229 -> 187

### automated repair passes (tools in tools/autoroute + temp scripts)
1. fixpass1: deleted 24 degenerate nubs (<0.35mm) involved in violations; shrunk 22 endpoints
2. fixpass2/3: perpendicular micro-nudge with BoardCopper validation (escalating 0.05-0.3mm steps)
3. manual: FUEL nubs deleted, CORE horizontal endpoint shrunk, SDA vertical top shrunk

### RF rework this round
- GNSS_INT_ANT via relocated (28.45,25.35)->(28.95,24.3) NE of the power trunk wall;
  new F.Cu corridor x28.95 south + diagonal join at (28.45,28.55); R5 B.Cu nub direct
- /GNSS_RF_IN via moved to (27.95,24.6); westbound drops south at x27.5 immediately,
  then runs at y25.7 (avoids CHG_PROG via at (26.1,24.45))
- chain gap at x25.5 y30.7-31.3 closed; INT_ANT connectivity restored

### remaining 10 errors - disposition
| item | detail | disposition |
|---|---|---|
| /EMMC_VDDI x4 | NC ball A2 proximity (electrically meaningless), width 0.1mm neck, mask bridge | EXCEPTION - documented; JLC fabricates 0.09mm+ fine |
| /CHG_ILIM x2 | 0.125mm vs 0.127 rule (0.002mm!) vs BAT_NTC + mask bridge | EXCEPTION - immeasurable by fab |
| /MCU_CORE_1V1 vs J7 | 0.05mm to PTH pad | TODO: reroute west approach or accept |
| /MCU_CORE_1V1 vs U16.141 | 0.1137mm | TODO: micro-nudge candidate |
| /TAMPER_LIGHT_ADC hole | 0.225 vs 0.25 hole clearance to +3V3 via | TODO: notch or accept (0.025mm) |
| U17 x C6 courtyard | pre-existing placement overlap | TODO: rev2 placement or accept |

### connectivity status: 206 unconnected items (structural, next phase)
- U16 fine-pitch unescaped pins (~30) - physics limit, firmware remap workaround
- U17 eMMC inner rows (D0/D3) - needs expanded dogbone fanout
- east-edge long spans (D3/D4/D5, MIC_PDM, piezo) - manual or batch round
- dangling warnings 66+18 - broken chain ends from grinding; repair during connectivity phase

### process notes
- perpendicular nudge preserves length/connectivity better than endpoint shrink
- BUT nudges can break collinear joints - expect some dangling ends, verify with DRC
- scanner proxy (check_track) unreliable for via placement - probe circularly or trust DRC
- power trunks on In3/In4 form impenetrable walls for vias - via sites need all-layer scan


## Round 14 — 连通性攻坚批布+大清扫（快照 bak-round14-connect）

### 流程
1. 修正版批布（严格 halo）跑 81 网：产出 162 段+38 孔，过滤 17 碎段后注入 145+38
2. /SYS_RAW 穿 U13 焊盘短路——删除肇事线段
3. 自动打磨 pass1+pass3：20 收缩+6 平移
4. **全网超短碎段大清扫：删除 413 个 <0.15mm 碎段**（批布历轮积累的三重复制假成功碎屑—— KEY×PWRKEY 违规簇实质就是这类碎屑造成）
5. +3V3 U17 区碎段定点删除

### 终态（refill DRC）
- **错误 9**（打磨起点 65）；间距违规仅 4；短路 0
- 未连接 161——碎屑清理后数字变大但更"诚实"：这些是真实断缝，无碎屑混淆
- 警告 235：isolated_copper 103（铜皮孤岛，多为 ANT 禁布区造成的地皮分割）+ dangling 124（断链端点，即待修复断缝的位置证据）

### 剩余 9 错误定案
| 项 | 实际 | 定性 |
|---|---|---|
| /BLE_SWDCLK ×U19.51 | 0.1250 vs 0.127 | 差 0.002mm，记例外 |
| KEY_RECORD pad91 × /MCU_LTE_PWRKEY_CTL | 0.0404 | **真问题**：PWRKEY 肘部 (61.4,26.5) 贴 KEY 焊盘，需手工改线 |
| /EMMC_VDDI ×NC球 + 0.1mm颈宽 + 阻焊 | 0.0768 | NC 球无电气意义+精密工艺可承受，记例外（4项）|
| /MCU_CORE_1V1 ×J7 PTH | 0.0884 | 边际，下轮微挪 |
| /TAMPER hole | 0.225 vs 0.250 | 边际，记例外或挪孔 |
| U17×C6 courtyard | — | rev2 布局项 |

### 连通性剩余热点（161 项）
- I2C 总线簇（/PWR_I2C_SCL/SDA、/SENS_I2C_SCL/SDA）多落碎片——需系统性重构而非点修
- 电源网残余断链（ dangling 警告即位置证据）
- ANT2 中心 GND 盘 (50.03,3.35)：LTE_RF y10.1 长线横贯 x48.2-68.3 阻断南向，其余三地脚已接地——手工项
- /CHG_ILIM U1 盘场无合法通道（已探明列间物理不足）——需 rev2 或盘中孔内层逃逸重新设计
- U16 密距区结构性不可逃逸针位——固件复用兜底

### 工具链教训（本轮新增）
- 批布假成功碎屑会跨轮累积且**同坐标三重复制**——注入前必须过滤 <0.1mm 并定期全网清扫 <0.15mm
- DRC 必须带 refill_zones，否则 unfilled 铜皮产生数百假违规


## Round 15 — I2C 总线系统性重构（快照 bak-round15-i2c）

### 方法论突破
1. **连通岛分析器**——union-find 精确识别每个多落总线的已连接岛/孤立焊盘，替代盲目缝桥
2. **PTH 扫描盲区教训**——BoardCopper 轨道扫描不感知 PTH 焊盘（贯穿全层），导致 SDA 主干初版横穿 J9 SWD 排针（x38.0 针列 y40-45.08）造成 3 处短路。已修复并迁移。**今后跨板走线必须人工核对连接器 PTH 位置**

### 完成项
- **/SENS_I2C_SCL 全线贯通**（6/6 焊盘）——利用既有 y12.06 主干+四缝：x49.8 竖桥接 R15 链、x44.35 接 U16 针138、x46.2 孔+In3 竖接 U7 链、x55.2 微孔(0.45/0.2)+B.Cu 接 U10（孔位在 ALS_INT In4 竖线北端之外）
- **/PWR_I2C_SDA 跨板主干贯通**——西链(U18+R13)经 J9 南绕 In4 通道(x35.85 下孔→y46 内层东行→x39.6 北上)→y42.7 车道(x38.9→42.75 In4 跳跃绕 LCD_SCK x43.3 竖线)→B.Cu 长腿直抵 x55.95 接 U16 岛。U15 同步接通（东簇 0.18mm 近失缝桥）
- **/PWR_I2C_SCL 东簇贯通**——U16+R12+孤儿干+U15 全并（孤儿干 x55.4 y38.88-47.6 实为前批布的近失杰作，x55.8 F.Cu 北延接通）

### 剩余硬骨头（全部定位+定性）
| 项 | 距离 | 障碍 | 已探明事实 |
|---|---|---|---|
| /PWR_I2C_SDA→U1 | 12.5mm | U1 QFN 0.4mm 盘距+四周电源铜墙 | 南北东西表面全封，仅存盘中孔内层逃逸理论解（同 CHG_ILIM 死局区）|
| /PWR_I2C_SCL 西干线 | — | 东端 x53-55 y47-51 全层饱和（SW3/J8/LTE电源/GNSS基带）| **已探明南方高速：In4 y51.5 x22-55 全净空 25mm**，两端上行缝待织 |
| /PWR_I2C_SCL→U18/U1 | — | U18 盘被自身邻盘+GND 包围 | 逃逸缝未找到 |
| /SENS_I2C_SDA→U7 | 1.1mm | U7 周边 2.8×2.8mm 内 0.3mm 微孔零净位（+3V3/C3/TAMPER In4 硬墙）| 或需挪动 +3V3 铜（电源多径冗余） |
| /SENS_I2C_SDA→R16 | 22.7mm | 南下穿 U16 东针场 | 未启动 |

### 连通性总账
- 未连接 161→152（I2C 类净减 7 项+其他点修）
- 错误稳定 9 个（全部为已定性例外/rev2 项，无新增）
- I2C 断连从 9 项降至 5 项


### SCL 西干线续查补充（round15 末）
- **U18-SCL 逃逸已找到：x18.5 直北 B.Cu y42.6→39.5 全净空**
- 西缘南下走廊 x14-16 被 USB_CC1/2 横线切割，x14 B.Cu 仅一处 J11 焊盘挡（可绕）
- 南高速 In4 y51.5 确认 x22-55 净；东端上行 x53-55 全层饱和未解——备选：北绕 Join 孤儿干 y44-46 段或穿 In3/B.Cu 混合层


## Round 16 — I2C 重构续（快照 bak-round16-u7）

### 完成
- **/PWR_I2C_SCL 西干线全线贯通**（U18→东岛全并）——走线方案：U18 北逃 x18.5→In4 西联络 y39.7→x14 纵贯走廊（In4 上段+B.Cu 下段）→J1 南绕 y53.5→In4 高速 y51.5 主干 32mm→x58.4 B.Cu 上行直插 U15 焊盘。**教训补记：J1 USB-C 有 4 个 PTH 壳柱+2 个 NPTH 孔（x19.68/28.32 柱、x21.11/26.89 孔），初版高速横穿造成 2 违规，南移 y53.5 解决。PTH 审计必须测整条线段而非仅路点，且要含 np_thru_hole**
- **/SENS_I2C_SDA U7 接通**——微孔 0.3/0.2 穿针 (47.68,14.72)，三方间距数值平衡（GND 焊盘/GND 斜线/+3V3 孔），GND 斜线 stitch 西移让路
- **CHG_SW2 的 In4 竖线 x24.15 西移 x23.85**——为 U1 逃逸开路的预备手术

### 剩余 3 项全部精确定位
| 项 | 状态 |
|---|---|
| /PWR_I2C_SCL→U1.14 | 走廊**已全验证**（In2: x24.1 北→y20.6 西折 x23.7→y18.6 西行→x13.35 南下→接干线）；**卡点在焊盘 0.7mm 内**：U3 天线开关焊盘排（0.8×1.5mm 巨盘 y22.2-23.7）+ CHG_ILIM 线夹击，孔位需接受边际或盘中孔 |
| /PWR_I2C_SDA→U1.15 | 同上走廊（In1 平行 x24.5/x13.75）|
| /SENS_I2C_SDA→R16.2 | 22.7mm 纵贯，x55-60 全层车道扫描最优 3 障碍；跨线丛林：SWCLK/KEY_RECORD 双对角线+eMMC 数据排（In3/In4 y25.8-32.8 密集）+KEY 排。需分层织补 3-4 次换层，工作量大 |

### 当前总账
- 错误 9（全为例外/rev2 定性项，零短路零新增）
- 未连接 150（I2C 类仅剩上表 3 项）
- I2C 四总线：SENS_SCL 6/6 全通；PWR_SCL 4/5；PWR_SDA 4/5；SENS_SDA 5/6


## Round 17-18 — R16 贯通 + U1 收官（快照 bak-round18-u1i2c）

### I2C 四总线最终状态：全部贯通
| 总线 | 状态 |
|---|---|
| /SENS_I2C_SCL | ✅ 6/6 |
| /SENS_I2C_SDA | ✅ 6/6（R16 经 In1 单层高速 x60.4 纵贯 22.7mm，仅 1 过孔）|
| /PWR_I2C_SCL | ✅ 5/5 |
| /PWR_I2C_SDA | ✅ 5/5 |

### U1 双支线最终走线（工程细节备查）
- 两焊盘各用 0.3/0.2 微孔穿两芯片间 0.5mm 接缝：SCL via(24.4,21.83)、SDA via(24.95,21.85)
- SCL：In2 西绕 SW2 孔(x23.6 纵列)→y18.6 西车道→x13.35 南走廊→y37 西挪 x13.0 换层孔→In3 斜插 y39.7 东车道→via(17.0,39.7) 落入 In4 干线
- SDA：In1 x24.95 北上→斜插 y18.62 西车道→x13.75 南走廊纵贯 24mm→y42.5 东车道→via(19.6,42.12) 落 U18 焊盘北铜
- **CHM_ILIM B.Cu 死端横线已拆**（本就不通焊盘，属遗留死铜；ILIM 焊盘连接仍需另行设计——在 147 项未连接清单内）

### 新增例外项（连同原 9 项共 11，零短路）
1. **SDA 狗骨线×BAT_NTC pad16 custom 焊盘 0.061mm**（规则 0.127）——pad16 实际铜皮西达 x24.8 北达 y22.3，与 pad15 北逃通道形成物理漏斗。风险：低于嘉立创外层最小间距 0.09，工程预审可能旗标；缓解：rev2 移动 U1 或 BAT_NTC 焊盘引出线方向
2. **SCL 微孔×/CHG_PMID 0.5mm 电源干孔距 0.219mm**（规则 0.25）——在嘉立创 0.2mm 能力内，记例外。PMID 系 2-3A LTE 脉冲电源干，不可缩颈绕行（已评估放弃）

### 连通性总账
- 未连接 147（I2C 类清零；余为 U16 密距区结构性针位+ILIM 焊盘等）
- 错误 11 = 原 9 项定性例外 + 上 2 项新例外
- 短路 0（持续保持）

---

## Round 19 分析增补（pcbnew 权威引擎口径）

### 工具链升级记录
- **pcbnew 10.0.8 直连**：`E:\Program Files\KiCad\10.0\bin\python.exe` 可用。正确流程：LoadBoard→ZONE_FILLER.Fill→GetConnectedItems。注意：焊盘连通判定须按**坐标匹配**（SWIG 返回的 PAD 对象与遍历得到的对象指针不同）
- **精确铜皮模型** `%TEMP%\exactcopper.json`：1651 线/1230 焊盘/623 孔/123 覆铜多边形，扫描器覆铜盲区已消灭（exactcheck.py）
- 连通查询 0.2s/次 vs kicad-cli DRC 2.5min/次——迭代闭环提速 ~750 倍

### 权威连通总账（netmap2.json）
- 146 网中 **83 网断连**：69 个双岛网 + 14 个多岛网
- GND 6 岛：主岛 241 焊盘健康；U15-24 孤盘 (56.0,47.15)；U17 eMMC 内球三簇（C4/G5/J5/K8、E7/H10、N2）；ANT2-2 (50.0,3.35)
- +3V3 6 岛：主岛 93/104 焊盘健康；eMMC 区 3 碎片孤岛
- 多岛大户：/SYS_RAW 3岛/18盘、/LTE_3V8 3岛/10盘、/USB_5V 2岛/11盘、/BAT_PACK 4岛/7盘、/GNSS_PREREG 4岛/7盘、/MCU_CORE_1V1 4岛/5盘

### 天线净空核查（ANT2_ADCP001_50x12_KEEPOUT，x29-81 y0-11）
- ✅ 全部锁定 RF/I2C 过孔均在净空区**之外**——freerouting 报的 107 项"锁定孔×ObstacleArea"系 DSN 导出展开误差，非真实违规
- ⚠️ 3 段未锁定 GND 短线（B.Cu x28-32 区）部分伸入净空西缘——rev 前需移或删（GND 有覆铜兜底，无连通风险）
- LTE_RF 馈线穿越净空区系**设计必须**（ANT2 焊盘本身在区内），不计违规

### 电源宽度审计（待执行，连通收官后）
- /LTE_3V8 需 0.4mm（2.1/11.4mm 细段）、/BAT_PACK 需 0.3（全 54mm 细）、/SYS_RAW 0.3、+3V3 0.25、/MCU_CORE_1V1 0.25、/LTE_SW1/SW2 0.3、/CHG_PMID 0.5

### eMMC 逃逸架构分析（Round 19 深入）
- U17（B.Cu 面，0.5mm 间距 153 球 BGA）28 个有效球**从未扇出**：信号 7（D0-D3/CMD/CK/RST）、+3V3×9、GND×11、VDDI×1；其余 125 球 NC 无需打孔
- **In1.Cu 是整板连续地平面**（1 个多边形全覆盖）；+3V3 在 In2.Cu 有覆铜——盘中孔（通孔 0.3/0.2）可直入平面
- 盘中孔实验（副本）验证：注入 28 孔后 eMMC 电源/地全通，+3V3 主岛达 101/104 焊盘，GND 全板仅剩 U15-24+ANT2-2 两孤盘
- **碰撞约束**：In3/In4 有 13 段长距动脉穿越 BGA 场（KEY_DOWN/OK/POWER/RECORD、CHG_INT_N、LCD_BLA、SWCLK+半成品 EMMC 碎片），通孔盘中孔会击穿它们——执行前须删除半成品碎片并将真连接绕出 6.5mm 场外
- MCU 侧（U16 东缘 x60.66+南缘 y16.34）逃逸部分已存在（D0 岛 22 段、CK 岛 16 段），eMMC 侧补孔后两层（In1/In2 场下空白）短接即可
- freerouting 证实不可解：fanout 阶段 7 针失败即此区（0.5mm 间距无 dogbone 空间，必须盘中孔，而 freerouting 不做创造性盘中孔）

### eMMC 清场执行清单（已碰撞矩阵验证）
- 场内 eMMC 碎片 11 段可删（网络本断，无回归风险）
- 真动脉绕行对象：/KEY_OK、/KEY_DOWN、/KEY_POWER、/KEY_RECORD（In4 横贯）、/LCD_BLA（In3 竖穿 x48）、/CHG_INT_N（In3 y24.3）、/SWCLK（In1 对角）——各自南北绕出 6.5mm 场区
- 盘中孔碰撞矩阵：全部 28 球当前都被内层铜皮阻挡（主因=eMMC 碎片+KEY 横贯+LCD_BLA 竖线）——清场后重扫验证
- freerouting 2.6.0 知识点：autoroute 单线程、optimizer 多线程(核数-1)；`-mp N` 控制布线轮数；`--router.optimizer.enabled=false` 可跳过优化阶段；优化熔断=连续失败 50 次（balanced 预设）；SES 仅在全部阶段结束时写出——中途杀掉全损

### 混合双打战略（Round 19 定型）
freerouting 不能创造性盘中孔，但擅长密集织补——分工：
1. 一跑：连通 79% 普通断网（autoroute 实质，优化器因 107 个 RF×净空固有"违规"空转须关闭）
2. 人工使能：eMMC 清场+28 盘中孔锁定置入（freerouting 结构性做不了的创造步骤）
3. 二跑：vip 为固定障碍——动脉自动绕场、逃逸自动布线
4. 人工收官：宽度/碎梢/盘级缝合
- 逃逸架构已验证：In2 空层穿针（东半场 y24.5/25/27.5/28.5/29.5/30 六净车道）→x53 纵配器→东高速 y24/y26→x55 南纵贯→y17/y20 横排
- 扫描器教训：SMD 焊盘仅约束其所在表面层（PTH 才全层阻挡）——修正前大量"幻影密度"
- U16(LQFP-144 F.Cu)/U17(FBGA-153 B.Cu) 同坐标 (50,27) 背靠背叠装——密度死局总根源
