# DRC 分诊（2026-12-17 23:45）—— 1252 条违规的真相与处置顺序

`test_route.kicad_pcb`（105×63mm 扩展板）在 kicad-cli 10.0 下完整跑 DRC，项目上下文齐全（`.kicad_pro`/`.kicad_dru` 同目录）：

```
kicad-cli pcb drc --format json -o drc_now.json test_route.kicad_pcb
→ 1252 条违规，21 个未连接项
```

## 一、按类型分档

| 档 | 类型 | 数量 | 性质 |
|---|---|---|---|
| 电气错误 | shorting_items | 19 | 真短路，必须修 |
| 电气错误 | tracks_crossing | 3 | 同层交叉 |
| 规则错误 | items_not_allowed | 3 | 器件/过孔落进禁布区（天线净空） |
| 规则错误 | track_width | 3 | 线宽越界（0.02~0.065mm 残段） |
| 焊接 | solder_mask_bridge | 5 | 阻焊桥，U1-16 周边 |
| 热焊 | starved_thermal | 2 | J1 SH 焊盘热焊条不足 |
| 封装 | courtyards_overlap | 1 | U17 与 C6 |
| 钻孔 | drill_out_of_range | 1 | 已修（本次引入的 0.25/0.15 过孔，钻径 0.15 < 项目 0.2 下限，已删除） |
| 净空 | clearance | 211 | 与既有走线/焊盘/过孔间距不足 |
| 净空 | hole_clearance | 199 | 孔到铜间距不足 |
| 工艺 | holes_co_located | 199 | 多个过孔叠在同一位置（重复注入遗留） |
| 工艺 | hole_to_hole | 157 | 孔间距不足 |
| 清理 | isolated_copper | 199 | 孤立铜皮碎片 |
| 清理 | track_dangling | 188 | 悬空线头 |
| 清理 | via_dangling | 54 | 悬空过孔 |
| 连通 | unconnected_items | 21 | 未连接（多为 0.125mm 一格断口） |

## 二、短路清单（19，全部可定位）

- **U1 周边 5 条**：`/CHG_ILIM` 与 U1-16（/BAT_NTC）在 (24.9~25.35, 21.9~22.9) 相碰，并连带 4 条阻焊桥；`/CHG_SW2` 过孔与 U1-1（CHG_STAT_N）在 (21.6,26.1) 相碰。
- **In4.Cu 长途 2 条**：`/LTE_SW2` 撞 `/PWR_I2C_SCL`（该线在 In4 上 28.4mm 长线，横贯 (30,51.5)~(53.5,51.4)）。
- **In3.Cu 面内 4 条**：`/SIM_DATA`(31.9mm) 撞 `/SIM_RST` 过孔；`/LCD_BLA`(17.5mm) 与 `/WATER_ADC` 过孔互撞；(48,32.75) 一带双向重叠。
- **过孔撞线 5 条**：`/GNSS_PPS` 过孔 (56.75,22.25)/(60.38,22.25) 同时压 In1 的 `/LTE_REG_FB_INT` 与 `/SENS_I2C_SDA`；`/KEY_POWER`(In4, 8.3mm) 压 GND 过孔 (51.25,26.75)；`/PWR_I2C_SDA`(B.Cu, 13.2mm) 夹在 `/LCD_MOSI` 与 `/LTE_RTS_1V8` 过孔中间。
- **B.Cu/In4 交汇 2 条**：`RGB_DIN`(In4, 23.3mm) 撞 `/SYS_RAW` 过孔；GND 过孔 (47.25,24.25) 同时压 `/CHG_INT_N`(In3) 与 `/KEY_RECORD`(In4)。

成因清楚：这些是机器布线 + 逐一注入阶段留下的同层叠压，属于"注入时只校验了本网、没复检全局"的典型残留。

## 三、禁布区与封装类

- `items_not_allowed`：(50.17,3.35) 的 GND 过孔落在 **ANT2_ADCP001_50x12_KEEPOUT** 内；(55.75,10.88) 的 `/SIM_RST` 过孔落在北侧 LTE 天线净空。按项目约定，天线净空内禁过孔——这两处必须迁出或改表层走线。
- `courtyards_overlap`：U17 与 C6，(47.2,34.45) 与 (50,27) 之间封装重叠，需挪件。
- `starved_thermal`：J1（USB-C）SH 焊盘在 In4 GND 面上热焊条 < 2 根。

