#!/usr/bin/env python3
"""Assign footprints, sync PCB, place major blocks, and autoroute for gnsswong-pro."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

os.environ.setdefault("KICAD_MCP_KICAD_ROOT", r"E:\Program Files\KiCad\10.0")

from kicad_mcp.server import (  # noqa: E402
    add_zone,
    create_library_footprint,
    fill_zones,
    get_board_summary,
    import_lcsc_part,
    list_footprints,
    list_schematic_symbols,
    place_footprints,
    route_board,
    set_board_outline,
    set_net_classes,
    set_symbol_fields,
    update_board_from_schematic,
)

ROOT = Path(r"D:\wangcw\Documents\github\hardwong\gnsswong-pro")
KICAD = ROOT / "kicad"
SCH = str(KICAD / "gnsswong_pro.kicad_sch")
PCB = str(KICAD / "gnsswong_pro.kicad_pcb")
PROJ = str(KICAD)

FP_R = "Resistor_SMD:R_0603_1608Metric"
FP_C = "Capacitor_SMD:C_0603_1608Metric"
FP_C0805 = "Capacitor_SMD:C_0805_2012Metric"
FP_C1206 = "Capacitor_SMD:C_1206_3216Metric"
FP_L0603 = "Inductor_SMD:L_0603_1608Metric"
FP_L0805 = "Inductor_SMD:L_0805_2012Metric"
FP_L1210 = "Inductor_SMD:L_1210_3225Metric"

# Known / best-effort stock footprints (refined after LCSC import where possible)
FIXED = {
    "BZ1": "Buzzer_Beeper:Buzzer_Murata_PKMCS0909E",
    "D1": "Diode_SMD:D_0402_1005Metric",
    "D2": "Diode_SMD:D_0402_1005Metric",
    "J1": "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal",
    "J2": "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
    "J3": "Connector_JAE:JAE_SIM_Card_SF72S006",
    "J4": "Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical",
    "J5": "Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical",
    "J6": "Connector_Coaxial:SMA_Amphenol_132134_Vertical",
    "J7": "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
    "J8": "Connector_PinHeader_1.00mm:PinHeader_1x18_P1.00mm_Vertical",
    "J9": "Connector_PinHeader_1.27mm:PinHeader_1x05_P1.27mm_Vertical",
    "J10": "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
    "Q1": "Package_TO_SOT_SMD:SOT-23",
    "TH1": "Resistor_SMD:R_0603_1608Metric",
    "Y1": "Crystal:Crystal_SMD_3215-2Pin_3.2x1.5mm",
    # Sensors — may be overwritten by LCSC import footprints
    "U7": "Package_LGA:ST_HLGA-10_2x2mm_P0.5mm_LayoutBorder3x2y",
    "U10": "Package_LGA:LGA-16_3x3mm_P0.5mm",
    "U11": "Package_DFN_QFN:DFN-6-1EP_2x2mm_P0.5mm_EP0.7x1.6mm",
}


def assign_passive_and_fixed() -> dict:
    syms = list_schematic_symbols(SCH)["items"]
    by_ref = {s["reference"]: s for s in syms}
    results = {"set": [], "skip": [], "warn": []}

    for ref, s in by_ref.items():
        if s.get("footprint"):
            results["skip"].append(ref)
            continue
        fp = None
        if ref in FIXED:
            fp = FIXED[ref]
        elif ref.startswith("R"):
            fp = FP_R
        elif ref.startswith("C"):
            val = (s.get("value") or "").lower()
            if "100uf" in val.replace(" ", ""):
                fp = FP_C1206
            elif any(x in val for x in ("10uf", "22uf", "4.7uf", "2.2uf")):
                fp = FP_C0805
            else:
                fp = FP_C
        elif ref.startswith("L"):
            val = (s.get("value") or "").lower()
            if "4.7uh" in val.replace(" ", "") or "2.2uh" in val.replace(" ", "") or "1.5uh" in val.replace(" ", "") or "1uh" in val.replace(" ", ""):
                fp = FP_L1210 if "4.7" in val else FP_L0805
            else:
                fp = FP_L0603
        if not fp:
            results["warn"].append(ref)
            continue
        out = set_symbol_fields(SCH, ref, {"Footprint": fp}, project_dir=PROJ)
        results["set"].append({"ref": ref, "fp": fp, "warnings": out.get("warnings")})
    return results


def import_modules() -> dict:
    codes = [
        "C43798048",  # ZED-X20P-00B
        "C46956930",  # EG915U-CN
        "C404329",    # MMC5983MA
        "C90462",     # OPT3001
        "C536262",    # IM69D130
        "C5182093",   # TPD1E0B04
    ]
    return import_lcsc_part(PROJ, codes, library="LCSC", model=True, overwrite=False)


def map_imported_fps(imported: dict) -> dict:
    """Map schematic refs to imported LCSC footprints by MPN substring."""
    mapping = {}
    want = {
        "U3": "ZED-X20P",
        "U4": "EG915U",
        "U10": "MMC5983",
        "U11": "OPT3001",
        "MK1": "IM69D130",
        "D1": "TPD1E0B04",
        "D2": "TPD1E0B04",
    }
    for item in imported.get("imported") or []:
        mpn = str(item.get("mpn") or item.get("value") or item.get("name") or "")
        fp = item.get("footprint") or ""
        if not fp:
            # try nested
            fp = (item.get("symbol") or {}).get("footprint") or item.get("lib_id") or ""
            if fp and ":" not in str(fp) and item.get("library"):
                fp = f"{item['library']}:{fp}"
        for ref, key in want.items():
            if key.lower() in mpn.lower() and fp:
                mapping[ref] = fp if ":" in fp else f"LCSC:{fp}"
    return mapping


def ensure_placeholder_modules() -> None:
    """If LCSC import fails for big modules, create coarse pad grids so PCB sync can proceed."""
    # ZED-X20P: 54 pads, body ~17x22, pitch approx 1.1mm around perimeter + inner — simplified dual-row LGA
    # Create only if missing.
    pretty = KICAD / "Navigator.pretty"
    if not (pretty / "ZED-X20P-00B.kicad_mod").exists():
        pads = []
        # 54 pads numbered 1..54 in a 9x6 grid as temporary placeable footprint
        cols, rows = 9, 6
        pitch = 1.8
        ox = -((cols - 1) * pitch) / 2
        oy = -((rows - 1) * pitch) / 2
        n = 1
        for r in range(rows):
            for c in range(cols):
                if n > 54:
                    break
                pads.append({
                    "number": str(n),
                    "x": round(ox + c * pitch, 3),
                    "y": round(oy + r * pitch, 3),
                    "size": 0.9,
                    "drill": 0,
                    "shape": "rect",
                })
                n += 1
        create_library_footprint(
            PROJ, "Navigator", "ZED-X20P-00B", pads,
            description="TEMP placeholder LGA-54 for ZED-X20P — replace with official before fab",
            tags="gnss ublox placeholder",
            outline={"x": -11.5, "y": -9.0, "width": 23.0, "height": 18.0},
        )

    if not (pretty / "EG915U-CN.kicad_mod").exists():
        pads = []
        # EG915U LCC ~23.6x19.9, many pins — create pads matching schematic numbers used
        # Use a ring of pads with schematic pin numbers from get_symbol_pins earlier
        pin_nums = [
            3, 8, 9, 10, 15, 20, 29, 31, 32, 33, 34, 35, 36, 37, 42, 43, 44, 45, 46, 47,
            48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 61, 62, 63, 64, 65, 66, 67, 73, 74,
            75, 76, 84, 85, 86, 90, 91, 100, 101, 102,
        ]
        # place along rectangle perimeter
        w, h = 22.0, 18.0
        n = len(pin_nums)
        per_side = max(1, n // 4)
        coords = []
        # top
        for i in range(per_side):
            coords.append((-w / 2 + (i + 1) * w / (per_side + 1), -h / 2))
        # right
        for i in range(per_side):
            coords.append((w / 2, -h / 2 + (i + 1) * h / (per_side + 1)))
        # bottom
        for i in range(per_side):
            coords.append((w / 2 - (i + 1) * w / (per_side + 1), h / 2))
        # left
        for i in range(n - 3 * per_side):
            coords.append((-w / 2, h / 2 - (i + 1) * h / (n - 3 * per_side + 1)))
        for num, (x, y) in zip(pin_nums, coords):
            pads.append({"number": str(num), "x": round(x, 3), "y": round(y, 3), "size": [1.0, 0.7], "drill": 0, "shape": "rect"})
        create_library_footprint(
            PROJ, "Navigator", "EG915U-CN", pads,
            description="TEMP placeholder for EG915U-CN — replace with Quectel official before fab",
            tags="lte quectel placeholder",
            outline={"x": -12.0, "y": -10.0, "width": 24.0, "height": 20.0},
        )

    if not (pretty / "TPS55288.kicad_mod").exists():
        pads = []
        # VQFN-21 approx 3.5x4.5 — map 1..26 into perimeter for draft symbol
        for i in range(1, 27):
            side = (i - 1) // 7
            idx = (i - 1) % 7
            if side == 0:
                x, y = -1.6 + idx * 0.5, -2.0
            elif side == 1:
                x, y = 2.0, -1.6 + idx * 0.5
            elif side == 2:
                x, y = 1.6 - idx * 0.5, 2.0
            else:
                x, y = -2.0, 1.6 - idx * 0.5
            pads.append({"number": str(i), "x": round(x, 3), "y": round(y, 3), "size": 0.35, "drill": 0, "shape": "rect"})
        create_library_footprint(
            PROJ, "Navigator", "TPS55288", pads,
            description="TEMP placeholder for TPS55288 draft symbol — replace before fab",
            tags="tps55288 placeholder",
            outline={"x": -2.4, "y": -2.4, "width": 4.8, "height": 4.8},
        )


def apply_fp_map(mapping: dict) -> list:
    out = []
    for ref, fp in mapping.items():
        r = set_symbol_fields(SCH, ref, {"Footprint": fp}, project_dir=PROJ)
        out.append({"ref": ref, "fp": fp, "result": r})
    # Force placeholders if still missing
    still = {s["reference"]: s for s in list_schematic_symbols(SCH)["items"] if not s.get("footprint")}
    fallback = {
        "U3": "Navigator:ZED-X20P-00B",
        "U4": "Navigator:EG915U-CN",
        "U15": "Navigator:TPS55288",
        "MK1": "Package_DFN_QFN:DFN-6-1EP_2x2mm_P0.5mm_EP0.7x1.6mm",
    }
    for ref, fp in fallback.items():
        if ref in still:
            r = set_symbol_fields(SCH, ref, {"Footprint": fp}, project_dir=PROJ)
            out.append({"ref": ref, "fp": fp, "result": r, "fallback": True})
    return out


def layout_board() -> dict:
    # Enclosure ~145x76; PCB use 136x68 with 2mm corner radius
    outline = set_board_outline(PCB, 0, 0, 136, 68, corner_radius=2.0)

    # Zone regions by function (front), mm
    # Top: GNSS antenna / module
    # Mid: MCU / sensors / LCD FPC
    # Bottom: power / LTE
    placements = [
        # Power path left-bottom
        {"reference": "J1", "x": 8, "y": 60, "rotation": 0, "side": "front"},
        {"reference": "U1", "x": 28, "y": 52, "rotation": 0, "side": "front"},
        {"reference": "J2", "x": 8, "y": 45, "rotation": 0, "side": "front"},
        {"reference": "U13", "x": 48, "y": 55, "rotation": 0, "side": "front"},
        {"reference": "U14", "x": 62, "y": 55, "rotation": 0, "side": "front"},
        {"reference": "U2", "x": 48, "y": 42, "rotation": 0, "side": "front"},
        {"reference": "U15", "x": 78, "y": 52, "rotation": 0, "side": "front"},
        {"reference": "L5", "x": 90, "y": 52, "rotation": 0, "side": "front"},
        # GNSS top
        {"reference": "U3", "x": 30, "y": 14, "rotation": 0, "side": "front"},
        {"reference": "J4", "x": 12, "y": 8, "rotation": 0, "side": "front"},
        {"reference": "J6", "x": 12, "y": 18, "rotation": 0, "side": "front"},
        # LTE bottom-right
        {"reference": "U4", "x": 108, "y": 52, "rotation": 0, "side": "front"},
        {"reference": "J3", "x": 108, "y": 36, "rotation": 90, "side": "front"},
        {"reference": "J5", "x": 128, "y": 60, "rotation": 0, "side": "front"},
        {"reference": "U8", "x": 92, "y": 36, "rotation": 0, "side": "front"},
        {"reference": "U9", "x": 100, "y": 36, "rotation": 0, "side": "front"},
        # MCU center
        {"reference": "U16", "x": 68, "y": 28, "rotation": 0, "side": "front"},
        {"reference": "Y1", "x": 52, "y": 28, "rotation": 0, "side": "front"},
        {"reference": "J9", "x": 68, "y": 12, "rotation": 0, "side": "front"},
        # Sensors
        {"reference": "U5", "x": 48, "y": 20, "rotation": 0, "side": "front"},
        {"reference": "U6", "x": 56, "y": 18, "rotation": 0, "side": "front"},
        {"reference": "U7", "x": 56, "y": 24, "rotation": 0, "side": "front"},
        {"reference": "U10", "x": 40, "y": 28, "rotation": 0, "side": "front"},
        {"reference": "U11", "x": 88, "y": 12, "rotation": 0, "side": "front"},
        {"reference": "U12", "x": 98, "y": 12, "rotation": 0, "side": "front"},
        {"reference": "MK1", "x": 88, "y": 20, "rotation": 0, "side": "front"},
        {"reference": "Q1", "x": 98, "y": 20, "rotation": 0, "side": "front"},
        {"reference": "TH1", "x": 40, "y": 40, "rotation": 0, "side": "front"},
        {"reference": "BZ1", "x": 118, "y": 20, "rotation": 0, "side": "front"},
        # LCD / UI
        {"reference": "J8", "x": 68, "y": 48, "rotation": 0, "side": "front"},
        {"reference": "J10", "x": 82, "y": 48, "rotation": 0, "side": "front"},
        {"reference": "J7", "x": 20, "y": 36, "rotation": 0, "side": "front"},
        {"reference": "Q2", "x": 78, "y": 42, "rotation": 0, "side": "front"},
        {"reference": "Q3", "x": 86, "y": 42, "rotation": 0, "side": "front"},
        {"reference": "Q4", "x": 94, "y": 28, "rotation": 0, "side": "front"},
        {"reference": "Q5", "x": 100, "y": 28, "rotation": 0, "side": "front"},
    ]

    # Only place refs that exist on board
    on_board = {fp.get("reference") for fp in list_footprints(PCB).get("footprints", list_footprints(PCB).get("items", []))}
    # list_footprints return shape may vary
    fps = list_footprints(PCB)
    items = fps.get("footprints") or fps.get("items") or fps.get("list") or []
    if not items and isinstance(fps, dict):
        # try summary style
        items = fps.get("results") or []
    refs_on_board = set()
    for it in items:
        if isinstance(it, dict):
            refs_on_board.add(it.get("reference") or it.get("ref"))
        elif isinstance(it, str):
            refs_on_board.add(it)
    place_list = [p for p in placements if p["reference"] in refs_on_board]
    placed = place_footprints(PCB, place_list) if place_list else {"placed": 0, "note": "no matching refs", "on_board": sorted(r for r in refs_on_board if r)}

    # GND pours front/back
    zones = [
        add_zone(
            PCB,
            net="GND",
            layers=["F.Cu", "B.Cu"],
            points=[[1, 1], [135, 1], [135, 67], [1, 67]],
            clearance=0.2,
            min_thickness=0.2,
        )
    ]
    filled = fill_zones(PCB)

    nets = set_net_classes(
        PCB,
        [
            {"name": "Default", "track_width": 0.2, "via_diameter": 0.6, "via_drill": 0.3, "clearance": 0.15},
            {
                "name": "Power",
                "track_width": 0.4,
                "via_diameter": 0.8,
                "via_drill": 0.4,
                "clearance": 0.2,
                "nets": ["+3V3", "+3V3_GNSS", "+3V8_LTE", "VSYS", "VBAT", "+5V", "VBUS", "GND"],
            },
            {
                "name": "RF",
                "track_width": 0.3,
                "via_diameter": 0.6,
                "via_drill": 0.3,
                "clearance": 0.25,
                "nets": ["RF_GNSS", "RF_LTE", "ANT_GNSS", "ANT_LTE"],
            },
        ],
    )

    return {
        "outline": outline,
        "placed": placed,
        "zones": zones,
        "filled": filled,
        "net_classes": nets,
        "refs_on_board_sample": sorted(refs_on_board)[:40],
        "place_count": len(place_list),
    }


def main() -> int:
    print("== assign passives/fixed ==")
    a = assign_passive_and_fixed()
    print(f"set={len(a['set'])} skip={len(a['skip'])} warn={a['warn']}")

    print("== import LCSC modules ==")
    try:
        imp = import_modules()
        print(json.dumps({k: (v if k != "imported" else f"{len(v)} items") for k, v in imp.items()}, indent=2, default=str)[:2000])
        for it in imp.get("imported") or []:
            print(" imported:", json.dumps(it, default=str)[:300])
        for code, err in (imp.get("failed") or {}).items():
            print(" failed:", code, err)
        mapping = map_imported_fps(imp)
        print("mapped", mapping)
    except Exception as exc:
        print("import error:", exc)
        mapping = {}
        imp = {"error": str(exc)}

    print("== ensure placeholder footprints ==")
    ensure_placeholder_modules()

    # Prefer LCSC maps, then placeholders for remaining
    mapping.setdefault("U3", "Navigator:ZED-X20P-00B")
    mapping.setdefault("U4", "Navigator:EG915U-CN")
    mapping.setdefault("U15", "Navigator:TPS55288")
    print("== apply module footprints ==")
    applied = apply_fp_map(mapping)
    print(json.dumps(applied, indent=2, default=str)[:2500])

    missing = [s["reference"] for s in list_schematic_symbols(SCH)["items"] if not s.get("footprint")]
    print("still missing footprint:", missing)

    print("== update PCB from schematic ==")
    upd = update_board_from_schematic(SCH, PCB)
    print(json.dumps(upd, indent=2, default=str)[:3000])

    print("== layout ==")
    lay = layout_board()
    print(json.dumps(lay, indent=2, default=str)[:3000])

    print("== autoroute ==")
    try:
        routed = route_board(PCB, router="grid", exclude=["GND"], timeout=300)
        print(json.dumps(routed, indent=2, default=str)[:3000])
    except Exception as exc:
        print("route error:", exc)
        routed = {"error": str(exc)}

    print("== summary ==")
    print(json.dumps(get_board_summary(PCB), indent=2, default=str)[:2500])
    return 0


if __name__ == "__main__":
    sys.exit(main())
