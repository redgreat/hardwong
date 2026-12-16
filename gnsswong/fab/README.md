# gnsswong v1.1 生产文件包

2026-12-15 从 EasyEDA Pro 导出,板框实测 **67.31 × 53.34 mm**(4 层板)。

## 文件

| 文件 | 用途 |
|---|---|
| `gerber-gnsswong-v1.1.zip` | Gerber 全套:4 铜层(GTL/G1/G2/GBL)+阻焊+丝印+钢网+板框+PTH/NPTH 钻孔+飞针测试文件 |
| `PickAndPlace-gnsswong.xlsx` | 贴片坐标,65 个元件(双面贴装) |
| `BOM-gnsswong.xlsx` | 物料清单,32 个唯一料号,含 LCSC 编号 |

## 导出时 DRC 状态:7 项(全部为例外,详见 docs/drc-exceptions.md)

- 1 × USB 差分对长度差(~147mil,USB FS 容忍度 cm 级,接受)
- 6 × 孔内焊盘小过孔(d12/6、d16/8,嘉立创工艺能力内,有意为之)
- **零间距违规、零未连接网络**

## 嘉立创下单参数建议

- 层数:4 层;尺寸:67.31 × 53.34mm;板厚:1.2mm(按设计);阻焊:黑色/绿色均可
- 阻抗:馈线按 50Ω 自行控制线宽,可不选收费阻抗管控(原型);如需严格选阻抗管控+JLC04161H 叠层复核
- 最小孔径:孔内焊盘过孔 0.15mm(6mil)——确认下单工艺勾选支持,或选"盘中孔"工艺(树脂塞孔+电镀填平)更稳妥但加价
- 贴片:双面;钢网:双面各一

## 重新导出

EDA 桥接连接状态下:

```
node scripts/eda_exec.mjs --timeout 120000 scripts/gerber_export2.js   # gerber(输出 base64 需解码,见 git 历史)
node scripts/eda_exec.mjs --timeout 120000 scripts/fab_export.js       # pnp + bom
```
