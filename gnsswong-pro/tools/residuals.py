# residuals.py - eviction-capable campaign for the 6 hard residual nets
import sys, time, json
sys.path.insert(0, r"D:\wangcw\Documents\github\hardwong\gnsswong-pro\tools")
sys.stdout.reconfigure(encoding="utf-8")
import pcbnew, shutil
import endgame2
from endgame2 import log, BOARD, LIVE, campaign

def main():
    queue = [("/CHG_BATP",0.12),("/CHG_BTST2",0.12),("/FUEL_ALRT_N",0.12),("/KEY_OK",0.12),("/SWCLK",0.12),("/SYS_RAW",0.25),("/WATER_ADC",0.12),("/BAT_PACK",0.2),("/BARO_INT",0.12),("/LTE_REG_EN",0.12)]
    campaign(queue)

main()




