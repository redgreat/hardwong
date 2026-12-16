#!/usr/bin/env python3
"""Replace U.FL with onboard GNSS/4G antennas + status LEDs; compact dual-side layout.

Side A (back): SIM, USB, keys, LEDs/RGB, ANT1 25x25 GNSS ceramic, ANT2 ADCP001 4G.
Side B (front): LCD FPC + MCU/modules/power/sensors/eMMC/BLE.
Board shrink: 136x68 -> 100x58 mm. Battery pick: 955565 (9.5x55x65 mm, ~5000mAh 1S).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

os.environ.setdefault("KICAD_MCP_KICAD_ROOT", r"E:\Program Files\KiCad\10.0")
os.environ.setdefault("HTTP_PROXY", "http://127.0.0.1:7897")
os.environ.setdefault("HTTPS_PROXY", "http://127.0.0.1:7897")

from kicad_mcp.server import (  # noqa: E402
    add_rule_area,
    add_symbol_to_schematic,
    add_zone,
    create_library_footprint,
    fill_zones,
    get_board_summary,
    import_lcsc_part,
    label_pins,
    list_footprints,
    list_schematic_symbols,
    place_footprints,
    remove_symbols,
    remove_zones,
    set_board_outline,
    set_symbol_fields,
    unroute_board,
    update_board_from_schematic,
)

ROOT = Path(r"D:\wangcw\Documents\github\hardwong\gnsswong-pro")
KICAD = ROOT / "kicad"
SCH = str(KICAD / "gnsswong_pro.kicad_sch")
PCB = str(KICAD / "gnsswong_pro.kicad_pcb")
PROJ = str(KICAD)

# Compact board matched to ~2.2" handheld + 955565 pack under front side
BOARD_W, BOARD_H = 100.0, 58.0


def refs() -> set[str]:
    return {s["reference"] for s in list_schematic_symbols(SCH)["items"]}


def place(lib_id, reference, value, footprint, x, y, assignments, global_nets=None, angle=0):
    if reference in refs():
        print(f"skip existing {reference}")
        return {"skipped": reference}
    out = add_symbol_to_schematic(
        SCH,
        lib_id=lib_id,
        assignments=assignments,
        reference=reference,
        value=value,
        footprint=footprint,
        x=x,
        y=y,
        angle=angle,
        global_nets=global_nets or ["GND", "+3V3"],
        project_dir=PROJ,
    )
    print("placed", reference, out.get("reference"), (out.get("warnings") or [])[:1])
    return out


def ensure_antenna_footprints(imported: dict) -> dict[str, str]:
    """Return footprint lib_ids for ANT1/ANT2; create pads if import lacks usable FP."""
    fps = {}
    items = imported.get("imported") or imported.get("parts") or imported.get("results") or []
    if isinstance(imported, dict) and not items:
        # flatten common shapes
        for k, v in imported.items():
            if isinstance(v, dict) and ("footprint" in v or "symbol" in v):
                items.append(v)
            elif isinstance(v, list):
                items.extend(v)

    # Prefer LCSC-imported footprints when present
    pretty = KICAD / "LCSC.pretty"
    if pretty.exists():
        for p in pretty.glob("*.kicad_mod"):
            name = p.stem.upper()
            if "ADCP001" in name or "C42414495" in name:
                fps["ANT2"] = f"LCSC:{p.stem}"
            if "BWGNSCNX25" in name or "C784397" in name or "25-25W2" in name.upper():
                fps["ANT1"] = f"LCSC:{p.stem}"

    # Fallback custom pads (mm) if import did not yield footprints
    if "ANT1" not in fps:
        create_library_footprint(
            PROJ,
            library="Navigator",
            name="GNSS_Ceramic_25x25",
            pads=[
                {"number": "1", "x": 0, "y": 11.5, "size": [2.0, 2.0], "drill": 0.9, "shape": "circle"},
                {"number": "2", "x": -8.0, "y": -11.5, "size": [2.0, 2.0], "drill": 0.9, "shape": "circle"},
                {"number": "3", "x": 8.0, "y": -11.5, "size": [2.0, 2.0], "drill": 0.9, "shape": "circle"},
            ],
            description="25x25mm GNSS ceramic patch (TH pins: 1=feed, 2/3=GND)",
            tags="antenna gnss ceramic",
            outline={"x": -12.5, "y": -12.5, "width": 25.0, "height": 25.0},
        )
        fps["ANT1"] = "Navigator:GNSS_Ceramic_25x25"
        # Symbol Device:Antenna is 1-pin; use Antenna_Chip or custom. For 3-pin use RF_Antenna.
        # We'll place as Device:Antenna and only wire pin 1; GND pins soldered to plane on PCB.

    if "ANT2" not in fps:
        # ADCP001 ~48 x 7.4 mm, feed near one end
        create_library_footprint(
            PROJ,
            library="Navigator",
            name="ADCP001_4G",
            pads=[
                {"number": "1", "x": -22.0, "y": 0.0, "size": [2.5, 2.5], "shape": "rect"},
                {"number": "2", "x": -10.0, "y": 2.8, "size": [2.0, 1.2], "shape": "rect"},
                {"number": "3", "x": 0.0, "y": 2.8, "size": [2.0, 1.2], "shape": "rect"},
                {"number": "4", "x": 10.0, "y": 2.8, "size": [2.0, 1.2], "shape": "rect"},
                {"number": "5", "x": 22.0, "y": 0.0, "size": [2.5, 2.5], "shape": "rect"},
            ],
            description="MyAntenna ADCP001 4G internal SMD antenna ~48x7.4mm",
            tags="antenna 4g lte adcp001",
            outline={"x": -24.0, "y": -3.7, "width": 48.0, "height": 7.4},
        )
        fps["ANT2"] = "Navigator:ADCP001_4G"

    return fps


def main() -> int:
    print("== import LCSC antennas / LEDs / RGB ==")
    # C42431878 missing on LCSC; use C784397 25x25 ceramic as drop-in
    imported = import_lcsc_part(
        PROJ,
        ["C784397", "C42414495", "C9900011976", "C2286", "C72043", "C2290"],
        library="LCSC",
        model=True,
        overwrite=False,
    )
    print(json.dumps(imported, indent=2, default=str)[:2500])

    fp_map = ensure_antenna_footprints(imported if isinstance(imported, dict) else {})
    print("antenna fps", fp_map)

    # Resolve LED / RGB footprints from LCSC.pretty
    led_red_fp = "LED_SMD:LED_0603_1608Metric"
    led_grn_fp = "LED_SMD:LED_0603_1608Metric"
    led_wht_fp = "LED_SMD:LED_0603_1608Metric"
    rgb_fp = "LED_SMD:LED_WS2812B_PLCC4_5.0x5.0mm_P3.2mm"
    rgb_lib = "LED:WS2812B"
    pretty = KICAD / "LCSC.pretty"
    if pretty.exists():
        for p in pretty.glob("*.kicad_mod"):
            n = p.stem
            nu = n.upper()
            if "WS2812" in nu or "C9900011976" in nu:
                rgb_fp = f"LCSC:{n}"
            if "0603R" in nu or "C2286" in nu or "KT-0603R" in nu:
                led_red_fp = f"LCSC:{n}"
            if "GHC" in nu or "C72043" in nu:
                led_grn_fp = f"LCSC:{n}"
            if "0603W" in nu or "C2290" in nu:
                led_wht_fp = f"LCSC:{n}"

    # Find imported RGB symbol name
    for cand in ["LCSC:WS2812B", "LCSC:WS2812B-2020", "LED:WS2812B", "LED:WS2812B_2020"]:
        try:
            from kicad_mcp.server import get_symbol_pins

            get_symbol_pins(cand, project_dir=PROJ)
            rgb_lib = cand
            break
        except Exception:
            continue

    print("rgb", rgb_lib, rgb_fp)
    print("leds", led_red_fp, led_grn_fp, led_wht_fp)

    print("== remove external RF connectors J4/J5/J6 ==")
    # Keep nets by placing antennas first on same nets, then remove connectors
    # Actually: place ANT first, then remove J4/J5/J6
    have = refs()

    print("== MCU LED / RGB pins ==")
    # Free GPIOs: PE9/PE10/PB2/PE11
    print(
        json.dumps(
            label_pins(
                SCH,
                "U16",
                {
                    "57": "LED_FIX",  # PE9 GNSS fix
                    "60": "LED_NET",  # PE10 LTE net
                    "61": "LED_PWR",  # PE11 power
                    "45": "RGB_DIN",  # PB2 WS2812
                },
                project_dir=PROJ,
                global_nets=["LED_FIX", "LED_NET", "LED_PWR", "RGB_DIN", "GND", "+3V3"],
            ),
            indent=2,
            default=str,
        )[:1200]
    )

    # Antenna symbols: Device:Antenna is 1-pin "A"
    print("== antennas ==")
    if "ANT1" not in have:
        place(
            "Device:Antenna",
            "ANT1",
            "BWGNSCNX25-25W2 25x25",
            fp_map["ANT1"],
            900,
            80,
            {"A": "GNSS_INT_ANT"},
            global_nets=["GNSS_INT_ANT", "GND"],
        )
        set_symbol_fields(
            SCH,
            "ANT1",
            {"LCSC": "C784397", "MPN": "BWGNSCNX25-25W2", "Manufacturer": "BeStar"},
            project_dir=PROJ,
        )
    if "ANT2" not in have:
        # ADCP001 may be multi-pad; Device:Antenna only has pin A -> RF feed
        place(
            "Device:Antenna",
            "ANT2",
            "ADCP001 4G",
            fp_map["ANT2"],
            960,
            80,
            {"A": "LTE_RF"},
            global_nets=["LTE_RF", "GND"],
        )
        set_symbol_fields(
            SCH,
            "ANT2",
            {"LCSC": "C42414495", "MPN": "ADCP001", "Manufacturer": "MyAntenna"},
            project_dir=PROJ,
        )

    print("== status LEDs + series R + RGB ==")
    # LED_PWR / FIX / NET: MCU sinks cathode; anode via R to +3V3
    # LED_CHG: anode via R to +3V3, cathode to CHG_STAT_N (open-drain)
    led_specs = [
        ("D3", "LED_PWR red", "LED_PWR", led_red_fp, "C2286", 1020, 60),
        ("D4", "LED_FIX green", "LED_FIX", led_grn_fp, "C72043", 1060, 60),
        ("D5", "LED_NET green", "LED_NET", led_grn_fp, "C72043", 1100, 60),
        ("D6", "LED_CHG white", "CHG_STAT_N", led_wht_fp, "C2290", 1140, 60),
    ]
    for ref, val, net, fp, lcsc, x, y in led_specs:
        if ref not in refs():
            place(
                "Device:LED",
                ref,
                val,
                fp,
                x,
                y,
                {"A": f"{ref}_A", "K": net},
                global_nets=[net, f"{ref}_A", "+3V3", "GND"],
            )
            set_symbol_fields(SCH, ref, {"LCSC": lcsc}, project_dir=PROJ)
        rref = f"R{40 + int(ref[1:])}"  # R43..R46 — may collide; use high numbers
    # Use dedicated resistor refs R50-R53
    for i, (ref, _val, _net, _fp, _lcsc, x, y) in enumerate(led_specs):
        rref = f"R{50 + i}"
        if rref not in refs():
            place(
                "Device:R",
                rref,
                "1k",
                "Resistor_SMD:R_0603_1608Metric",
                x,
                y + 40,
                {"1": "+3V3", "2": f"{ref}_A"},
                global_nets=["+3V3", f"{ref}_A"],
            )

    if "RGB1" not in refs():
        # WS2812B pins typically VDD/DOUT/VSS/DIN — imported may differ
        try:
            from kicad_mcp.server import get_symbol_pins

            pins = get_symbol_pins(rgb_lib, project_dir=PROJ)
            pin_names = {p["name"].upper(): p["number"] for p in pins.get("pins", pins if isinstance(pins, list) else [])}
            print("rgb pins", pin_names)
        except Exception as e:
            print("rgb pin lookup", e)
            pin_names = {}

        assign = {}
        # Heuristic mapping
        for name, net in [
            ("DIN", "RGB_DIN"),
            ("DI", "RGB_DIN"),
            ("IN", "RGB_DIN"),
            ("DOUT", "NC_RGB_DOUT"),
            ("DO", "NC_RGB_DOUT"),
            ("VDD", "+3V3"),
            ("VCC", "+3V3"),
            ("VSS", "GND"),
            ("GND", "GND"),
        ]:
            if name in pin_names:
                assign[pin_names[name]] = net
        if not assign:
            assign = {"1": "+3V3", "2": "NC_RGB_DOUT", "3": "GND", "4": "RGB_DIN"}
        place(
            rgb_lib,
            "RGB1",
            "WS2812B-2020",
            rgb_fp,
            1180,
            60,
            assign,
            global_nets=["RGB_DIN", "+3V3", "GND"],
        )
        set_symbol_fields(SCH, "RGB1", {"LCSC": "C9900011976", "MPN": "WS2812B"}, project_dir=PROJ)

    print("== remove J4/J5/J6 (external RF) ==")
    rem = remove_symbols(SCH, ["J4", "J5", "J6"], project_dir=PROJ)
    print(json.dumps(rem, indent=2, default=str)[:1500])

    # Mark J6 path gone; set DNP note on schematic title via fields if needed
    set_symbol_fields(
        SCH,
        "ANT1",
        {"Description": "Onboard 25x25 GNSS ceramic (replaces U.FL J4); LCSC C784397"},
        project_dir=PROJ,
    )
    set_symbol_fields(
        SCH,
        "ANT2",
        {"Description": "Onboard ADCP001 4G (replaces U.FL J5); LCSC C42414495"},
        project_dir=PROJ,
    )

    print("== unroute + sync PCB ==")
    try:
        print(unroute_board(PCB))
    except Exception as e:
        print("unroute", e)

    upd = update_board_from_schematic(SCH, PCB)
    print(json.dumps(upd, indent=2, default=str)[:2000])

    print("== shrink outline ==")
    print(set_board_outline(PCB, 0, 0, BOARD_W, BOARD_H, corner_radius=1.5))

    # Clear old zones then re-add after place
    try:
        remove_zones(PCB, name="*")
    except Exception:
        pass

    # ---------- Compact dual-side placement ----------
    # Front (display / electronics): y small = top of board near LCD
    # Back (UI / RF): keys, LEDs, SIM, antennas
    placements = [
        # --- FRONT: display + compute ---
        {"reference": "J8", "x": 50.0, "y": 4.5, "angle": 0, "side": "front"},  # LCD FPC top edge
        {"reference": "J10", "x": 68.0, "y": 4.5, "angle": 0, "side": "front"},
        {"reference": "U16", "x": 50.0, "y": 26.0, "angle": 0, "side": "front"},
        {"reference": "Y1", "x": 38.0, "y": 26.0, "angle": 0, "side": "front"},
        {"reference": "U3", "x": 20.0, "y": 14.0, "angle": 0, "side": "front"},  # ZED ~22x17
        {"reference": "U4", "x": 80.0, "y": 42.0, "angle": 0, "side": "front"},  # EG915
        {"reference": "U19", "x": 88.0, "y": 14.0, "angle": 0, "side": "front"},  # BLE edge
        {"reference": "U11", "x": 62.0, "y": 12.0, "angle": 0, "side": "front"},  # ALS front
        {"reference": "MK1", "x": 70.0, "y": 12.0, "angle": 0, "side": "front"},
        {"reference": "Q1", "x": 62.0, "y": 18.0, "angle": 0, "side": "front"},
        {"reference": "BZ1", "x": 76.0, "y": 20.0, "angle": 0, "side": "front"},
        {"reference": "J9", "x": 38.0, "y": 40.0, "angle": 0, "side": "front"},  # SWD
        {"reference": "J7", "x": 30.0, "y": 40.0, "angle": 0, "side": "front"},
        {"reference": "J2", "x": 10.0, "y": 40.0, "angle": 90, "side": "front"},  # battery on electronics side
        # --- BACK: power under MCU/LTE ---
        {"reference": "U1", "x": 18.0, "y": 48.0, "angle": 0, "side": "back"},
        {"reference": "U13", "x": 10.0, "y": 48.0, "angle": 0, "side": "back"},
        {"reference": "U14", "x": 26.0, "y": 48.0, "angle": 0, "side": "back"},
        {"reference": "U15", "x": 40.0, "y": 48.0, "angle": 0, "side": "back"},
        {"reference": "U18", "x": 12.0, "y": 40.0, "angle": 0, "side": "back"},
        {"reference": "U17", "x": 68.0, "y": 28.0, "angle": 0, "side": "back"},  # eMMC under MCU
        {"reference": "U5", "x": 36.0, "y": 14.0, "angle": 0, "side": "back"},
        {"reference": "U6", "x": 42.0, "y": 12.0, "angle": 0, "side": "back"},
        {"reference": "U7", "x": 46.0, "y": 14.0, "angle": 0, "side": "back"},
        {"reference": "U10", "x": 54.0, "y": 12.0, "angle": 0, "side": "back"},
        {"reference": "U8", "x": 72.0, "y": 40.0, "angle": 0, "side": "back"},
        {"reference": "U9", "x": 78.0, "y": 40.0, "angle": 0, "side": "back"},
        {"reference": "U12", "x": 54.0, "y": 40.0, "angle": 0, "side": "back"},
        {"reference": "U2", "x": 10.0, "y": 14.0, "angle": 0, "side": "back"},
        {"reference": "Q2", "x": 48.0, "y": 52.0, "angle": 0, "side": "back"},
        {"reference": "Q3", "x": 54.0, "y": 52.0, "angle": 0, "side": "back"},
        {"reference": "Q4", "x": 60.0, "y": 40.0, "angle": 0, "side": "back"},
        {"reference": "Q5", "x": 66.0, "y": 40.0, "angle": 0, "side": "back"},
        {"reference": "L5", "x": 34.0, "y": 52.0, "angle": 0, "side": "back"},
        {"reference": "L1", "x": 14.0, "y": 36.0, "angle": 0, "side": "back"},
        {"reference": "L3", "x": 20.0, "y": 52.0, "angle": 0, "side": "back"},
        {"reference": "L4", "x": 28.0, "y": 52.0, "angle": 0, "side": "back"},
        {"reference": "L6", "x": 60.0, "y": 48.0, "angle": 0, "side": "back"},
        {"reference": "TH1", "x": 44.0, "y": 40.0, "angle": 0, "side": "back"},
        # --- BACK UI / RF edge (user side) ---
        {"reference": "J1", "x": 8.0, "y": 54.0, "angle": 0, "side": "back"},  # USB bottom edge
        {"reference": "J3", "x": 8.0, "y": 28.0, "angle": 90, "side": "back"},  # SIM left edge
        # Keys bottom edge row
        {"reference": "SW1", "x": 28.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "SW2", "x": 36.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "SW3", "x": 44.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "SW4", "x": 52.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "SW5", "x": 60.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "SW6", "x": 68.0, "y": 54.0, "angle": 0, "side": "back"},
        # LEDs next to keys
        {"reference": "D3", "x": 76.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "D4", "x": 80.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "D5", "x": 84.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "D6", "x": 88.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "RGB1", "x": 93.0, "y": 54.0, "angle": 0, "side": "back"},
        {"reference": "R50", "x": 76.0, "y": 50.0, "angle": 0, "side": "back"},
        {"reference": "R51", "x": 80.0, "y": 50.0, "angle": 0, "side": "back"},
        {"reference": "R52", "x": 84.0, "y": 50.0, "angle": 0, "side": "back"},
        {"reference": "R53", "x": 88.0, "y": 50.0, "angle": 0, "side": "back"},
        # Antennas: GNSS 25x25 right side; 4G strip top edge
        {"reference": "ANT1", "x": 84.0, "y": 28.0, "angle": 0, "side": "back"},
        {"reference": "ANT2", "x": 50.0, "y": 5.0, "angle": 0, "side": "back"},
        # ESD near RF
        {"reference": "D1", "x": 72.0, "y": 20.0, "angle": 0, "side": "back"},
        {"reference": "D2", "x": 72.0, "y": 10.0, "angle": 0, "side": "back"},
    ]

    on_board = {it["reference"] for it in list_footprints(PCB, limit=300)["items"]}
    place_list = [p for p in placements if p["reference"] in on_board]
    print("placing", len(place_list), "of", len(placements), "known; board has", len(on_board))
    placed = place_footprints(PCB, place_list, drag_tracks=False)
    print(json.dumps({k: placed.get(k) for k in ("placed", "failed", "warnings", "kicad_reload") if k in placed or True}, indent=2, default=str)[:2000])
    if placed.get("failed"):
        print("failed", placed["failed"][:20])

    # Pack remaining passives into free grid (front leftover under modules, back fill)
    remaining = sorted(on_board - {p["reference"] for p in place_list})
    fill_places = []
    # Back grid avoiding ANT1 box (71..97, 15..41), ANT2 strip (y<10), key row y>50
    bx, by = 4.0, 18.0
    for ref in remaining:
        if ref.startswith(("R", "C", "L")) or ref in {"R3", "R4", "R5", "C12", "C59", "C60", "L2"}:
            # RF match near antennas stay back; crystal caps front near Y1 handled separately
            side = "back"
            if ref in {"C59", "C60", "C12", "R3", "L2"}:
                side = "front"
                fill_places.append({"reference": ref, "x": 32.0 + (len(fill_places) % 6) * 2.2, "y": 20.0 + (len(fill_places) // 6) * 2.2, "angle": 0, "side": side})
                continue
            # skip ANT keepout
            while (71 <= bx <= 97 and 15 <= by <= 41) or by < 10 or by > 49:
                bx += 2.2
                if bx > 70:
                    bx = 4.0
                    by += 2.2
                if by > 49:
                    break
            fill_places.append({"reference": ref, "x": round(bx, 2), "y": round(by, 2), "angle": 0, "side": side})
            bx += 2.2
            if bx > 70:
                bx = 4.0
                by += 2.2

    if fill_places:
        print("fill passives", len(fill_places))
        print(place_footprints(PCB, fill_places, drag_tracks=False).get("placed"))

    # Keepouts for antennas (on every copper layer names)
    layers = ["F.Cu", "B.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu"]
    print(
        add_rule_area(
            PCB,
            layers=layers,
            rect={"x": 71.0, "y": 15.0, "width": 26.0, "height": 26.0},
            name="ANT1_GNSS_25x25_KEEPOUT",
            no_tracks=False,  # allow feed
            no_vias=True,
            no_copper_pour=True,
            no_footprints=False,
            no_pads=False,
        )
    )
    print(
        add_rule_area(
            PCB,
            layers=layers,
            rect={"x": 24.0, "y": 0.0, "width": 52.0, "height": 12.0},
            name="ANT2_ADCP001_50x12_KEEPOUT",
            no_tracks=False,
            no_vias=True,
            no_copper_pour=True,
            no_footprints=False,
            no_pads=False,
        )
    )

    add_zone(
        PCB,
        net="GND",
        layers=["F.Cu", "B.Cu"],
        points="board",
        inset=0.4,
        clearance=0.2,
        min_thickness=0.2,
        fill=True,
    )
    print(fill_zones(PCB))

    # Side counts
    fps = list_footprints(PCB, limit=400)["items"]
    sides = {"F.Cu": 0, "B.Cu": 0}
    for it in fps:
        sides[it.get("layer", "?")] = sides.get(it.get("layer", "?"), 0) + 1
    print("sides", sides, "total", len(fps))
    print(json.dumps(get_board_summary(PCB), indent=2, default=str)[:1500])

    # Write battery note into hardware-design snippet file
    bat = ROOT / "docs" / "battery-955565.md"
    bat.write_text(
        """# 主电池选型（市面常见尺寸）

| 项目 | 选定 |
|------|------|
| 型号俗称 | **955565**（厚×宽×长 mm：9.5×55×65） |
| 化学体系 | 1S Li-Po，标称 3.7 V，满充 4.2 V |
| 典型容量 | **5000 mAh** 级（按供应商实测标注采购） |
| 引出 | 红/黑/NTC 三线；NTC 接 BQ25798 TS（`BAT_NTC`） |
| 与板关系 | 贴装在**显示器/主电路一侧**外壳内；天线/按键/SIM/灯在另一面，避免铝塑膜压住 ANT1/ANT2 净空 |
| 采购关键词 | `955565 3.7V 5000mAh 聚合物` / `955565 带 NTC` |

PCB 外形现为 **100×58 mm**，壳内预留电池仓约 65×55×9.5 mm + 鼓胀间隙。
""",
        encoding="utf-8",
    )
    print("wrote", bat)
    return 0


if __name__ == "__main__":
    sys.exit(main())
