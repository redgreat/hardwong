# 尾板 FPC 在主板上落座的可行位置

适用 [八层工作板](../kicad/power-rev/power_rev.kicad_pcb)（100 × 74 mm，X=0 靠 SMA，机尾边 X=100）。尾板见 [可更换 USB-C 尾板](../kicad/tail-usb/README.md)。

本轮把 `Connector_Generic:Conn_01x10` 以 J207 加进原理图（1–4 接 GND、7–10 接 USB_5V、5–6 空置，ERC 0 违规），封装用 `Navigator:Hirose_FH12_Tail`，然后落位、试布线。结论是**现有板面放不下**，已把原理图和板子恢复原状（DRC 0、ERC 0）。下面记录实测约束。

## 三条硬约束

1. **FPC 不能从电池底下走。** 电池顶面在装配 Z=−5，主板底面 Z=−4.425，中间只有约 0.6 mm。所以座子必须贴近机尾，FPC 只在机尾那一小段里走。
2. **机尾边底面（B.Cu）已排满。** 用 courtyard 精确搜索（只算 B.Cu 焊盘、通孔、B.Cu 走线/过孔和底面封装 courtyard），8.4 × 11.6 mm 的可用空位只有两处：板 Y 53–64 和板 Y 0–5。机尾边正中的 Y≈37 被顶面 J203 五向摇杆（92.95, 37）和底面一圈 0603 占死，而尾板 J2 正好在装配 x=0，也就是板 Y=37。
3. **USB_5V 离机尾 65 mm。** 全网 USB_5V 的铜只在板 X 18.3–28.7（靠 J1 侧口），机尾边没有 USB_5V 焊盘。座子放到机尾就得拉一条约 65 mm 的 5 V 走线。

另外，`route_board` 的网格布线器在这块板上跑不完（MCP 调用超时），Freerouting 又会把全网重布，所以这次没能自动补线。

## 三个候选

|方案|做法|代价|
|---|---|---|
|A|把机尾边底面的 0603 往里挪，在板 Y≈37 腾出 8.4 × 11.6 mm|要重排 R50/R51/R52/R53、D5/D6、C130/C140 一带并重新布线，动到已验证的板面|
|B|座子放板 Y 53–64（装配 x≈−22），FPC 斜跨约 22 mm 到尾板|5 V 仍要拉 65 mm；FPC 要斜走，外壳 FPC 通道也得跟着改|
|C|座子放板 X≈25 靠 USB_5V，FPC 沿板边 x 31–37 那条 6 mm 窄带走到机尾|FPC 长约 70 mm，且要占掉板边窄带，装配和维修都别扭|

倾向 A：只有它将 FPC 和 5 V 都留在机尾短距离内，代价是那一片底面器件要重排。B 的 65 mm 5 V 走线在 1 A 下要按 0.5 mm 宽核压降，且斜 FPC 需要外壳让位。C 的 70 mm FPC 在最窄的通道里，装配公差最紧。

## 复现

`kicad_add_symbol_to_schematic` 加 J207 → `kicad_update_board_from_schematic` → `kicad_place_footprints` 落到候选点 → 用 `kicad_route_board`（`keep_existing` + `nets`）补 GND/USB_5V。GND 靠 B.Cu 的 `GND_POUR_B_Cu` 就能连上，只有 USB_5V 需要单独走线。搜索空位时注意开口朝 +X 的封装 pinning 排沿 Y，搜索框是 8.4（X）× 11.6（Y），别用反。