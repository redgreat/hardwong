# 系统级网络清单(完整版,核对用)

器件编号对照:U1=ZED-X20P, U2=ICM-42688-P, U3=nRF52840(MCU), U4=TPS63802(3.8V升降压), U5=BG95-M3(4G), U6=BQ24074(充电管理), U8=W25N02KV(Flash), U9=TPS7A20(3.3V LDO,X20P专用), U10=TPS7A02(3.3V LDO,数字电路), U11=TPS3780B(欠压检测)

完整电源网络见下方「电源网络」章节(2026-11-29版本,取代了曾经的单路SYS_3V3模糊描述)。

## GNSS(X20P)网络 —— 继承自此前文档
| 网络 | 连接 |
|---|---|
| GNSS_UART_TX | U1.42(TXD) → U3(MCU UART_RX,具体GPIO布局阶段定) |
| GNSS_UART_RX | U1.43(RXD) ← U3(MCU UART_TX) |
| GNSS_PPS | U1.53(TIMEPULSE) → U3(GPIO捕获) + U2.INT2(9,FSYNC) |
| GNSS_RESET | U1.49(RESET_N) ← U3(GPIO,可选) |
| ANT_RF | SMA天线接口 → SAW滤波器 → U1.2(RF_IN),50Ω阻抗 |

## IMU(ICM-42688-P)网络 —— 继承自此前文档,走SPI
| 网络 | 连接 |
|---|---|
| IMU_SPI_SCLK | U2.13(AP_SCL/AP_SCLK) ← U3(SPI_SCK) |
| IMU_SPI_MOSI | U2.14(AP_SDA/AP_SDIO/AP_SDI) ← U3(SPI_MOSI) |
| IMU_SPI_MISO | U2.1(AP_AD0/AP_SDO) → U3(SPI_MISO) |
| IMU_SPI_CS | U2.12(AP_CS) ← U3(GPIO作CS) |
| IMU_INT1 | U2.4(INT1) → U3(GPIO中断) |

## 4G(BG95-M3)网络 —— 新增,引脚号来自官方Hardware Design V1.5
| 网络 | 连接 | 说明 |
|---|---|---|
| 4G_UART_TX | U5.35(MAIN_TXD) → U3(UART_RX) | AT指令通道,1.8V域,注意电平是否需转换 |
| 4G_UART_RX | U5.34(MAIN_RXD) ← U3(UART_TX) | |
| 4G_PWRKEY | U3(GPIO,推荐开漏或晶体管驱动) → U5.15(PWRKEY) | 低脉冲500-1000ms触发开机,绝不永久拉地 |
| 4G_RESET | U3(GPIO,可选) → U5.17(RESET_N) | 内部已连到PWRKEY,一般只接一个即可 |
| 4G_STATUS | U5.20(STATUS) → U3(GPIO或LED) | 运行状态指示 |
| 4G_NETSTAT | U5.21(NET_STATUS) → U3(GPIO或LED) | 网络连接状态指示 |
| 4G_PON_TRIG | U3(GPIO) → U5.96(PON_TRIG) | 从省电模式唤醒,上升沿触发 |
| 4G_ANT | SMA天线接口(与GNSS天线物理隔离) → U5.60(ANT_MAIN),50Ω | |
| 4G_SIM | Nano-SIM卡座 ↔ U5.42-47(USIM接口) | |
| (未使用)4G_ANT_GNSS | U5.49(ANT_GNSS) 悬空不接 | BG95自带GNSS功能本项目不用,已有独立X20P |

## 指示灯 / 按键网络
| 网络 | 连接 | 说明 |
|---|---|---|
| LED_PWR | SYS_3V3 → 限流电阻 → LED(电源指示,常亮) | |
| LED_GNSS | U3(GPIO) → 限流电阻 → LED(定位状态,软件控制闪烁/常亮表示有无定位) | |
| LED_4G | U5.STATUS/NET_STATUS 或 U3 GPIO转发 → LED(4G连接状态) | |
| LED_CHG | 见上方 U6.CHG | |
| SW_BOOT | U3(进入DFU/下载模式的GPIO,具体取决于nRF52840 bootloader方案) → 按键 → GND | |
| SW_RESET | U3.RESET或NRST → 按键 → GND | |
| SW_PWR | U3(GPIO,软件检测长按开关机) → 按键 → GND | 或直接控制U6的CE/系统电源开关 |

## 待布局阶段确定
- nRF52840的具体GPIO编号(SPI/UART/I2C分配给哪些物理Pin),因为该芯片是pin-crossbar架构,没有固定引脚,需要等确定封装/模块方案后再定
- MCU与BG95之间的UART电平是否需要电平转换(BG95是1.8V域逻辑,需核实nRF52840 GPIO电压域是否兼容,一般nRF52840运行电压可低至1.8V,但需在布局阶段确认整体供电域规划)


## 电源网络(2026-11-29 补充,详见 docs/battery-power-architecture.md)
| 网络 | 连接 | 说明 |
|---|---|---|
| USB_5V | J1(USB-C).VBUS → U6(BQ24074).IN(pin13) | |
| BAT+ | 锂电池(BT1) ↔ U6.BAT(pin2,3) | |
| SYS_OUT | U6.OUT(pin10,11) → U4.VIN + U9.IN + U10.IN | **接法A:三路都直接接电池侧,不经过U4二次降压** |
| SYS_3V8 | U4(TPS63802)输出 → U5(BG95-M3).VBAT_BB(32,33)+VBAT_RF(52,53) | |
| SYS_3V3_RF | U9(TPS7A20)输出 → U1(X20P).VCC(33,34) | X20P专用,低噪声LDO |
| SYS_3V3_DIG | U10(TPS7A02)输出 → U3(MCU)+U2(IMU)+U8(Flash)电源脚 | |
| GND | 全局地 | |
| CHG_LED | U6.CHG(pin9,开漏) → LED(充电状态) + 限流电阻 | |
| PGOOD_LED | U6.PGOOD(pin7,开漏) → LED(电源正常) + 限流电阻 | |
| BATT_WARN | U11(TPS3780).OUT1(开漏) → 上拉3.3V → U3(MCU)GPIO中断1 | 约3.5V预警 |
| BATT_CRIT | U11(TPS3780).OUT2(开漏) → 上拉3.3V → U3(MCU)GPIO中断2 | 约3.1V最后保底 |
| BATT_SENSE1 | SYS_OUT → 分压电阻 → U11.SENSE1 | |
| BATT_SENSE2 | SYS_OUT → 分压电阻 → U11.SENSE2 | |

## 补充说明
- X20P的省电控制走软件指令(UBX-RXM-PMREQ),不需要额外电源开关芯片
- BG95的PSM唤醒用PON_TRIG(已在4G网络表中列出),同样不需要额外开关
- 两颗3.3V LDO分轨供电,是为了让X20P独占低噪声电源,避免数字电路噪声通过电源耦合影响GNSS精度
