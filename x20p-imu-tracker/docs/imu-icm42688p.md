# ICM-42688-P 选型细节(TDK InvenSense,DS-000347 Rev1.6)

## 基本参数
- 封装:2.5 x 3 x 0.91mm, 14-Pin LGA
- 供电:VDD 1.71–3.6V,独立的数字IO供电 VDDIO 1.71–3.6V(两路可以不同电压,也可以共用3.3V)[@a8b897 @db1663]
- 接口:支持 I3CSM(最高12.5MHz SDR/25Mbps DDR)、I2C(最高1MHz)、SPI(最高24MHz,3线或4线)[@c3f376]
- 低噪声模式6轴电流:0.88mA [@a8b897]
- 温度范围:-40°C to +85°C [@c3f376]

## 官方引脚定义(14脚LGA,来自TDK EVB原理图 ICM-4268X_EVB_Sch)[@fe59bd]

| 脚号 | 名称 | 说明 |
|---|---|---|
| 1 | AP_AD0 / AP_SDO | I2C地址选择位0 / SPI模式下为数据输出(MISO) |
| 2 | RESV | 保留,悬空 |
| 3 | RESV | 保留,悬空 |
| 4 | INT1 | 中断输出1,接MCU GPIO |
| 5 | VDDIO | 数字IO电源,1.71–3.6V |
| 6 | GND | 接地 |
| 7 | RESV | 保留,悬空 |
| 8 | VDD | 模拟/数字核心电源,1.71–3.6V |
| 9 | INT2 | 中断输出2(可配置为FSYNC输入),接MCU GPIO |
| 10 | RESV | 保留,悬空 |
| 11 | RESV | 保留,悬空 |
| 12 | AP_CS | SPI模式下为片选(低有效);I2C模式下需接VDDIO |
| 13 | AP_SCL / AP_SCLK | I2C时钟 / SPI时钟 |
| 14 | AP_SDA / AP_SDIO / AP_SDI | I2C数据 / SPI数据输入(MOSI) |

## 外部元件(照官方EVB电路,实际验证过的参数)[@fe59bd]
- VDD、VDDIO 各并一颗 0.1µF 去耦电容,紧贴引脚
- EVB上另加 1µF 做整体滤波(C2/C4位置)
- I2C模式:SCL/SDA各需 10kΩ 上拉电阻(接到VDDIO)
- SPI模式(4线):AP_CS 接 MCU 的CS,不用上拉;I2C/I3C功能随之关闭
- AP_AD0 接法决定 I2C 从机地址 bit0(接GND或VDDIO选择0x68/0x69,具体以寄存器手册为准)

## 本项目选用接口
建议用 **SPI(4线)** 接 MCU(与 u-blox X20P 的 UART/I2C 区分开,减少总线冲突),理由:
- SPI速度更快(24MHz vs I2C 1MHz),配合IMU高采样率(最高32kHz内部ODR)更合适
- 避免和X20P共用I2C总线时的地址/时序冲突

## 与X20P的时间同步
- X20P 的 TIMEPULSE(1PPS,引脚53)可接到 ICM-42688-P 的 INT2(配置为FSYNC输入),实现GNSS时间戳和IMU采样对齐,这对标定IMU和GNSS融合精度很重要。

## 待你确认
- AP_AD0 / AP_CS 的具体接法(I2C还是SPI模式)最终要看你选的MCU外设资源,如果MCU SPI口紧张也可以退回I2C。
