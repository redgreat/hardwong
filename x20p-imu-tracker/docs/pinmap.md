# ZED-X20P 引脚规划(来源:数据手册 R06 Table 12)

| 脚 | 名称 | 连接建议 |
|---|---|---|
| 1,3,12,14,32,37,41,48 | GND | 接地 |
| 2 | RF_IN | 50Ω 走线到天线/滤波/LNA 接口 |
| 4 | ANT_DETECT | 有源天线检测(不用可空) |
| 5 | ANT_OFF | 外部LNA关断(不用可空) |
| 6 | ANT_SHORT_N | 天线短路检测(不用可空) |
| 7 | VCC_RF | 有源天线偏置电源(≤50mA) |
| 19 | GEOFENCE_STAT | 可接MCU GPIO |
| 20 | RTK_STAT | 可接LED/MCU GPIO |
| 26/27 | RXD2/TXD2 | UART2,用于输入RTCM/SPARTN修正 |
| 33,34 | VCC | 3.3V,近脚放去耦电容 |
| 36 | V_BCKP | 备份电源(电池/常供电) |
| 38 | VDD_USB | USB供电 3.0–3.6V |
| 39/40 | USB_DM/DP | USB数据 |
| 42 | TXD/SPI_SDO | UART1 TX → MCU RX |
| 43 | RXD/SPI_SDI | UART1 RX ← MCU TX |
| 44 | SDA/SPI_CS_N | I2C SDA(D_SEL悬空/高) |
| 45 | SCL/SPI_CLK | I2C SCL |
| 46 | TX_READY | 可接MCU GPIO |
| 47 | D_SEL | 悬空=UART/I2C;低=SPI |
| 49 | RESET_N | 可接MCU GPIO(内部上拉10k) |
| 50 | SAFEBOOT_N | 留测试点,上电拉低进安全启动 |
| 51 | EXTINT | 外部中断 |
| 53 | TIMEPULSE | 1PPS,接MCU用于与IMU时间同步 |
| 8-11,13,15-18,21-25,28-31,35,52,54 | Reserved | **悬空**,不要连接 |

> 引脚焊盘位置与封装尺寸请使用 u-blox 官方 Integration Manual 中的推荐 footprint,不要自己按此表臆造坐标。