## 四、未连接 21 条的构成

7 个整网孤岛（本文第五节）+ 14 处"走线差一格没搭上"的断口，例如：

- `/EMMC_D0` B.Cu 0.6mm 段 与 0.1mm 段 之间（压缩器把末段截短一格）
- `/PWR_I2C_SDA`、`/BAT_NTC`、`/CHG_PMID`、`/KEY_BACK`、`/TAMPER_LIGHT_ADC`：走线 ↔ 过孔之间 0.125mm 缺口
- `/MCU_LTE_PWRKEY_CTL`：U16-92 焊盘与 In3 段之间
- `/FUEL_ALRT_N`：U16-126 焊盘与 F.Cu 4.52mm 段之间；过孔与 B.Cu 段之间

这类断口都是**零成本的**：把线段端点延伸到焊盘中心/过孔中心即可，不需要拆改。

## 五、7 个整网孤岛（真难题）

| 网 | 孤岛 | 几何 | 试探结论 |
|---|---|---|---|
| /BARO_INT | U16-2 ↔ U7-7 | 相距 9.75mm，U7 侧有死端过孔 (40.35,17.3) | A* 无路（核心饱和） |
| /CHG_BTST2 | C15-1 ↔ U1-19 | 3.10mm，B.Cu 同层 | A* 14551 迭代无路 |
| /CHG_SDRV | C17-1 ↔ U1-24 | 9.25mm | 直线被 `/SYS_RAW` 双段堵死 |
| /FUEL_ALRT_N | U16-126 ↔ U18-8 | **42.9mm** 跨板 | 需走南通道潜降 |
| /IMU_SCK | U16-40 ↔ U5-13 | 21.3mm | 直线被 LTE_RF / TAMPER 堵 |
| /SYS_RAW | U15-3 单焊盘 | 最近同网铜 2.76mm 外（(59,52) 过孔） | A* 5513 迭代无路；In3 SYS_RAW 面只覆盖 x≤51，够不着 |
| GND | U16-48 / U16-70+U9-5 / U16-107 / U15-24 | 均在 0.5mm 间距 LQFP 与 QFN 的引脚林中 | 0.3/0.2 过孔全部净空越界；0.45/0.2 更不行 |

**关键约束（本轮实测）**：

1. 0.5mm 间距 LQFP（U16 = STM32U5A9ZJT6Q）**两根相邻焊盘之间放不下任何走线**：间隙 0.2mm，而 `w/2 + 0.13` 最小需 0.205mm。所以只能沿焊盘轴线外引，不能横穿。
2. 项目规则：`min_through_hole_diameter 0.2`、`min_via_diameter 0.25`、`min_via_annular_width 0.04` → **最小合法过孔是 0.3/0.2**（环宽 0.05）。0.25/0.15 是违规的（本次已删除一个自造违规）。
3. GND/`+3V3` 平面都是**碎裂的**：In1 GND 主面 4656mm²，但有 10 个 7~199mm² 的孤片；只落在孤片上的过孔**不连通主岛**。落盘判据必须"落在主面多边形内"，本轮已加入工具。
4. 只是"路上堵"的部分（如 GND U16-107）其实有解：A* 能从焊盘所在层出发绕到主面上，但**必须强制首段在焊盘层**，否则会得出"看起来连通、实际接不上焊盘"的假路径（本轮踩过并修正）。

## 六、本轮已完成 / 工具资产

- `+3V3` 整网连通：U5-5 补 0.3/0.2 过孔落 In2 主面；U7-1+U7-10 经 23 段 + 2 过孔落 In2 主面。孤岛数 3 → 1（断网 8 → 7）。
- 新增工具（`gnsswong-pro/tools/`，均带干跑/备份/逐段校验）：
  - `mcp_call.py`：kicad-mcp 的 stdio 命令行桥（本会话可用全部 92 个工具）
  - `probe_broken.py`：断网体检（孤岛、最近焊盘对、直线/肘形/过孔落盘可行性）
  - `plane_stitch.py`：平面缝合（过孔螺旋搜索 + 主面判据 + 短接线）
  - `land_route.py`：孤岛 → 合法落盘点的 A*（支持 pair 模式两点直连、焊盘层强制起步）
  - `render_window.py`：铜皮窗口渲染（F/In3/In4/B 分色 + 焦点网高亮），用于人眼判读饱和区
  - `exactcopper.py` / `exactcheck.py` / `astroute4.py`：沿用旧链，`astroute4` 新增 `start_layers` 支持

