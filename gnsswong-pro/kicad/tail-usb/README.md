# GNSSWong Pro 可更换 USB-C 尾板

KiCad 原理图采用已有 USB4105 电源版符号，CC1/CC2 各 5.1 kΩ 下拉。输入 VBUS 和两路 CC 使用 TPD1E10B06DYA 抑制 ESD，VBUS 经过 0.5 A 保持电流自恢复保险丝后输出 USB_5V。尾板只接默认 5 V。保险丝用于故障保护，正常 USB 输入限流继续由八层板 BQ25798 承担。保险丝仍需按发热、阻值及温度下的保持电流选实际料号。 [TI TVS 数据手册](https://www.ti.com/lit/ds/symlink/tpd1e10b06.pdf)

锁扣排线座试用 Hirose FH12-10S-0.5SH，1–4 接 GND、5–6 空置、7–10 接 USB_5V。主板端需要新增同规格座，尾板上的 CC 下拉不能与原侧口并联使用。FPC Pin 1 和接触面方向需要用装配图确认，电源触点并联需通过压降温升测试。

## 板深与外壳尾槽

尾板外形定为 **27 × 14.5 mm**，四角 1.4 mm 倒角，两孔 Ø2.2、孔距 22 mm 基准保留。J1（USB-C）在 F.Cu、J2（FPC）在 B.Cu，J2 由 (13.5, 12.35) 前移到 (13.5, 11.2)。

深度不是由板子本身决定，而是两个连接器的占位：J1 金属壳沿 +Y 占 7.4 mm，J2 的 courtyard 从原点向 J1 方向伸 3 mm（含锁扣抬起行程）。J2 再往前 J1 的四个壳固定脚就落进 J2 的 courtyard，因此 J2 原点最近 11.2 mm；再算 MP 焊盘到板边 0.5 mm，最小合法板深约 13.6 mm，取 14.5 mm。

外壳尾槽原是 27.4 × 10 mm（`mechanical/solar74/build.py` 的 `tray`），槽底到电池机尾端只有约 10.15 mm，尾板放不进。已把尾槽加深到 27.4 × 14.9 mm，电池、鼓胀预留、导热垫和背面太阳能片前移 5.1 mm，GNSS 天线前移 3 mm，电池机尾端到尾板内缘留 0.5 mm、电池前端到天线留 4.4 mm。外壳只改了坐标，尚未重跑 `build.py step` 与 `verify.py`（本机无 OCP），合装前必须复验。

主板端的 FH12 座本轮试过但没成：机尾边底面已排满，而 FPC 又不能从电池底下走线，座子只能贴近机尾。约束和三个候选见 [尾板 FPC 在主板上落座的可行位置](../../docs/tail-fpc-seat.md)，原理图与板子已恢复原状。

## 布线

J2 只带 GND（1–4）和 USB_5V（7–10），5、6 空置。整板用 Freerouting 重布：84 段 0.2 mm 走线、4 个 0.6/0.3 mm 过孔，`kicad-cli pcb drc` 0 违规、0 未连接，原理图一致性为空。原手工布线已随板深调整重做，比较 UUID 无意义，以本报告的 DRC 为准。

## 复现

在本目录运行 `build_schematic.py`，KiCad CLI 以 kicadxml 格式导出 netlist，再把该文件路径传给 KiCad Python 运行 `build_placement.py`。`shrink_board.py` 与 `resize_outline.py` 只改 J2 位置和板框，重布后请勿直接覆盖。

F1 已选 Littelfuse 1206L050/15YR，1206 封装，25 °C 保持电流 0.50 A。此值是保险丝规格，充电电流仍由主板充电管理设置。 [Littelfuse 1206L 规格](https://datasheet.lcsc.com/lcsc/1912112237_Littelfuse-1206L050-15YR-A_C315893.pdf)