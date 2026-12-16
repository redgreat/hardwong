# rebuild_v2.py - restore -> DRC -> fanout(fixed) -> inject
import sys, shutil, os, subprocess
sys.path.insert(0, r"C:\Users\wangcw\AppData\Local\Temp")
sys.stdout.reconfigure(encoding="utf-8")
TMP = r"C:\Users\wangcw\AppData\Local\Temp"
PCB = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.kicad_pcb"
DRC = r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\kicad\test_route.drc.json"
KCLI = r"E:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
print("[1/4] restore baseline", flush=True)
shutil.copy(PCB + ".bak-pre-fanout-first", PCB)
print("[2/4] regenerate baseline DRC", flush=True)
subprocess.run([KCLI, "pcb", "drc", "--format", "json", "--refill-zones", "-o", DRC, PCB],
               capture_output=True, timeout=600)
print("  drc size:", os.path.getsize(DRC), flush=True)
print("[3/4] fanout (fixed validation)", flush=True)
import round3_fanout
round3_fanout.main(PCB, DRC, os.path.join(TMP, "fanout_signals.json"))
print("[4/4] inject fanout", flush=True)
from inject_routed import inject_signals
inject_signals(PCB, os.path.join(TMP, "fanout_signals.json"))
print("STAGES DONE", flush=True)
