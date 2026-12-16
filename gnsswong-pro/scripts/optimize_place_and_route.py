#!/usr/bin/env python3
"""Tighten functional-block placement to shorten ratsnest, then Freerouting."""
from __future__ import annotations

import json
import os
import sys
from collections import defaultdict
from pathlib import Path

os.environ.setdefault("KICAD_MCP_KICAD_ROOT", r"E:\Program Files\KiCad\10.0")

from kicad_mcp.server import (  # noqa: E402
    add_rule_area,
    add_zone,
    fill_zones,
    get_board_summary,
    list_footprints,
    place_footprints,
    remove_zones,
    route_board,
    schematic_netlist,
    set_net_classes,
)

ROOT = Path(r"D:\wangcw\Documents\github\hardwong\gnsswong-pro")
SCH = str(ROOT / "kicad" / "gnsswong_pro.kicad_sch")
PCB = str(ROOT / "kicad" / "gnsswong_pro.kicad_pcb")
BOARD_W, BOARD_H = 100.0, 58.0

# Majors — placement chosen to cut long airwires
MAJORS = [
    # Front: display / compute / RF modules
    {"reference": "J8", "x": 50.0, "y": 2.8, "angle": 90, "side": "front"},
    {"reference": "J10", "x": 64.0, "y": 3.0, "angle": 0, "side": "front"},
    {"reference": "U16", "x": 50.0, "y": 27.0, "angle": 0, "side": "front"},
    {"reference": "Y1", "x": 38.5, "y": 27.0, "angle": 0, "side": "front"},
    {"reference": "C59", "x": 38.5, "y": 23.5, "angle": 0, "side": "front"},
    {"reference": "C60", "x": 41.5, "y": 23.5, "angle": 0, "side": "front"},
    # GNSS module near left RF / SMA
    {"reference": "U3", "x": 23.0, "y": 15.5, "angle": 0, "side": "front"},
    # LTE near SIM (left-bottom) — was far right, caused long SIM airwires
    {"reference": "U4", "x": 32.0, "y": 40.0, "angle": 0, "side": "front"},
    {"reference": "U8", "x": 48.0, "y": 40.0, "angle": 0, "side": "back"},
    {"reference": "U9", "x": 54.0, "y": 40.0, "angle": 0, "side": "back"},
    # BLE on right edge for onboard ant clearance
    {"reference": "U19", "x": 90.0, "y": 14.0, "angle": 0, "side": "front"},
    {"reference": "U11", "x": 64.0, "y": 14.0, "angle": 0, "side": "front"},
    {"reference": "MK1", "x": 72.0, "y": 14.0, "angle": 0, "side": "front"},
    {"reference": "Q1", "x": 64.0, "y": 19.0, "angle": 0, "side": "front"},
    {"reference": "BZ1", "x": 78.0, "y": 22.0, "angle": 0, "side": "front"},
    {"reference": "J9", "x": 38.0, "y": 40.0, "angle": 0, "side": "front"},
    {"reference": "J7", "x": 58.0, "y": 36.0, "angle": 0, "side": "front"},
    {"reference": "J2", "x": 12.0, "y": 40.0, "angle": 90, "side": "front"},
    # Back: eMMC under MCU (shortest SDMMC)
    {"reference": "U17", "x": 50.0, "y": 27.0, "angle": 0, "side": "back"},
    # GNSS ceramic under/near U3 (was x=84 — long RF)
    {"reference": "ANT1", "x": 22.0, "y": 32.0, "angle": 0, "side": "back"},
    {"reference": "ANT2", "x": 55.0, "y": 5.2, "angle": 0, "side": "back"},
    {"reference": "J6", "x": 1.5, "y": 12.0, "angle": 180, "side": "back"},
    {"reference": "R4", "x": 8.0, "y": 14.0, "angle": 0, "side": "back"},
    {"reference": "R5", "x": 28.0, "y": 24.0, "angle": 0, "side": "back"},
    {"reference": "R3", "x": 28.0, "y": 20.0, "angle": 0, "side": "back"},
    {"reference": "C12", "x": 28.0, "y": 22.0, "angle": 0, "side": "back"},
    {"reference": "L2", "x": 32.0, "y": 18.0, "angle": 0, "side": "front"},
    {"reference": "D1", "x": 8.0, "y": 18.0, "angle": 0, "side": "back"},
    {"reference": "D2", "x": 40.0, "y": 36.0, "angle": 0, "side": "back"},
    # Cards / USB left-bottom edge
    {"reference": "J3", "x": 5.5, "y": 28.0, "angle": 90, "side": "back"},
    {"reference": "J11", "x": 8.0, "y": 48.5, "angle": 180, "side": "back"},
    {"reference": "J1", "x": 24.0, "y": 55.0, "angle": 0, "side": "back"},
    # Power near USB/battery
    {"reference": "U1", "x": 28.0, "y": 48.0, "angle": 0, "side": "back"},
    {"reference": "U18", "x": 18.0, "y": 44.0, "angle": 0, "side": "back"},
    {"reference": "U13", "x": 40.0, "y": 48.0, "angle": 0, "side": "back"},
    {"reference": "U14", "x": 48.0, "y": 48.0, "angle": 0, "side": "back"},
    {"reference": "U15", "x": 58.0, "y": 48.0, "angle": 0, "side": "back"},
    {"reference": "L1", "x": 18.0, "y": 48.0, "angle": 0, "side": "back"},
    {"reference": "L3", "x": 36.0, "y": 52.0, "angle": 0, "side": "back"},
    {"reference": "L4", "x": 44.0, "y": 52.0, "angle": 0, "side": "back"},
    {"reference": "L5", "x": 54.0, "y": 52.0, "angle": 0, "side": "back"},
    {"reference": "L6", "x": 64.0, "y": 44.0, "angle": 0, "side": "back"},
    {"reference": "Q2", "x": 66.0, "y": 50.0, "angle": 0, "side": "back"},
    {"reference": "Q3", "x": 72.0, "y": 50.0, "angle": 0, "side": "back"},
    {"reference": "Q4", "x": 60.0, "y": 36.0, "angle": 0, "side": "back"},
    {"reference": "Q5", "x": 66.0, "y": 36.0, "angle": 0, "side": "back"},
    {"reference": "U2", "x": 14.0, "y": 20.0, "angle": 0, "side": "back"},
    # Sensors under MCU cluster
    {"reference": "U5", "x": 38.0, "y": 16.0, "angle": 0, "side": "back"},
    {"reference": "U6", "x": 44.0, "y": 14.0, "angle": 0, "side": "back"},
    {"reference": "U7", "x": 48.0, "y": 16.0, "angle": 0, "side": "back"},
    {"reference": "U10", "x": 56.0, "y": 14.0, "angle": 0, "side": "back"},
    {"reference": "U12", "x": 72.0, "y": 36.0, "angle": 0, "side": "back"},
    {"reference": "TH1", "x": 44.0, "y": 36.0, "angle": 0, "side": "back"},
    # Keys / LEDs bottom
    {"reference": "SW1", "x": 38.0, "y": 54.5, "angle": 0, "side": "back"},
    {"reference": "SW2", "x": 46.0, "y": 54.5, "angle": 0, "side": "back"},
    {"reference": "SW3", "x": 54.0, "y": 54.5, "angle": 0, "side": "back"},
    {"reference": "SW4", "x": 62.0, "y": 54.5, "angle": 0, "side": "back"},
    {"reference": "SW5", "x": 70.0, "y": 54.5, "angle": 0, "side": "back"},
    {"reference": "SW6", "x": 78.0, "y": 54.5, "angle": 0, "side": "back"},
    {"reference": "D3", "x": 86.0, "y": 54.5, "angle": 0, "side": "back"},
    {"reference": "D4", "x": 90.0, "y": 54.5, "angle": 0, "side": "back"},
    {"reference": "D5", "x": 94.0, "y": 54.5, "angle": 0, "side": "back"},
    {"reference": "D6", "x": 94.0, "y": 50.0, "angle": 0, "side": "back"},
    {"reference": "RGB1", "x": 86.0, "y": 50.0, "angle": 0, "side": "back"},
    {"reference": "R50", "x": 86.0, "y": 46.5, "angle": 0, "side": "back"},
    {"reference": "R51", "x": 90.0, "y": 46.5, "angle": 0, "side": "back"},
    {"reference": "R52", "x": 94.0, "y": 46.5, "angle": 0, "side": "back"},
    {"reference": "R53", "x": 90.0, "y": 50.0, "angle": 0, "side": "back"},
    {"reference": "R54", "x": 18.0, "y": 50.0, "angle": 0, "side": "back"},
    {"reference": "R55", "x": 22.0, "y": 50.0, "angle": 0, "side": "back"},
    {"reference": "R56", "x": 26.0, "y": 50.0, "angle": 0, "side": "back"},
]

