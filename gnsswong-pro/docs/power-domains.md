# GNSSWong Pro 供电与唤醒 · Rev B 工程版

[原理图](../kicad/power-rev/power_rev.kicad_sch) · [八层试排](../kicad/power-rev/power_rev.kicad_pcb) · [ERC](../kicad/power-rev/ERC-B.rpt) · [PCB 检查](../kicad/power-rev/stage.rpt)

工程副本替代旧文档中的供电描述，尚未放行制造。原 test_route 工作板仍是 JP7 短接版本，禁止将两套 BOM 和接线混用。下列电源状态是设计目标，需要固件、布线和样机联合验证。

[存储时序、屏幕排线及 LTE 供电复核](revb-validation.md) 包含 U15 固定反馈和上电验证要求。电源升级版使用 TPS552882，禁止套用 TPS55288 的 I²C 配置流程。

## 主电源和按键

U1 BQ25798 管理 USB_5V、BAT_PACK 和 SYS_RAW。SYS_RAW 供 U20、U13、U14 和 U15 输入，U18 从电池取电。关机时仍有带电节点。维修须断开 USB 和电池，注意 BT2。

- JP7 必须不装。R58 由原下拉改为 100k 上拉至 SYS_RAW。SW20 是侧面常开瞬时键，独立接 PB_N 和地，不能与旧 SW10 矩阵短接共用。SW20 封装为引线焊盘。
- [LTC2950-1](https://www.analog.com/media/en/technical-documentation/data-sheets/295012fd.pdf) 采用 TSOT-23-8 引脚顺序。有效按键释放 MAIN_EN，U13 产生 3.3 V。启动代码必须在 512 ms 窗口内将 PF0 拉高保持 KILL_N，早于文件系统和外设初始化。R101 默认下拉。调试暂停、复位和升级时也要评估超时掉电。
- PC13 低有效中断触发关机流程。停止记录并同步文件，等待 eMMC 和 SD 完成写入，执行 LTE 正常关机，关闭受控域后拉低 PF0。长按强制断电可能丢数据。C101 33 nF、C102 1 µF 为试算值，须测按键消抖、正常关机窗口及有效容值。普通短按由软件决定是否休眠。
- U1 的 QON 未连接。USB 插入不等同于将 MAIN_EN 拉高。关机充电依靠 U1 自主模式，不承诺自动开机。

## 域与接口

|域|控制与默认状态|隔离及注意事项|
|---|---|---|
|主 3.3 V|U13 随 MAIN_EN|MCU、传感器、霍尔和主侧上拉同域。关主电后均不能唤醒|
|GNSS|U14、U2，GNSS_PWR_EN 默认低|U27 隔离 UART、复位和 PPS。天线偏置随 GNSS_3V3。BT2 仅保备份，D20 阻止经 R57 直接倒灌，R57 改 3.3k，需核对低温压降、漏电和实际充电终压|
|LTE|U15 硬件设定 3.786 V，LTE_REG_EN 默认低，PG13 读取 LTE_PG，Q4 模拟按键|U8/U9 串口及握手，U32 将 STATUS 和 RI 从 VDD_EXT 转到主侧。Q20/Q21 开漏拉低 DTR 和 RESET_N，MCU 输出高表示拉低模块脚。SIM 由模块供电|
|BLE|U21，PF1，默认低|U25/U26 隔离 UART、复位、双向唤醒。U19 P0.11 发出 HOST_WAKE，P0.12 接收 WAKE。SWD 外接调试器不得给关断模块灌电|
|LCD|U22，PF3，默认低|U29 隔离 SCK/MOSI/CS。R28、R30 随 LCD_VDD。先关背光再断电。R30 仍待 LED 参数，不得按占位值装配|
|microSD|U23，PF2，默认低|U28 隔离 SPI。R54–R56 跟随 SD_VDD，卡检测留在主侧，掉电前卸载|
|eMMC|U24，PF4，默认低|U30/U31 隔离四位 SDMMC、CMD、CLK、RESET。VCC 与 VCCQ 同时切换，确认具体料号允许的时序，VDDI 仅去耦，禁止带写断电|
|USB|J1 仅电源，CC1/2 各 5.1k 下拉|不提供主控数据或 PD 协商。LTE USB 调试焊盘另行隔离，不接 J1|

U21–24 采用 [TPS22918](https://www.ti.com/lit/ds/symlink/tps22918.pdf)，ON 下拉、CT 1 nF、QOD 经 1k 回输出。逐路打开并等待电源稳定后再启用总线。U25–31 为 [TMUX1574](https://www.ti.com/lit/ds/symlink/tmux1574.pdf)，SEL 与 EN_N 接地，A 通道常选，VDD 取被控域。掉电保护不替代上电过渡期的 GPIO 高阻。关断前先停 DMA 和时钟，撤除主侧内部上拉并置高阻。不得在电源斜坡上驱动。验证传播延时、电容和 eMMC 眼图后再提高时钟。

## 唤醒矩阵

|模式|保持供电|可用事件|限制|
|---|---|---|---|
|导航|主域、GNSS、LCD，存储按需|键、PPS、传感器、充电、低电量|优先保证定位，LTE 按需|
|熄屏记录|主域、GNSS、目标存储|RTC、IMU、PPS、按键|LCD 域关，写完再停存储|
|手机待机|主域、BLE|PF9 收 BLE_HOST_WAKE，PF10 发 BLE_WAKE|BLE 固件需配合，BLE 断电不能接收|
|蜂窝待机|主域、LTE|PF6 接 RI_N，PF5 读 STATUS，PF7 控 DTR，PF8 控复位|U4 39、20、30、17 脚。需确认固件版本、RI 脉宽和休眠指令|
|远征|主域低功耗、必要传感器|RTC、IMU、霍尔或按键|GNSS 周期供电，LTE 和 BLE 可关|
|硬关机及关机充电|U1、U18、U20、BT2 对应路径|SW20|MCU 无电，RTC、BLE、RI 和 USB 均不作为硬开机源|

PC13、PF6、PF9 分属 EXTI13、6、9。需按 STM32U5A9 的实际引脚复用、其他同号 EXTI 占用和 STOP 模式验证，不代表已验证 Standby/Shutdown 唤醒。测试单独及并发事件、抖动、休眠电流、断电引脚电压与反灌电流。

## USB 与单节电池复核

依据 [BQ25798 数据手册](https://www.ti.com/lit/ds/symlink/bq25798.pdf) 的 REGN LDO、PROG、ILIM_HIZ 和上电默认配置。

- R7 3.0k 1% 对应 1S、1.5 MHz。1S 默认充电电流设定 1 A，默认目标 4.2 V。电芯型号尺寸不能证明允许 1 A。需确认保护板、电芯充电终压、最大充电电流及低温充电限制。J13 接电池 NTC，R8 5.24k、R9 30.31k，须按电芯 B 值、标称阻值和 TS 阈值验证开短路及冷热禁止充电。
- R10 100k，R11 30.1k。ILIM_HIZ 电压为 REGN × 30.1 / 130.1。在 VBUS 5 V、REGN 负载 20 mA 时，REGN 规格 4.6/4.8/5.0 V，对应 1.064/1.111/1.157 V。按 (V−1)/0.8 理想换算并计 100 mA 下限，约 100/138/196 mA。此为模拟钳位估计，实际有 ADC 量化、电阻公差、EN_EXTILIM、IINDPM、输入检测和热调节影响。原 500 mA 标注已移除。未承诺可用 500 mA，未擅自提高输入功率。
- D+/D− 未用，无 CC 电流检测。弱源下不保证 USB 单供启动 LTE。分别验证电池单供、USB 单供、边充边用、LTE 发射中拔插和关机充电。读回 CELL、VREG、ICHG、IINDPM、EN_EXTILIM、故障及温度状态，同时测 VBUS、REGN、ILIM_HIZ、SYS_RAW、3V3、LTE_3V8 及电池电流方向。主控未启动或看门狗复位时也要测默认值。
- 备份电池遵循 [Seiko MS 系列充电要求](https://seiko-instruments.de/wp-content/uploads/2023/04/MicroBatteryCatalogue_E_2020_04_web.pdf)，核对 3.3 V 上限，验证 D20 的反向漏电与冷启动保持时间。

## 八层工程版复查

重铺铜后按工程现有规则检查，ERC 错误和警告均为 0，DRC 违规、未连接和原理图一致性问题均为 0。保留报告列出的忽略项。用 rfcheck.py 对照原 test_route 板的 GNSS、LTE 和偏置网络，六组共 112 个走线与过孔对象一致。覆铜发生变化，仍需复核射频回流和阻抗。

|信号|主控侧铜线总长 mm|隔离器后铜线总长 mm|
|---|---:|---:|
|eMMC CK|21.32|18.66|
|eMMC CMD|28.31|24.09|
|eMMC D0|18.54|29.07|
|eMMC D1|13.42|24.82|
|eMMC D2|14.22|18.89|
|eMMC D3|19.22|32.98|
|SD SCK|23.43|37.23|
|SD CS|30.03|45.91|
|SD MOSI|30.18|36.29|
|SD MISO|18.02|30.37|

按网络汇总，含支线，不含过孔和芯片内部延迟。主控移位后 CMD 总长由 39.85 增至 52.40 mm，SD CS 在板宽改为 74 mm 后由 59.95 增至 75.94 mm。端到端长度见[复核表](revb-validation.md)。

### 布局与回流

- 板坐标以 mm 计。U30 位于背面 (59.10, 22.20)，U31 位于正面 (68.50, 26.20)。R150–R155、C145、C146 同步移位。U30、R151、R155 使用 Compact.pretty 内的局部丝印变体。正面新增器件须复核屏幕、排线及壳体高度。
- 横屏移位后，In1.Cu 地铜由 2 块连成 1 块，层上走线从 207.46 降至 198.19 mm。In6.Cu 地铜由 10 块减至 6 块，层上走线从 833.68 降至 640.79 mm。仍有信号线和过孔避空，局部回流待复核，详见[参考地复核](revb-validation.md)。
- C33 从背面 (36, 36) 移至正面 (79.75, 28.30)，正极以 0.50 mm 宽、约 1.51 mm 长的走线接 U4 供电过孔，地端旁增加两颗到 In1.Cu 的微孔。保留 LTE_3V8 的 In5.Cu 铜皮。须测 LTE 发射峰值时 U4 端压降，复核开关输出细线、过孔载流、盘中孔填孔及微孔叠层。实板开关机、休眠漏电、充电温升和高速存储仍待验证。

## 主板直焊导航输入

[按键映射与装配](nav74-implementation.md) 中 J203 的四向输入 PD10–13 使用 MCU 上拉，低有效。休眠前确认上拉保持和中断配置，暂不依赖四向键从关机唤醒。侧边 J205 继续作为电源键。
