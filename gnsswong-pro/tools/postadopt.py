# postadopt.py - master orchestrator: runs full endgame sequence after round4 adoption
# usage: python postadopt.py plan   (show sequence)
# stages are executed manually/semi-automatically with gates
import sys, os, json, time
sys.stdout.reconfigure(encoding="utf-8")

SEQUENCE = """
POST-ADOPTION ENDGAME SEQUENCE (after eval+adopt)
=================================================
stage 1. MCP fill_zones on master              [external MCP call - refill after SES import]
stage 2. python tools/exactcopper.py           [model refresh - crash-proof extractor]
         copy %TEMP%/exactcopper.json -> exactcopper_live.json
stage 3. python tools/master_pipeline4.py oracle   [post-adoption oracle baseline]
stage 4. PLANE STITCH CAMPAIGN
         python tools/planestitch2.py scan     [rescan all GND/+3V3 islands on fresh model]
         review stitchplan_live.json
         python tools/planestitch2_inject.py inject  [validated injection, locked]
         MCP fill_zones                        [refill so stitches connect to planes]
         oracle verify: GND islands should drop 9->~4, +3V3 2->1
stage 5. USB-C VERIFY/REPAIR
         check /USB_5V /USB_CC1 /USB_CC2 islands
         if broken: trivial south-channel jumpers (gap 3.7-5mm, empty space)
stage 6. SIGNAL BATCH (endgame_driver)
         priority order by span desc:
           /LTE_CTS_1V8 /LTE_RTS_1V8 /MIC_PDM_DATA /GNSS_PWR_EN /SWDIO(done-reference)
           /LTE_REG_EN /CHG_STAT_N /BAT_PACK /BAT_NTC /IMU_MISO /IMU_MOSI
           /MCU_LTE_RTS(done-reference) /CHG_BATP /EMMC_D3 /CHG_ILIM
         micro-hop specials: /SYS_BB_L1 /MAG_CAP (core-insertion - separate surgery)
stage 7. PRODUCTION CLEANUP
         - eMMC 6 hole shorts (reroute arteries - NOT via deletion)
         - hole_clearance marginal items (via shifter)
         - power width 531 segments
         - dangling tracks/vias cleanup
         - isolated copper cleanup
stage 8. RF/MECH REVIEW
         - ANT2-2 ground neck (rule area allows tracks - no vias!)
         - BLE antenna inland review (8.8mm inland post-expansion)
         - 105x63 enclosure/battery/display/flex verification
         - JLC 0.3/0.2 via annulus (0.05mm ring) fabrication confirmation
stage 9. FINAL DRC + doc sync (AGENTS.md board size)
"""
print(SEQUENCE, flush=True)
