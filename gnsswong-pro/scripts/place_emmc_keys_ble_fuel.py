#!/usr/bin/env python3
"""Place eMMC, 6 keys, MAX17055, MDBT50Q; wire MCU SDMMC/BLE pins; sync PCB."""
from __future__ import annotations

import json
import os
import sys

os.environ.setdefault("KICAD_MCP_KICAD_ROOT", r"E:\Program Files\KiCad\10.0")

from kicad_mcp.server import (  # noqa: E402
    add_symbol_to_schematic,
    label_pins,
    list_footprints,
    list_schematic_symbols,
    place_footprints,
    set_symbol_fields,
    update_board_from_schematic,
)

SCH = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\gnsswong_pro.kicad_sch"
PCB = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\gnsswong_pro.kicad_pcb"
PROJ = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad"


def existing_refs() -> set[str]:
    return {s["reference"] for s in list_schematic_symbols(SCH)["items"]}


def place(lib_id: str, reference: str, value: str, footprint: str, x: float, y: float,
          assignments: dict[str, str], global_nets: list[str] | None = None) -> dict:
    if reference in existing_refs():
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
        global_nets=global_nets or ["GND", "+3V3", "SENSOR_3V3"],
        project_dir=PROJ,
    )
    print("placed", reference, out.get("reference"), list((out.get("warnings") or [])[:2]))
    return out


