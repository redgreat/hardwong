# gnsswong-pro PCB 布线工具链

连通性战役中建造的 pcbnew 脚本工具链。2026-12-16 自 %TEMP% 抢救迁入。

## 使用注意

- **路径硬编码**：脚本内路径指向 `%TEMP%\exactcopper_live.json` 等，使用前需调整或用环境变量。
- **必须用 KiCad 自带 Python**：`E:\Program Files\KiCad\10.0\bin\python.exe`（系统 Python 无 pcbnew）。
- 板操作前自动备份是惯例；SaveBoard 保真度已验证。

## 模块谱系

| 文件 | 功能 |
|---|---|
| exactcopper.py | 全铜皮精确模型提取（线/焊盘/孔/覆铜多边形→json） |
| exactcheck.py | 间隙检查引擎（含 check_via 全层 barrel 检查） |
| astroute3.py | 6 层状态空间 A* 路由器（barrel 感知+clr0.13） |
| astfix.py | 全量验证器（段+孔） |
| boardedit.py | pcbnew 安全编辑封装（增删线孔/锁定） |
| injectbatch.py | oracle 门禁注入器 |
| seqendgame2.py | 顺序收官管线（逐网布线→验证→注入→刷新） |
| microhop.py | 细网格微跳线缝合批次 |
| stitchscan2.py | 缝合孔位扫描（小孔工艺） |
| isldetail.py | 孤岛焊盘身份识别 |
| oraclecheck.py | 连通岛 oracle（填铜后精确分析） |
| planestitch.py | 平面缝合机（早期版） |
| widthfix.py | 电源宽度批量加宽 |
| evaldrive2.py | SES 评估流水线 |

## 关键教训（嵌入工具基因）

1. 过孔 barrel 穿越全部层——验证必须全层（check_via）
2. 批量布线必须顺序+逐网刷新模型——并行共享模型导致互撞事故
3. DRC 必须带项目上下文（.kicad_pro 同目录）否则虚报 3 倍
4. zone 填充后连通分析才准确（ZONE_FILLER 先行）
