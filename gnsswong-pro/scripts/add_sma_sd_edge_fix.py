#!/usr/bin/env python3
"""Restore edge SMA, add edge microSD (SPI3), fix SIM/LCD edge placement."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

os.environ.setdefault("KICAD_MCP_KICAD_ROOT", r"E:\Program Files\KiCad\10.0")
os.environ.setdefault("HTTP_PROXY", "http://127.0.0.1:7897")
os.environ.setdefault("HTTPS_PROXY", "http://127.0.0.1:7897")

from kicad_mcp.server import (  # noqa: E402
    add_board_graphics,
    add_symbol_to_schematic,
    add_zone,
    fill_zones,
    get_board_summary,
    import_lcsc_part,
    label_pins,
    list_footprints,
    list_schematic_symbols,
    place_footprints,
    set_board_outline,
    set_symbol_fields,
    update_board_from_schematic,
)

ROOT = Path(r"D:\wangcw\Documents\github\hardwong\gnsswong-pro")
SCH = str(ROOT / "kicad" / "gnsswong_pro.kicad_sch")
PCB = str(ROOT / "kicad" / "gnsswong_pro.kicad_pcb")
PROJ = str(ROOT / "kicad")
BOARD_W, BOARD_H = 100.0, 58.0


def refs() -> set[str]:
    return {s["reference"] for s in list_schematic_symbols(SCH)["items"]}


def main() -> int:
    print("== import DM3AT microSD ==")
    imp = import_lcsc_part(PROJ, ["C114218"], library="LCSC", model=True, overwrite=False)
    print(json.dumps(imp, indent=2, default=str)[:1200])

    sd_fp = "Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5"
    pretty = ROOT / "kicad" / "LCSC.pretty"
    if pretty.exists():
        for p in pretty.glob("*DM3AT*"):
            sd_fp = f"LCSC:{p.stem}"
            break
        for p in pretty.glob("*microSD*"):
            sd_fp = f"LCSC:{p.stem}"
            break

    print("== MCU SPI3 for microSD ==")
    # SDMMC1 = eMMC; SDMMC2 conflicts with LCD/LTE — use SPI3 on free pins
    print(
        json.dumps(
            label_pins(
                SCH,
                "U16",
                {
                    "132": "SD_SCK",   # PB3 SPI3_SCK
                    "134": "SD_MOSI",  # PB5 SPI3_MOSI -> CMD/DI
                    "133": "SD_MISO",  # PB4 SPI3_MISO <- DAT0/DO
                    "110": "SD_CS",    # PA15 GPIO CS -> DAT3
                    "28": "SD_DET",    # PC2 card detect
                },
                project_dir=PROJ,
                global_nets=["SD_SCK", "SD_MOSI", "SD_MISO", "SD_CS", "SD_DET", "+3V3", "GND"],
            ),
            indent=2,
            default=str,
        )[:1000]
    )

    print("== J6 edge SMA on GNSS_EXT_ANT ==")
    if "J6" not in refs():
        out = add_symbol_to_schematic(
            SCH,
            lib_id="Connector:Conn_Coaxial",
            assignments={"1": "GNSS_EXT_ANT", "2": "GND"},
            reference="J6",
            value="SMA edge bulkhead",
            footprint="Connector_Coaxial:SMA_Amphenol_132289_EdgeMount",
            x=820,
            y=200,
            global_nets=["GNSS_EXT_ANT", "GND"],
            project_dir=PROJ,
        )
        print("J6", out.get("reference"), out.get("warnings"))
        set_symbol_fields(
            SCH,
            "J6",
            {
                "Description": "Edge-mount SMA; use with R4=0R (populate) and R5=DNP for external GNSS antenna",
            },
            project_dir=PROJ,
        )

    print("== J11 microSD edge ==")
    if "J11" not in refs():
        out = add_symbol_to_schematic(
            SCH,
            lib_id="Connector:Micro_SD_Card_Det_Hirose_DM3AT",
            assignments={
                "1": "SD_DAT2",      # pull-up only in SPI mode
                "2": "SD_CS",        # DAT3 = CS in SPI
                "3": "SD_MOSI",      # CMD = DI
                "4": "+3V3",
                "5": "SD_SCK",
                "6": "GND",
                "7": "SD_MISO",      # DAT0 = DO
                "8": "SD_DAT1",      # pull-up
                "9": "SD_DET",       # DET_B
                "10": "GND",         # DET_A -> GND (active when inserted depends on mech)
                "SH": "GND",
            },
            reference="J11",
            value="microSD DM3AT push-pull",
            footprint=sd_fp,
            x=860,
            y=200,
            global_nets=["SD_SCK", "SD_MOSI", "SD_MISO", "SD_CS", "SD_DET", "SD_DAT1", "SD_DAT2", "+3V3", "GND"],
            project_dir=PROJ,
        )
        print("J11", out.get("reference"), out.get("warnings"))
        set_symbol_fields(
            SCH,
            "J11",
            {"LCSC": "C114218", "MPN": "DM3AT-SF-PEJM5", "Description": "Edge push-pull microSD; SPI3 + eMMC overflow"},
            project_dir=PROJ,
        )

    # Pull-ups for unused DAT1/DAT2 in SPI mode
    for ref, net, x in [("R54", "SD_DAT1", 900), ("R55", "SD_DAT2", 940)]:
        if ref not in refs():
            add_symbol_to_schematic(
                SCH,
                lib_id="Device:R",
                assignments={"1": "+3V3", "2": net},
                reference=ref,
                value="10k",
                footprint="Resistor_SMD:R_0603_1608Metric",
                x=x,
                y=240,
                global_nets=["+3V3", net],
                project_dir=PROJ,
            )
            print("placed", ref)

    # CS pull-up
    if "R56" not in refs():
        add_symbol_to_schematic(
            SCH,
            lib_id="Device:R",
            assignments={"1": "+3V3", "2": "SD_CS"},
            reference="R56",
            value="10k",
            footprint="Resistor_SMD:R_0603_1608Metric",
            x=980,
            y=240,
            global_nets=["+3V3", "SD_CS"],
            project_dir=PROJ,
        )
        print("placed R56")

    print("== sync PCB ==")
    upd = update_board_from_schematic(SCH, PCB)
    print(json.dumps(upd, indent=2, default=str)[:1500])

    # Rectangle outline; SMA edge-mount sits on left edge (footprint overhangs / board edge under barrel)
    # Optional local relief: small rectangular cutout at the SMA site
    set_board_outline(PCB, 0, 0, BOARD_W, BOARD_H, corner_radius=1.5)
    print(
        add_board_graphics(
            PCB,
            shapes=[
                {
                    "type": "rect",
                    "layer": "Edge.Cuts",
                    "width": 0.1,
                    "filled": False,
                    "x": 0.0,
                    "y": 9.0,
                    "width_mm": 2.5,
                    "height_mm": 6.0,
                }
            ],
        )
    )

    on = {it["reference"] for it in list_footprints(path=PCB, limit=400)["items"]}
    placements = [
        # Front = display side: LCD FPC along top edge (horizontal row)
        {"reference": "J8", "x": 42.0, "y": 3.0, "angle": 90, "side": "front"},
        {"reference": "J10", "x": 62.0, "y": 3.0, "angle": 0, "side": "front"},
        {"reference": "U16", "x": 48.0, "y": 26.0, "angle": 0, "side": "front"},
        {"reference": "Y1", "x": 36.0, "y": 26.0, "angle": 0, "side": "front"},
        {"reference": "U3", "x": 20.0, "y": 16.0, "angle": 0, "side": "front"},
        {"reference": "U4", "x": 78.0, "y": 40.0, "angle": 0, "side": "front"},
        {"reference": "U19", "x": 88.0, "y": 16.0, "angle": 0, "side": "front"},
        {"reference": "U11", "x": 62.0, "y": 14.0, "angle": 0, "side": "front"},
        {"reference": "MK1", "x": 70.0, "y": 14.0, "angle": 0, "side": "front"},
        {"reference": "Q1", "x": 62.0, "y": 20.0, "angle": 0, "side": "front"},
        {"reference": "BZ1", "x": 76.0, "y": 22.0, "angle": 0, "side": "front"},
        {"reference": "J9", "x": 36.0, "y": 42.0, "angle": 0, "side": "front"},
        {"reference": "J7", "x": 28.0, "y": 42.0, "angle": 0, "side": "front"},
        {"reference": "J2", "x": 12.0, "y": 42.0, "angle": 90, "side": "front"},
        # Back = UI / cards / antennas
        {"reference": "J6", "x": 1.5, "y": 12.0, "angle": 180, "side": "back"},  # SMA in left notch
        {"reference": "J3", "x": 5.5, "y": 30.0, "angle": 90, "side": "back"},   # Nano-SIM push-push, eject left
        {"reference": "J11", "x": 8.0, "y": 48.0, "angle": 180, "side": "back"}, # microSD mouth to bottom/left edge
        {"reference": "J1", "x": 22.0, "y": 55.0, "angle": 0, "side": "back"},
        {"reference": "ANT1", "x": 84.0, "y": 28.0, "angle": 0, "side": "back"},
        {"reference": "ANT2", "x": 50.0, "y": 5.5, "angle": 0, "side": "back"},
        {"reference": "SW1", "x": 36.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "SW2", "x": 44.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "SW3", "x": 52.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "SW4", "x": 60.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "SW5", "x": 68.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "SW6", "x": 76.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "D3", "x": 84.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "D4", "x": 88.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "D5", "x": 92.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "D6", "x": 96.0, "y": 50.0, "angle": 0, "side": "back"},
        {"reference": "RGB1", "x": 96.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "R50", "x": 84.0, "y": 50.0, "angle": 0, "side": "back"},
        {"reference": "R51", "x": 88.0, "y": 50.0, "angle": 0, "side": "back"},
        {"reference": "R52", "x": 92.0, "y": 50.0, "angle": 0, "side": "back"},
        {"reference": "R53", "x": 96.0, "y": 46.0, "angle": 0, "side": "back"},
        {"reference": "R54", "x": 16.0, "y": 48.0, "angle": 0, "side": "back"},
        {"reference": "R55", "x": 20.0, "y": 48.0, "angle": 0, "side": "back"},
        {"reference": "R56", "x": 24.0, "y": 48.0, "angle": 0, "side": "back"},
        {"reference": "D1", "x": 10.0, "y": 18.0, "angle": 0, "side": "back"},
        {"reference": "R4", "x": 10.0, "y": 14.0, "angle": 0, "side": "back"},
        {"reference": "R5", "x": 72.0, "y": 24.0, "angle": 0, "side": "back"},
        {"reference": "U17", "x": 66.0, "y": 28.0, "angle": 0, "side": "back"},
        {"reference": "U1", "x": 30.0, "y": 44.0, "angle": 0, "side": "back"},
        {"reference": "U13", "x": 18.0, "y": 40.0, "angle": 0, "side": "back"},
        {"reference": "U14", "x": 26.0, "y": 40.0, "angle": 0, "side": "back"},
        {"reference": "U15", "x": 40.0, "y": 44.0, "angle": 0, "side": "back"},
        {"reference": "U18", "x": 18.0, "y": 34.0, "angle": 0, "side": "back"},
    ]
    pl = [p for p in placements if p["reference"] in on]
    print("place", len(pl), "/", len(placements))
    res = place_footprints(board=PCB, placements=pl, drag_tracks=False)
    print("placed", len(res.get("placed") or []), "failed", res.get("failed"))

    items = list_footprints(path=PCB, limit=400)["items"]
    sides = {}
    oob = []
    for it in items:
        sides[it.get("layer", "?")] = sides.get(it.get("layer", "?"), 0) + 1
        x, y = it["position"]["x"], it["position"]["y"]
        # allow SMA slightly past edge into notch
        if it["reference"] == "J6":
            continue
        if x < -1 or y < -1 or x > BOARD_W + 1 or y > BOARD_H + 1:
            oob.append((it["reference"], x, y))
    print("sides", sides, "oob", oob[:10])
    print(json.dumps(get_board_summary(path=PCB), indent=2, default=str)[:900])

    # Docs note
    note = ROOT / "docs" / "storage-antenna-io.md"
    note.write_text(
        """# 存储 / 天线 / 卡座说明

