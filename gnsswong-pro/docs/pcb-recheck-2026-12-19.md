# GNSSWong Pro 工作板复查 2026-12-19

工作板为 kicad/test_route.kicad_pcb，SHA256 为 5833FBFDF2C6E497BAEE1DAE1250EAA4FF30BD5D7548A2D192FACE199666F315。保留另一份 gnsswong_pro.kicad_pcb。用同名副本配对 gnsswong_pro.kicad_sch 和 test_route.kicad_pro，重铺铜后检查一致性为 0，写回后复跑 DRC 与连通扫描。未更改项目规则。

- U1 的 ILIM、SW2 和 BAT_PACK 调整，C6 向下移动 0.25 mm，SIM_RST、SIM_CLK、SIM_DATA 和 GNSS_RXD 绕出 ANT2 区域。重走 LTE_SW2 和部分信号。IMU_SCK 恢复连通。合并重叠过孔。J1 两个 y=56.22 的 SH 焊盘改为实连地铜，装配时复核焊接热容量。
- DRC 从 745 降到 652，另有 9 项未连接。孔到铜间距 199、孔间距 16、孤铜 199、悬空线 179、悬空过孔 59。两类 199 可能触及报告上限。悬空过孔比原来多 4 项，后续结合实际焊盘连接审查 MAG_INT、TAMPER_LIGHT_ADC、KEY_POWER 和 SYS_RAW。
- 146 个多焊盘网络中 142 个连通。优先修 C15.1 到 U1.19 的 CHG_BTST2，U15.3 到 SYS_RAW，U7.7 到 U16.2 的 BARO_INT。GND 六个焊盘岛，主岛外为 U16.48、U16.70 与 U9.5、U16.107、U15.24、ANT2.2。ANT2 区域仅限制过孔与覆铜，已有 LTE_RF 和 GND 铜线仍需复核，不能直接跨天线净空补地。
- ERC 剩 J8 的 3–12、16–18 共 13 脚及 U5.9 警告。现有 In1.Cu 多处走信号，L2 连续地尚未实现。需复核参考面、开关节点回路、过孔工艺及 eMMC 时序。未改 RF 线，禁止作为生产文件。