## 八、本轮执行结果（2026-12-18 00:10）

| 指标 | 起始 | 现在 | 变化 |
|---|---|---|---|
| DRC 违规总数 | 1252 | **760** | -39% |
| error 级 | ~245 | **245** | 持平（结构未动） |
| 未连接项 | 21 | **13** | -38% |
| 整网孤岛 | 8 个网 | **5 个网** | /CHG_SDRV、/FUEL_ALRT_N、+3V3 已通 |
| holes_co_located | 199 | **0** | 重复过孔全清 |
| clearance | 211 | **12** | 绝大多数是陈旧覆铜假报，重铺后消失 |
| hole_to_hole | 157 | **68** | 重复过孔 + 20 个过孔钻径降到 0.2 |

已落地的改动（每步都带 `bak-pre-*` 备份 + oracle 复验）：

1. **断口延伸 9 处**（`heal_gaps.py`）：`/PWR_I2C_SDA`、`/KEY_BACK`、`/EMMC_D0`、`/BAT_NTC`、`/CHG_PMID`、`/CHG_SDRV`、`/FUEL_ALRT_N` 的走线↔过孔/焊盘缺口补齐 → 未连接 21→12，`/CHG_SDRV`、`/FUEL_ALRT_N` 两网转通。
2. **重复过孔清理 175 个**（`cleanup.py --dups`）：同名网同一位置的叠孔合并 → holes_co_located 199→0。
3. **覆铜重铺**（MCP `fill_zones`）：clearance 211→12，是本次最大单项收益——原 DRC 大量报告来自注入前的陈旧 fills。
4. **过孔钻径收缩 20 个**（`via_slim.py`）：只降钻径不动盘径（0.4/0.3/0.25 → 0.2），hole_to_hole 157→68、hole_clearance 局部缓解。
5. **`+3V3` 三处缝合**：U5-5 落盘过孔、U7 组 A* 走线+落盘、R33/R36/U16-17 组 A* 走线+落盘 → 三网合一，整网连通。
6. **回滚的三个尝试**（都验证过不可取）：`isolated_copper` 用"永远移除孤岛"一把清（会把 +3V3 三焊盘赖以连通的碎片删掉）、按 `track_dangling` 批量删线（T 型中跨连接会断，断网 5→36）、端点全量吸附（clearance 12→37）。

## 九、本轮踩到的坑（后续必须遵守）

1. **自定义形状焊盘（PAD_SHAPE_CUSTOM）不能按名义尺寸算**：U1-16（BAT_NTC）名义 0.19×0.19，实际铜箔 bbox 0.9×0.7，横跨到 U1-17 旁边。`exactcopper.py` 已改为自定义焊盘取 bbox；否则任何基于该模型的"净空通过"都是假阳性。
2. **同网过孔也要查孔间距**：落盘点只查 copper clearance 会漏 hole_to_hole（曾把过孔放在既有 +3V3 过孔 0.028mm 处）。`land_route.py` 已加 `hole_ok()` 对全部孔（含 PTH 焊盘）做 0.25mm 判定。
3. **落盘必须落在主面多边形内**：In1 GND 主面 4656mm²，孤片 7~199mm²；落在孤片=白干（曾两次无效缝合）。`--minarea` 判据已固化。
4. **A* 首段必须与焊盘同层**：否则得到"看着连通、实际没接上焊盘"的假路径（U16 GND 引脚那次）。
5. **`track_dangling` 不是删除依据**：KiCad 会把中跨 T 型连接的末端也判 dangling，删了就断网。
6. **`pcbnew` 会话内 `Remove()` 之后再查 `GetConnectivity()` 会崩**：改动后要重新 `LoadBoard` 再验证。
7. **重铺会改变真实连通性**：某些"已连通"其实靠一块超小孤岛维持，重铺后即断开（+3V3 的 R33/R36/U16-17 组就是这样暴露的），因此每次重铺后必须重跑 oracle。