## 掉电存储
- **U17 eMMC 16GB**：NAND Flash，**掉电不丢数据**（非易失）。系统固件、地图缓存、航迹可写在这里。
- **J11 microSD**：容量用尽或需导出时插卡扩展；走 MCU **SPI3**（PB3/PB4/PB5 + PA15 CS），与 eMMC 的 SDMMC1 互不占用。

## Nano-SIM（J3）
- 封装 `JAE SF72S006`：**推挽/抽拉式（push-push）**，不是掀背式。
- 放在板左边，插拔口朝外，避免被电池或壳筋挡住。

## microSD（J11）
- Hirose **DM3AT-SF-PEJM5**（LCSC C114218）：**边插推拉（push-pull）**，口朝板边。

## 外置 GNSS SMA（J6）
- 左边沿 **EdgeMount SMA**，板边挖了约 3.5×8 mm 缺口方便旋钮/螺母。
- 默认 **R5=0Ω（内置陶瓷）**，外置时改焊 **R4=0Ω 且 R5 空贴**。

## 显示排线（J8）
- 在**正面（显示侧）**顶边，不在背面。
- 当前仍是 1.0mm 排针占位；等屏厂 FPC 图纸后换成对应 ZIF/FPC 座。
""",
        encoding="utf-8",
    )
    print("wrote", note)
    return 0


if __name__ == "__main__":
    sys.exit(main())
