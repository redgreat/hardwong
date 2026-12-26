"""Render a window of extracted copper to PNG for visual diagnosis.

Usage: python render_window.py <x0> <y0> <x1> <y1> [scale_px_per_mm] [out.png]
Layer colours: F.Cu red, In3.Cu green, In4.Cu orange, B.Cu blue,
pads yellow (their layer tinted), vias white rings, net filter optional.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw

COPPER = os.path.join(os.environ.get("TEMP", "."), "exactcopper.json")
x0, y0, x1, y1 = [float(v) for v in sys.argv[1:5]]
S = float(sys.argv[5]) if len(sys.argv) > 5 else 40.0
OUT = sys.argv[6] if len(sys.argv) > 6 else os.path.join(os.environ.get("TEMP", "."), "window.png")
FOCUS = sys.argv[7] if len(sys.argv) > 7 else None

dst = json.load(open(COPPER))
W = int((x1 - x0) * S)
H = int((y1 - y0) * S)
img = Image.new("RGB", (W, H), (18, 20, 26))
dr = ImageDraw.Draw(img)

COL = {"F.Cu": (200, 60, 60), "In3.Cu": (60, 180, 90), "In4.Cu": (210, 150, 40),
       "B.Cu": (70, 110, 220), "In1.Cu": (90, 90, 110), "In2.Cu": (120, 80, 160)}


def P(x, y):
    return ((x - x0) * S, (y - y0) * S)


def wpx(w):
    return max(1, int(w * S))


def inwin(x, y):
    return x0 - 1 <= x <= x1 + 1 and y0 - 1 <= y <= y1 + 1


for t in dst["tracks"]:
    if not (inwin(t["x1"], t["y1"]) or inwin(t["x2"], t["y2"])):
        continue
    c = COL.get(t["layer"], (150, 150, 150))
    if FOCUS and t["net"] == FOCUS:
        c = (255, 220, 90)
    elif FOCUS:
        c = tuple(int(v * 0.45) for v in c)
    dr.line([P(t["x1"], t["y1"]), P(t["x2"], t["y2"])], fill=c, width=wpx(t["w"]))

for z in dst["zones"]:
    if z["layer"] not in ("F.Cu", "B.Cu"):
        continue
    pts = [P(px, py) for px, py in z["pts"]]
    if len(pts) < 3:
        continue
    c = COL.get(z["layer"], (150, 150, 150))
    if FOCUS and z["net"] == FOCUS:
        c = (255, 220, 90)
    elif FOCUS:
        c = tuple(int(v * 0.35) for v in c)
    dr.polygon(pts, outline=c)

for p in dst["pads"]:
    if not inwin(p["x"], p["y"]):
        continue
    r = max(1, int(min(p["w"], p["h"]) * S / 2))
    cx, cy = P(p["x"], p["y"])
    lay = "B.Cu" if p.get("back") else "F.Cu"
    c = (240, 210, 90) if (FOCUS and p["net"] == FOCUS) else COL.get(lay, (150, 150, 150))
    if FOCUS and p["net"] != FOCUS:
        c = tuple(int(v * 0.4) for v in c)
    dr.rectangle([cx - r, cy - r, cx + r, cy + r], fill=c)

for v in dst["vias"]:
    if not inwin(v["x"], v["y"]):
        continue
    r = max(2, int(v["size"] * S / 2))
    cx, cy = P(v["x"], v["y"])
    c = (255, 255, 255) if (FOCUS and v["net"] == FOCUS) else (170, 170, 180)
    if FOCUS and v["net"] != FOCUS:
        c = (70, 70, 80)
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=1)

# 1mm grid ticks
for gx in range(int(math.floor(x0)), int(math.ceil(x1)) + 1):
    px = (gx - x0) * S
    dr.line([(px, 0), (px, 6)], fill=(90, 90, 90))
    dr.text((px + 2, 6), str(gx), fill=(150, 150, 150))
for gy in range(int(math.floor(y0)), int(math.ceil(y1)) + 1):
    py = (gy - y0) * S
    dr.line([(0, py), (6, py)], fill=(90, 90, 90))
    dr.text((8, py), str(gy), fill=(150, 150, 150))

img.save(OUT)
print("wrote %s (%dx%d px, %.1f px/mm) x%.1f..%.1f y%.1f..%.1f focus=%s" % (OUT, W, H, S, x0, x1, y0, y1, FOCUS))
