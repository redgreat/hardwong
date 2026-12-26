# residuals.py - eviction-capable campaign for remaining open signal nets
import sys, time, json
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew, shutil
import endgame2
from endgame2 import log, BOARD, LIVE, campaign

def main():
    # Remaining after microsuture2; CHG_PROG done
    queue = [
        ("/CHG_BTST2", 0.12),
        ("/SYS_RAW", 0.25),
        ("/WATER_ADC", 0.12),
        ("/BARO_INT", 0.12),
        ("/IMU_SCK", 0.12),
        ("/KEY_UP", 0.12),
        ("/FUEL_ALRT_N", 0.12),
        ("/BAT_PACK", 0.2),
    ]
    campaign(queue)

if __name__ == "__main__":
    main()




