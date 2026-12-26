# eMMC 与六键选型（2026-12-12）

## 16 GB eMMC（已定首选）

| 项 | 内容 |
|---|---|
| 首选 | **FORESEE FEMDRW016G-88A43** |
| LCSC | **C2841376** |
| 封装 | FBGA-153，约 11.5×13 mm |
| 规格 | eMMC 5.1，工业温 **−40～+85 °C**，VCC 2.7～3.6 V，VCCQ **1.8 V 或 3.3 V** |
| 接口 | 本机 STM32U5 **4-bit SDMMC @ 3.3 V VCCQ** |
| 备选 | Metorage **MPE3016EH7AQ**（C46970617，HS400 更快但贵/库存少）；Alliance **ASFC16G31M-51BIN**（规格对口，LCSC 常断货，datasheet 已放 `doc/`） |
| 不选 | Kioxia THGAMVG7T13BAIL（仅 −25～85）；MIE3016CH7AQ（−25～85） |

资料：

- Alliance 对照手册：`doc/eMMC_Alliance_ASFC16G31M-51BIN_datasheet.pdf`
- FORESEE 订货页：https://www.lcsc.com/product-detail/C2841376.html
- 原理图注意：VCC/VCCQ 各自去耦、DAT0～DAT3/CMD/CLK 串联电阻预留、RST_n 上拉到 VCCQ

## 六键与独立自锁开关

SW1～6 依次为上、下、确认、返回、软件电源、记录。采购 [C&K KMS221G LFS](https://www.littelfuse.com/assetdocs/littelfuse-c-k-tactile-kms-series-datasheet?assetguid=e4669181-bbf2-4513-a0e8-e0ceb1657663) 六颗，无定位柱侧按版 Y28B22110FP，4.2 × 2.8 mm，高 1.42 mm。四个焊盘按上下两组触点接线。使用一体式硅胶键垫密封，限位由外壳承担。沿 +Y 朝外，采用直推杆，SH 接地。

SW7 采用 [APEM IPR1SAD2](https://www.apem.com/en-us/panel-switches/pushbutton-switches/ip-latching/ipr1sad2) 一颗，安装在壳体，板上只焊两根引线。详见[紧凑接口和装配要求](compact-io.md)。

## `doc/` 已有、可直接落图的器件

| 文件 | 对应器件 |
|---|---|
| `C2976422_…MAX17055…PDF` | 电量计 MAX17055ETB+T |
| `[nRF52840] MDBT50Q-1MV2…` | BLE 模组 Raytac MDBT50Q-1MV2 |
| `tps55288.pdf` / `ul_PTPS55288RPMR.zip` | LTE 电源 TPS55288 |
| `ZED-X20P_*.pdf` | GNSS 模块 |
| `6a018773371ee.pdf` | LCD 对照厂图 |
| `ICM-42688-P.zip` | IMU |
| Quectel 音频指导 | EG915U 音频相关（非 footprint） |