# Anchor IC for passive clustering
ANCHORS = {
    "U16": (50.0, 27.0),
    "U17": (50.0, 27.0),
    "U3": (23.0, 15.5),
    "U4": (32.0, 40.0),
    "U1": (28.0, 48.0),
    "U13": (40.0, 48.0),
    "U14": (48.0, 48.0),
    "U15": (58.0, 48.0),
    "U19": (90.0, 14.0),
    "U18": (18.0, 44.0),
    "J8": (50.0, 2.8),
    "J1": (24.0, 55.0),
    "ANT1": (22.0, 32.0),
    "ANT2": (55.0, 5.2),
}


def load_items():
    return list_footprints(path=PCB, limit=500)["items"]


def cluster_passives(on_board: set[str], placed: set[str]) -> list[dict]:
    """Put leftover R/C/L near the IC that shares the most nets with them."""
    nl = schematic_netlist(SCH, include_nodes=True, limit=2000)
    # net -> refs
    net_refs: dict[str, set[str]] = defaultdict(set)
    comps = nl.get("components") or nl.get("parts") or []
    nets = nl.get("nets") or []
    # Prefer nets structure
    if nets:
        for n in nets:
            name = n.get("name") or n.get("net") or ""
            if not name or name in ("GND", "+3V3", "SENSOR_3V3") or name.endswith("VDD"):
                # still use power lightly
                pass
            for node in n.get("nodes") or n.get("pins") or []:
                if isinstance(node, dict):
                    ref = node.get("ref") or node.get("reference")
                elif isinstance(node, str) and "." in node:
                    ref = node.split(".", 1)[0]
                else:
                    continue
                if ref:
                    net_refs[name].add(ref)
    else:
        # fallback: components with pin nets
        for c in comps:
            ref = c.get("reference") or c.get("ref")
            for pin, net in (c.get("nets") or {}).items():
                if isinstance(net, str):
                    net_refs[net].add(ref)

    # For each passive, score anchors by shared nets
    leftover = sorted(
        r
        for r in on_board - placed
        if r[0] in "RCL" or r.startswith(("R", "C", "L"))
    )
    # Also any other leftovers
    other = sorted(on_board - placed - set(leftover))

    fills: list[dict] = []
    # Keepouts: ANT1 box, ANT2 strip, key row
    def ok(x, y):
        if x < 3 or y < 3 or x > BOARD_W - 3 or y > BOARD_H - 3:
            return False
        if 9 <= x <= 35 and 19 <= y <= 45:  # ANT1 keepout-ish
            return False
        if 29 <= x <= 81 and y < 11:  # ANT2
            return False
        if y > 51:  # keys
            return False
        return True

    # Grid fill near preferred anchor
    slots_used: set[tuple[int, int]] = set()

    def place_near(ref: str, ax: float, ay: float, side: str):
        for rad in range(0, 20):
            for dx in range(-rad, rad + 1):
                for dy in range(-rad, rad + 1):
                    if max(abs(dx), abs(dy)) != rad and rad > 0:
                        continue
                    x = round(ax + dx * 2.0, 2)
                    y = round(ay + dy * 2.0, 2)
                    key = (int(x * 5), int(y * 5))
                    if key in slots_used:
                        continue
                    if not ok(x, y):
                        continue
                    slots_used.add(key)
                    fills.append({"reference": ref, "x": x, "y": y, "angle": 0, "side": side})
                    return True
        # fallback bottom-left grid
        for y in [48, 46, 44, 42, 20, 22]:
            for x in [70, 74, 78, 82, 86]:
                key = (int(x * 5), int(y * 5))
                if key in slots_used or not ok(x, y):
                    continue
                slots_used.add(key)
                fills.append({"reference": ref, "x": float(x), "y": float(y), "angle": 0, "side": side})
                return True
        return False

    for ref in leftover + other:
        # shared nets with anchors
        scores = {a: 0 for a in ANCHORS}
        for net, refs in net_refs.items():
            if ref not in refs:
                continue
            powerish = net in ("GND", "+3V3", "SENSOR_3V3") or "VDD" in net or net.startswith("+")
            w = 1 if powerish else 5
            for a in ANCHORS:
                if a in refs:
                    scores[a] += w
        best = max(scores, key=scores.get)
        if scores[best] == 0:
            best = "U16"
        ax, ay = ANCHORS[best]
        # passives mostly back to free front for modules
        side = "back"
        if ref in {"C59", "C60", "C12", "L2", "R3"}:
            side = "front" if ref in {"C59", "C60", "L2"} else "back"
        place_near(ref, ax, ay, side)

    return fills


