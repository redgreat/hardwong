"""Audit the compact interfaces in freshly exported KiCad 10 CAM data."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
import tempfile

board = Path(__file__).resolve().parents[1] / "kicad/test_route.kicad_pcb"
cli = sys.argv[1] if len(sys.argv) > 1 else "kicad-cli"


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def flashes(file, ref):
    data = file.read_text(encoding="utf8")
    blocks = re.findall(r"%TO.C," + ref + r"\*%(.*?)%TD\*%", data, re.S)
    return [(int(x), int(y)) for block in blocks
            for x, y in re.findall(r"X(-?\d+)Y(-?\d+)D03\*", block)]


with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp)
    for command in (["gerbers", "-l", "F.Mask,F.Paste,B.Mask,B.Paste"], ["drill"]):
        subprocess.run([cli, "pcb", "export", *command, "-o", str(out), str(board)], check=True)
    job = json.loads((out / "test_route-job.gbrjob").read_text(encoding="utf8"))
    specs = job["GeneralSpecs"]
    require((specs["Finish"], specs["LayerNumber"], specs["BoardThickness"]) ==
            ("ENIG", 8, 1.6), "Unexpected finish or stack")
    copper = [l["Thickness"] for l in job["MaterialStackup"] if l["Type"] == "Copper"]
    require(copper == [0.035]*8, "Copper thickness changed")
    for span, count in [("front-in1", 4), ("in6-back", 35)]:
        data = (out / f"test_route-{span}.drl").read_text(encoding="utf8")
        require("T1C0.100" in data and len(re.findall("^X", data, re.M)) == count, span)
    mask = out / "test_route-F_Mask.gts"
    paste = out / "test_route-F_Paste.gtp"
    for ref in ["J7", "J9", "J10", "J13", "SW7"]:
        pads = flashes(mask, ref)
        require(len(pads) == (5 if ref == "J9" else 2), ref + " mask")
        require(not flashes(paste, ref), ref + " paste")
    require(sorted(flashes(mask, "J9")) == sorted((38000000, -40000000-i*1270000)
            for i in range(5)), "Probe positions changed")
    battery = {(8350000, -44500000), (8350000, -46500000),
               (2355000, -41605000), (2355000, -49395000)}
    for layer in [mask, paste]:
        require(sorted(flashes(layer, "J2")) == sorted(battery), "J2 Pico-Lock " + layer.name)
    for i in range(1,7):
        require(len(flashes(out / "test_route-B_Paste.gbp", f"SW{i}")) == 4, f"SW{i} paste")
    print("PASS", hashlib.sha256(board.read_bytes()).hexdigest())