def main() -> int:
    # --- 1) Remap MCU: free PD2 for SDMMC1_CMD; LTE_PWRKEY -> PG7 ---
    print("== label MCU pins ==")
    print(json.dumps(label_pins(SCH, "U16", {
        "116": "EMMC_CMD",          # PD2 SDMMC1_CMD
        "113": "EMMC_CK",           # PC12 SDMMC1_CK
        "98": "EMMC_D0",            # PC8
        "99": "EMMC_D1",            # PC9
        "111": "EMMC_D2",           # PC10
        "112": "EMMC_D3",           # PC11
        "93": "EMMC_RST_N",         # PG8
        "92": "MCU_LTE_PWRKEY_CTL", # PG7 (moved from PD2)
        "77": "BLE_UART_TX",        # PD8 USART3_TX -> module RX
        "78": "BLE_UART_RX",        # PD9 USART3_RX <- module TX
        "124": "BLE_RESET_N",       # PG9
        "125": "BLE_PWR_EN",        # PG10
        "126": "FUEL_ALRT_N",       # PG12
    }, project_dir=PROJ), indent=2, default=str)[:1500])

    # Also update old LTE_PWRKEY label owners if needed — circuit used /MCU_LTE_PWRKEY_CTL
    # label_pins should rename nets on those pads.

    # --- 2) Six keys ---
    print("== keys ==")
    keys = [
        ("SW1", "KEY_UP", 1120, 80),
        ("SW2", "KEY_DOWN", 1160, 80),
        ("SW3", "KEY_OK", 1200, 80),
        ("SW4", "KEY_BACK", 1120, 120),
        ("SW5", "KEY_POWER", 1160, 120),
        ("SW6", "KEY_RECORD", 1200, 120),
    ]
    for ref, net, x, y in keys:
        # 4-pin tact: A/B one pole, C/D other
        place(
            "LCSC:TS-FS66T-C-C",
            ref,
            "TS-FS66T-C-C",
            "LCSC:KEY-SMD_4P-L6.1-W6.1-P4.50-LS9.0",
            x, y,
            {"A": net, "B": net, "C": "GND", "D": "GND"},
            global_nets=["GND"],
        )

    # --- 3) eMMC ---
    print("== eMMC ==")
    emmc_assign = {
        "DAT0": "EMMC_D0",
        "DAT1": "EMMC_D1",
        "DAT2": "EMMC_D2",
        "DAT3": "EMMC_D3",
        "CMD": "EMMC_CMD",
        "CLK": "EMMC_CK",
        "RSTN": "EMMC_RST_N",
        "VCC": "+3V3",
        "VCCQ": "+3V3",
        "VDDI": "+3V3",
        "VSS": "GND",
        "VSSQ": "GND",
    }
    # Multiple power pins share names — assignments by name apply to all same-name pins in generator
    place(
        "LCSC:FEMDRW016G-88A43",
        "U17",
        "FEMDRW016G-88A43",
        "LCSC:FBGA-153_L13.0-W11.5-P0.50_MKEMA032GD1E-C",
        1080, 280,
        emmc_assign,
        global_nets=["GND", "+3V3"],
    )

    # --- 4) MAX17055 ---
    print("== MAX17055 ==")
    place(
        "LCSC:MAX17055ETB+T",
        "U18",
        "MAX17055ETB+T",
        "LCSC:TDFN-10_L2.5-W2.0-P0.40-BL-EP",
        40, 420,
        {
            "SCL": "PWR_I2C_SCL",
            "SDA": "PWR_I2C_SDA",
            "BATT": "BAT_PACK",
            "CSP": "FUEL_CSP",
            "CSN": "FUEL_CSN",
            "ALRT": "FUEL_ALRT_N",
            "REG": "FUEL_REG",
            "EP": "GND",
            "THRM": "GND",  # unused thermistor mode off
            "AIN": "GND",
            "N.C.": "",
        },
        global_nets=["GND"],
    )
    # 10mΩ sense placeholder as 0R between CSP/CSN nets — use a resistor
    place(
        "Device:R",
        "R35",
        "0.01 1%",
        "Resistor_SMD:R_1206_3216Metric",
        70, 420,
        {"1": "FUEL_CSP", "2": "FUEL_CSN"},
    )
    place(
        "Device:C",
        "C75",
        "1uF",
        "Capacitor_SMD:C_0603_1608Metric",
        55, 400,
        {"1": "FUEL_REG", "2": "GND"},
        global_nets=["GND"],
    )

    # --- 5) MDBT50Q BLE ---
    print("== MDBT50Q ==")
    place(
        "RF_Module:MDBT50Q-1MV2",
        "U19",
        "MDBT50Q-1MV2",
        "RF_Module:Raytac_MDBT50Q",
        860, 90,
        {
            "VDD": "SENSOR_3V3",
            "VDDH": "SENSOR_3V3",
            "DCCH": "BLE_DCCH",
            "GND": "GND",
            "P0.06": "BLE_UART_RX",  # module TX -> MCU RX
            "P0.08": "BLE_UART_TX",  # module RX <- MCU TX
            "SWDIO": "BLE_SWDIO",
            "SWDCLK": "BLE_SWDCLK",
            "P0.18": "BLE_RESET_N",  # app GPIO reset line (firmware)
        },
        global_nets=["GND", "SENSOR_3V3"],
    )
    # Decap near BLE
    place(
        "Device:C",
        "C76",
        "10uF",
        "Capacitor_SMD:C_0805_2012Metric",
        820, 90,
        {"1": "SENSOR_3V3", "2": "GND"},
        global_nets=["GND", "SENSOR_3V3"],
    )
    place(
        "Device:C",
        "C77",
        "100nF",
        "Capacitor_SMD:C_0603_1608Metric",
        820, 110,
        {"1": "SENSOR_3V3", "2": "GND"},
        global_nets=["GND", "SENSOR_3V3"],
    )
    place(
        "Device:C",
        "C82",
        "4.7uF",
        "Capacitor_SMD:C_0805_2012Metric",
        820, 130,
        {"1": "BLE_DCCH", "2": "GND"},
        global_nets=["GND"],
    )

    # Key pull-ups
    print("== key pullups ==")
    for i, (sw, net, x, y) in enumerate(keys):
        place(
            "Device:R",
            f"R{36+i}",
            "10k",
            "Resistor_SMD:R_0603_1608Metric",
            x, y - 30,
            {"1": "+3V3", "2": net},
            global_nets=["+3V3"],
        )

    # eMMC decoupling
    for i, (ref, val, fp, dx) in enumerate([
        ("C78", "10uF", "Capacitor_SMD:C_0805_2012Metric", 0),
        ("C79", "10uF", "Capacitor_SMD:C_0805_2012Metric", 20),
        ("C80", "100nF", "Capacitor_SMD:C_0603_1608Metric", 40),
        ("C81", "100nF", "Capacitor_SMD:C_0603_1608Metric", 60),
    ]):
        place("Device:C", ref, val, fp, 1080 + dx, 330, {"1": "+3V3", "2": "GND"}, ["GND", "+3V3"])

    print("== update PCB ==")
    upd = update_board_from_schematic(SCH, PCB)
    print(json.dumps({k: upd[k] for k in upd if k in ("added", "replaced", "without_footprint", "unresolved", "footprints", "nets")}, indent=2, default=str)[:2500])

    # Place new footprints
    fps = {it["reference"]: it for it in list_footprints(path=PCB, limit=400)["items"]}
    placements = []
    # front UI / RF / connectors stay front; new parts:
    layout = {
        # keys front under keypad area
        "SW1": (50, 40, 0, "front"),
        "SW2": (60, 40, 0, "front"),
        "SW3": (70, 40, 0, "front"),
        "SW4": (50, 50, 0, "front"),
        "SW5": (60, 50, 0, "front"),
        "SW6": (70, 50, 0, "front"),
        "R36": (50, 34, 90, "front"),
        "R37": (60, 34, 90, "front"),
        "R38": (70, 34, 90, "front"),
        "R39": (50, 56, 90, "front"),
        "R40": (60, 56, 90, "front"),
        "R41": (70, 56, 90, "front"),
        # eMMC back near MCU
        "U17": (88, 28, 0, "back"),
        "C78": (80, 28, 90, "back"),
        "C79": (80, 32, 90, "back"),
        "C80": (96, 28, 90, "back"),
        "C81": (96, 32, 90, "back"),
        # fuel gauge back near battery/charger
        "U18": (20, 48, 0, "back"),
        "R35": (26, 48, 90, "back"),
        "C75": (20, 42, 90, "back"),
        # BLE front side edge for antenna clearance
        "U19": (120, 28, 0, "front"),
        "C76": (112, 28, 90, "front"),
        "C77": (112, 32, 90, "front"),
    }
    for ref, (x, y, rot, side) in layout.items():
        if ref in fps:
            placements.append({"reference": ref, "x": x, "y": y, "rotation": rot, "side": side})
    if placements:
        # Prefer direct pcbnew if KiCad lock fights MCP place
        res = place_footprints(PCB, placements, drag_tracks=False)
        sides = {}
        for p in res.get("placed") or []:
            sides[p["side"]] = sides.get(p["side"], 0) + 1
        print("placed on board", len(res.get("placed") or []), sides)

    # Ensure flip via pcbnew for reliability while KiCad may be open
    import pcbnew
    board = pcbnew.LoadBoard(PCB)
    want_back = {"U17", "U18", "R35", "C75", "C78", "C79", "C80", "C81"}
    for fp in board.GetFootprints():
        ref = str(fp.GetReference())
        if ref in layout:
            x, y, rot, side = layout[ref]
            fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
            fp.SetOrientationDegrees(rot)
            want = side == "back"
            if want != bool(fp.IsFlipped()):
                fp.SetLayerAndFlip(pcbnew.B_Cu if want else pcbnew.F_Cu)
    board.Save(PCB)
    c = {"F": 0, "B": 0}
    board2 = pcbnew.LoadBoard(PCB)
    for fp in board2.GetFootprints():
        c["B" if fp.IsFlipped() else "F"] += 1
    print("board sides", c, "footprints", board2.GetCopperLayerCount(), "fps", len(list(board2.GetFootprints())))
    print("DONE refs now", len(existing_refs()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
