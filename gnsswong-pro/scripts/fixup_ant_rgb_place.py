#!/usr/bin/env python3
"""Fix ANT1/ANT2 to LCSC symbols, add RGB1, finish compact dual-side placement."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

os.environ.setdefault("KICAD_MCP_KICAD_ROOT", r"E:\Program Files\KiCad\10.0")

from kicad_mcp.server import (  # noqa: E402
    add_rule_area,
    add_symbol_to_schematic,
    add_zone,
    fill_zones,
    get_board_summary,
    label_pins,
    list_footprints,
    list_schematic_symbols,
    place_footprints,
    remove_symbols,
    remove_zones,
    set_board_outline,
    set_symbol_fields,
    update_board_from_schematic,
)

SCH = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\gnsswong_pro.kicad_sch"
PCB = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\gnsswong_pro.kicad_pcb"
PROJ = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad"
BOARD_W, BOARD_H = 100.0, 58.0


def refs() -> set[str]:
    return {s["reference"] for s in list_schematic_symbols(SCH)["items"]}


def board_refs() -> set[str]:
    out = list_footprints(PCB, limit=400)
    items = out.get("items") or out.get("footprints") or []
    return {it["reference"] for it in items if isinstance(it, dict) and it.get("reference")}


def main() -> int:
    # Replace Device:Antenna placeholders with proper LCSC parts
    print("== replace ANT1/ANT2 ==")
    if "ANT1" in refs():
        print(remove_symbols(SCH, ["ANT1"], project_dir=PROJ))
    if "ANT2" in refs():
        print(remove_symbols(SCH, ["ANT2"], project_dir=PROJ))

    a1 = add_symbol_to_schematic(
        SCH,
        lib_id="LCSC:BWGNSCNX25-25W2",
        assignments={"1": "GNSS_INT_ANT"},
        reference="ANT1",
        value="BWGNSCNX25-25W2",
        footprint="LCSC:ANT-TH_L25.0-W25.0",
        x=900,
        y=80,
        global_nets=["GNSS_INT_ANT", "GND"],
        project_dir=PROJ,
    )
    print("ANT1", a1.get("reference"), a1.get("warnings"))
    set_symbol_fields(
        SCH,
        "ANT1",
        {"LCSC": "C784397", "MPN": "BWGNSCNX25-25W2", "Description": "25x25 GNSS ceramic onboard"},
        project_dir=PROJ,
    )

    a2 = add_symbol_to_schematic(
        SCH,
        lib_id="LCSC:ADCP001",
        assignments={
            "1": "LTE_RF",  # IN
            "2": "GND",
            "3": "NC_ANT2_3",
            "4": "NC_ANT2_4",
            "5": "GND",
            "6": "GND",
            "7": "GND",
        },
        reference="ANT2",
        value="ADCP001",
        footprint="LCSC:ANT-SMD_ADCP001",
        x=980,
        y=80,
        global_nets=["LTE_RF", "GND"],
        project_dir=PROJ,
    )
    print("ANT2", a2.get("reference"), a2.get("warnings"))
    set_symbol_fields(
        SCH,
        "ANT2",
        {"LCSC": "C42414495", "MPN": "ADCP001", "Description": "4G internal antenna onboard"},
        project_dir=PROJ,
    )

    print("== RGB1 ==")
    if "RGB1" not in refs():
        rgb = add_symbol_to_schematic(
            SCH,
            lib_id="LCSC:WS2812B_C9900011976",
            assignments={"1": "+3V3", "2": "NC_RGB_DOUT", "3": "GND", "4": "RGB_DIN"},
            reference="RGB1",
            value="WS2812B-2020",
            footprint="LCSC:LED-SMD_4P-L2.0-W1.8-TL",
            x=1180,
            y=60,
            global_nets=["RGB_DIN", "+3V3", "GND"],
            project_dir=PROJ,
        )
        print("RGB1", rgb.get("reference"), rgb.get("warnings"))
        set_symbol_fields(SCH, "RGB1", {"LCSC": "C9900011976", "MPN": "WS2812B"}, project_dir=PROJ)
        # NC DOUT
        from kicad_mcp.server import mark_pins_unused

        print(mark_pins_unused(SCH, "RGB1", pin_numbers=["2"], project_dir=PROJ))

    # Better LED footprints
    for ref, fp, lcsc in [
        ("D3", "LCSC:LED0603-RD", "C2286"),
        ("D4", "LCSC:LED-SMD_L1.6-W0.8-R-RD", "C72043"),
        ("D5", "LCSC:LED-SMD_L1.6-W0.8-R-RD", "C72043"),
        ("D6", "LCSC:LED0603-R-RD_WHITE", "C2290"),
    ]:
        if ref in refs():
            set_symbol_fields(SCH, ref, {"Footprint": fp, "LCSC": lcsc}, project_dir=PROJ)

    # Ensure LED/RGB MCU nets still labeled
    print(
        label_pins(
            SCH,
            "U16",
            {"57": "LED_FIX", "60": "LED_NET", "61": "LED_PWR", "45": "RGB_DIN"},
            project_dir=PROJ,
            global_nets=["LED_FIX", "LED_NET", "LED_PWR", "RGB_DIN"],
        )
    )

    print("== sync PCB ==")
    upd = update_board_from_schematic(SCH, PCB)
    print(json.dumps(upd, indent=2, default=str)[:1800])

    print(set_board_outline(PCB, 0, 0, BOARD_W, BOARD_H, corner_radius=1.5))

    placements = [
        {"reference": "J8", "x": 50.0, "y": 4.5, "angle": 0, "side": "front"},
        {"reference": "J10", "x": 68.0, "y": 4.5, "angle": 0, "side": "front"},
        {"reference": "U16", "x": 48.0, "y": 26.0, "angle": 0, "side": "front"},
        {"reference": "Y1", "x": 36.0, "y": 26.0, "angle": 0, "side": "front"},
        {"reference": "U3", "x": 18.0, "y": 14.0, "angle": 0, "side": "front"},
        {"reference": "U4", "x": 78.0, "y": 40.0, "angle": 0, "side": "front"},
        {"reference": "U19", "x": 88.0, "y": 14.0, "angle": 0, "side": "front"},
        {"reference": "U11", "x": 62.0, "y": 12.0, "angle": 0, "side": "front"},
        {"reference": "MK1", "x": 70.0, "y": 12.0, "angle": 0, "side": "front"},
        {"reference": "Q1", "x": 62.0, "y": 18.0, "angle": 0, "side": "front"},
        {"reference": "BZ1", "x": 76.0, "y": 20.0, "angle": 0, "side": "front"},
        {"reference": "J9", "x": 36.0, "y": 40.0, "angle": 0, "side": "front"},
        {"reference": "J7", "x": 28.0, "y": 40.0, "angle": 0, "side": "front"},
        {"reference": "J2", "x": 10.0, "y": 40.0, "angle": 90, "side": "front"},
        {"reference": "C59", "x": 36.0, "y": 22.0, "angle": 0, "side": "front"},
        {"reference": "C60", "x": 40.0, "y": 22.0, "angle": 0, "side": "front"},
        # back power / storage
        {"reference": "U1", "x": 18.0, "y": 46.0, "angle": 0, "side": "back"},
        {"reference": "U13", "x": 8.0, "y": 46.0, "angle": 0, "side": "back"},
        {"reference": "U14", "x": 26.0, "y": 46.0, "angle": 0, "side": "back"},
        {"reference": "U15", "x": 40.0, "y": 46.0, "angle": 0, "side": "back"},
        {"reference": "U18", "x": 12.0, "y": 38.0, "angle": 0, "side": "back"},
        {"reference": "U17", "x": 66.0, "y": 28.0, "angle": 0, "side": "back"},
        {"reference": "U5", "x": 36.0, "y": 14.0, "angle": 0, "side": "back"},
        {"reference": "U6", "x": 42.0, "y": 12.0, "angle": 0, "side": "back"},
        {"reference": "U7", "x": 46.0, "y": 14.0, "angle": 0, "side": "back"},
        {"reference": "U10", "x": 54.0, "y": 12.0, "angle": 0, "side": "back"},
        {"reference": "U8", "x": 58.0, "y": 40.0, "angle": 0, "side": "back"},
        {"reference": "U9", "x": 64.0, "y": 40.0, "angle": 0, "side": "back"},
        {"reference": "U12", "x": 50.0, "y": 40.0, "angle": 0, "side": "back"},
        {"reference": "U2", "x": 10.0, "y": 14.0, "angle": 0, "side": "back"},
        {"reference": "Q2", "x": 48.0, "y": 50.0, "angle": 0, "side": "back"},
        {"reference": "Q3", "x": 54.0, "y": 50.0, "angle": 0, "side": "back"},
        {"reference": "Q4", "x": 58.0, "y": 36.0, "angle": 0, "side": "back"},
        {"reference": "Q5", "x": 64.0, "y": 36.0, "angle": 0, "side": "back"},
        {"reference": "L5", "x": 34.0, "y": 50.0, "angle": 0, "side": "back"},
        {"reference": "L1", "x": 14.0, "y": 34.0, "angle": 0, "side": "back"},
        {"reference": "L3", "x": 20.0, "y": 50.0, "angle": 0, "side": "back"},
        {"reference": "L4", "x": 28.0, "y": 50.0, "angle": 0, "side": "back"},
        {"reference": "L6", "x": 44.0, "y": 40.0, "angle": 0, "side": "back"},
        {"reference": "TH1", "x": 40.0, "y": 36.0, "angle": 0, "side": "back"},
        # UI / RF back
        {"reference": "J1", "x": 8.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "J3", "x": 7.0, "y": 26.0, "angle": 90, "side": "back"},
        {"reference": "SW1", "x": 26.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "SW2", "x": 34.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "SW3", "x": 42.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "SW4", "x": 50.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "SW5", "x": 58.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "SW6", "x": 66.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "D3", "x": 74.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "D4", "x": 78.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "D5", "x": 82.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "D6", "x": 86.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "RGB1", "x": 92.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "R50", "x": 74.0, "y": 50.0, "angle": 0, "side": "back"},
        {"reference": "R51", "x": 78.0, "y": 50.0, "angle": 0, "side": "back"},
        {"reference": "R52", "x": 82.0, "y": 50.0, "angle": 0, "side": "back"},
        {"reference": "R53", "x": 86.0, "y": 50.0, "angle": 0, "side": "back"},
        {"reference": "ANT1", "x": 84.0, "y": 28.0, "angle": 0, "side": "back"},
        {"reference": "ANT2", "x": 48.0, "y": 5.5, "angle": 0, "side": "back"},
        {"reference": "D1", "x": 70.0, "y": 20.0, "angle": 0, "side": "back"},
        {"reference": "D2", "x": 70.0, "y": 10.0, "angle": 0, "side": "back"},
        {"reference": "R3", "x": 68.0, "y": 24.0, "angle": 0, "side": "back"},
        {"reference": "R4", "x": 64.0, "y": 20.0, "angle": 0, "side": "front"},
        {"reference": "R5", "x": 72.0, "y": 24.0, "angle": 0, "side": "back"},
        {"reference": "C12", "x": 66.0, "y": 24.0, "angle": 0, "side": "back"},
        {"reference": "L2", "x": 66.0, "y": 16.0, "angle": 0, "side": "front"},
    ]

    on_board = board_refs()
    place_list = [p for p in placements if p["reference"] in on_board]
    print("placing majors", len(place_list), "/", len(placements), "board", len(on_board))
    res = place_footprints(PCB, place_list, drag_tracks=False)
    print("placed", res.get("placed"), "failed", res.get("failed"))
    if res.get("boxes"):
        # show any out of board
        for b in res["boxes"]:
            bb = b.get("bbox") or b
            if isinstance(bb, dict):
                x2 = bb.get("x", 0) + bb.get("width", 0)
                y2 = bb.get("y", 0) + bb.get("height", 0)
                if x2 > BOARD_W + 0.5 or y2 > BOARD_H + 0.5 or bb.get("x", 0) < -0.5 or bb.get("y", 0) < -0.5:
                    print("OOB", b.get("reference"), bb)

    placed_refs = {p["reference"] for p in place_list}
    remaining = sorted(on_board - placed_refs)
    fill = []
    bx, by = 4.0, 16.0
    for ref in remaining:
        # Keep out of ANT1 (71-97,15-41), ANT2 (y<12 x 22-74), key row y>49
        tries = 0
        while tries < 200:
            in_ant1 = 71 <= bx <= 97 and 15 <= by <= 41
            in_ant2 = by < 12 and 22 <= bx <= 74
            in_keys = by > 49
            if not (in_ant1 or in_ant2 or in_keys) and bx < 70:
                break
            bx += 2.0
            if bx > 70:
                bx = 4.0
                by += 2.0
            tries += 1
        fill.append({"reference": ref, "x": round(bx, 2), "y": round(min(by, 48.0), 2), "angle": 0, "side": "back"})
        bx += 2.0
        if bx > 70:
            bx = 4.0
            by += 2.0
    if fill:
        print("fill", len(fill))
        fres = place_footprints(PCB, fill, drag_tracks=False)
        print("fill placed", fres.get("placed"), "failed", fres.get("failed"))

    # rule areas
    try:
        remove_zones(PCB, rule_areas=True, name="ANT*")
    except Exception as e:
        print("clear keepouts", e)
    layers = ["F.Cu", "B.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu"]
    print(
        add_rule_area(
            PCB,
            layers=layers,
            rect={"x": 71.0, "y": 15.0, "width": 26.0, "height": 26.0},
            name="ANT1_GNSS_25x25_KEEPOUT",
            no_tracks=False,
            no_vias=True,
            no_copper_pour=True,
        )
    )
    print(
        add_rule_area(
            PCB,
            layers=layers,
            rect={"x": 22.0, "y": 0.0, "width": 52.0, "height": 12.0},
            name="ANT2_ADCP001_50x12_KEEPOUT",
            no_tracks=False,
            no_vias=True,
            no_copper_pour=True,
        )
    )

    try:
        remove_zones(PCB, net="GND")
    except Exception:
        pass
    add_zone(PCB, net="GND", layers=["F.Cu", "B.Cu"], points="board", inset=0.4, clearance=0.2, min_thickness=0.2, fill=True)
    print(fill_zones(PCB))

    items = list_footprints(PCB, limit=400).get("items") or list_footprints(PCB, limit=400).get("footprints") or []
    sides = {}
    for it in items:
        sides[it.get("layer", "?")] = sides.get(it.get("layer", "?"), 0) + 1
    print("sides", sides, "total", len(items))
    print(json.dumps(get_board_summary(PCB), indent=2, default=str)[:1200])
    return 0


if __name__ == "__main__":
    sys.exit(main())