def main() -> int:
    items = load_items()
    on = {it["reference"] for it in items}
    print("board fps", len(on))

    majors = [p for p in MAJORS if p["reference"] in on]
    print("placing majors", len(majors))
    r1 = place_footprints(board=PCB, placements=majors, drag_tracks=False)
    print("majors placed", len(r1.get("placed") or []), "failed", r1.get("failed"))

    placed = {p["reference"] for p in majors}
    fills = cluster_passives(on, placed)
    print("clustering passives", len(fills))
    if fills:
        r2 = place_footprints(board=PCB, placements=fills, drag_tracks=False)
        print("fill placed", len(r2.get("placed") or []), "failed", r2.get("failed"))

    # Refresh keepouts for new ANT positions
    try:
        remove_zones(PCB, rule_areas=True, name="ANT*")
    except Exception as e:
        print("remove keepouts", e)
    layers = ["F.Cu", "B.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu"]
    print(
        add_rule_area(
            PCB,
            layers=layers,
            rect={"x": 9.0, "y": 19.0, "width": 26.0, "height": 26.0},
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
            rect={"x": 29.0, "y": 0.0, "width": 52.0, "height": 11.0},
            name="ANT2_ADCP001_50x12_KEEPOUT",
            no_tracks=False,
            no_vias=True,
            no_copper_pour=True,
        )
    )

    # Clear copper pours BEFORE routing — filled zones block the grid router
    # and make Freerouting extremely slow / timeout without writing tracks.
    # Always pass net= or name=; bare remove_zones() pops a KiCad MCP error dialog.
    try:
        print(remove_zones(PCB, net="GND"))
    except Exception as e:
        print("remove GND zones", e)

    print("== net classes ==")
    print(
        set_net_classes(
            PCB,
            [
                {
                    "name": "Default",
                    "track_width": 0.15,
                    "via_diameter": 0.5,
                    "via_drill": 0.25,
                    "clearance": 0.15,
                },
                {
                    "name": "Power",
                    "track_width": 0.4,
                    "via_diameter": 0.7,
                    "via_drill": 0.35,
                    "clearance": 0.2,
                    "nets": [
                        "GND",
                        "+3V3",
                        "SENSOR_3V3",
                        "+3V3_GNSS",
                        "/GNSS_3V3",
                        "/LTE_3V8",
                        "/SYS_RAW",
                        "/BAT_PACK",
                        "/USB_5V",
                        "VBUS",
                        "VBAT",
                        "+5V",
                    ],
                },
                {
                    "name": "RF",
                    "track_width": 0.3,
                    "via_diameter": 0.6,
                    "via_drill": 0.3,
                    "clearance": 0.25,
                    "nets": [
                        "/GNSS_RF_IN",
                        "/GNSS_ANT",
                        "GNSS_INT_ANT",
                        "/GNSS_EXT_ANT",
                        "/LTE_RF",
                        "LTE_RF",
                    ],
                },
            ],
        )
    )

    print("== Freerouting (no pours; pour after) ==")
    routed = route_board(
        PCB,
        router="freerouting",
        passes=25,
        timeout=2400,
        optimize=False,
        keep_existing=False,
    )
    print(json.dumps({k: routed.get(k) for k in routed if k != "details"}, indent=2, default=str)[:3000])

    # Re-add GND pour after tracks exist
    add_zone(
        PCB,
        net="GND",
        layers=["F.Cu", "B.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu"],
        points="board",
        inset=0.35,
        clearance=0.2,
        min_thickness=0.2,
        fill=True,
    )
    print(fill_zones(PCB))

    items2 = load_items()
    sides = {}
    for it in items2:
        sides[it.get("layer", "?")] = sides.get(it.get("layer", "?"), 0) + 1
    print("sides", sides)
    print(json.dumps(get_board_summary(path=PCB), indent=2, default=str)[:1500])
    return 0


if __name__ == "__main__":
    sys.exit(main())
