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

## 六键（上 / 下 / 确认 / 返回 / 电源 / 记录）

整机仍用**一体硅胶键垫**密封；板上用 6 颗 IP67 轻触开关顶住键柱。

| 项 | 内容 |
|---|---|
| 首选 | **XKB TS-FS66T-C-C** × 6 |
| LCSC | **C406165** |
| 封装 | SMD-4P，6×6 mm，高度 **5.0 mm**，力 2.6 N，IP67，**−30～+85 °C** |
| 备选高度 | TS-FS66T-C-A（C380999，4.3 mm，库存更多）；若硅胶键程偏长可选 C-F（C381001，6.5 mm） |
| 电路 | 各键独立 GPIO 到地，10k 上拉到 3V3；**电源键**另接唤醒 + 长按复位逻辑 |
| 结构 | 开关焊盘位于前壳键区下方；硅胶键垫与壳密封，开关本身 IP67 作第二道防护 |

订货页：https://www.lcsc.com/product-detail/C406165.html

位号建议：`SW_UP` `SW_DOWN` `SW_OK` `SW_BACK` `SW_PWR` `SW_REC`（原理图 SW1～SW6）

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