## 十、剩余工作（下一步的确定清单）

1. **17 条短路 + 4 条同层交叉**（真错误，需逐条局部拆改）：
   - U1 周边：`/CHG_ILIM` 需从东侧绕入 U1-17（西侧被 U1-16 自定义铜箔堵死，0.4mm 间距放不下 0.12 线）；`/CHG_SW2` 过孔 (22.125,26.125) 压 U1-1，需移位。
   - In4：`/LTE_SW2` 与 `/PWR_I2C_SCL`（28.4mm 长线）交叉，建议把长线改层或重布。
   - In3/F：`/SIM_DATA`↔`/SIM_CLK`、`/SENS_I2C_SDA`↔`/SIM_RST`、`/SENS_I2C_SCL`↔`/SIM_RST`、`/LCD_BLA`↔`/WATER_ADC` 过孔。
   - 单点多撞：GND 过孔 (47.25,24.25) 同时压 `/CHG_INT_N`(In3)、`/KEY_RECORD`(In4)。
   - `/GNSS_PPS` 过孔压 In1 上的 `/LTE_REG_FB_INT`、`/SENS_I2C_SDA`——顺带暴露"信号走在 In1 地平面"违反 L2 连续参考地设计意图，建议一并迁走。
2. **139 组唯一 hole_clearance**：多数是 0.2 钻过孔与邻近异网铜仅差 0.05~0.1mm。二选一：把项目 `min_through_hole` 的孔铜间距从 0.25 复核到板厂实际（嘉立创标准 0.2），或逐个挪孔。**需要你拍板，因为这是你的验收标准。**
3. **199 条 isolated_copper**：属警告。要么按上面第 6 坑的教训逐片确认可删，要么作为已知项登记（不删不影响功能，只影响铜箔利用率与阻抗一致性）。
4. **5 个封死孤岛**（`/BARO_INT`、`/CHG_BTST2`、`/IMU_SCK`、`/SYS_RAW`、GND×5 片）：A* 在 ±7.5mm 窗口内无解，需要锥形驱逐拆线重布，或改板级决策（U15-3 一带把 `PWR_SYSRAW_In3` 面东延；U16 GND 引脚如需盘中孔则要板厂确认 0.05mm 环宽）。
5. **13 处未连接里的层错配对**：`/BARO_INT`（B.Cu 焊盘 ↔ F.Cu 线）、`/IMU_SCK`（B.Cu 焊盘 ↔ In4 线）、`/MCU_LTE_PWRKEY_CTL`（F.Cu 焊盘 ↔ In3 线）、`RGB_DIN`（B.Cu ↔ In4）、`/SYS_RAW`（F.Cu 线 ↔ B.Cu 焊盘）、`/CHG_BTST2`、`+3V3`、`/TAMPER_LIGHT_ADC`——都缺一个"焊盘直落过孔"那一跳，和上面的封死孤岛是同一批工作。

## 十一、工具清单（本轮新增/改动）

| 脚本 | 用途 | 安全机制 |
|---|---|---|
| `mcp_call.py` | kicad-mcp 的 stdio 命令行桥（92 个工具） | `@args.json` 传参 |
| `probe_broken.py` | 断网体检：孤岛切分、最近焊盘对、直线/肘形/落盘可行性 | 只读 |
| `plane_stitch.py` | 平面缝合：过孔螺旋搜索 + 主面判据 + 短接线 | 干跑默认，`--apply` 前备份 |
| `land_route.py` | 孤岛→合法落盘点的 A*；`-` 为两点直连模式 | 逐段 `check_track`/`check_via` 校验 + 备份 |
| `heal_gaps.py` | 按 DRC 未连接清单补同层缺口 | 逐段净空校验 + 备份 |
| `cleanup.py` | 重复过孔/悬空件清理 | 同网分组、悬空过孔默认保留 |
| `via_slim.py` | 违规过孔只降钻径 | 干跑先报分布 |
| `trim_deadend.py` | 删死端分支，并用 oracle 证明不掉岛 | 掉岛自动回滚 |
| `render_window.py` | 铜皮窗口渲染（分色 + 焦点网高亮） | 只读 |

