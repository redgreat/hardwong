// Builds the schematic of low-cost-gps-tracker via the EasyEDA Pro Source API.
// Each pin with a net gets a short stub wire carrying the net name, so pins on the same net connect by name.
const A = (typeof __CLI__ !== 'undefined' && __CLI__.args) || {};
const MODE = A.mode || 'all';
const ctx = { projectId: '827c482d5938e97627a0d27ef81e5a493f5af9f342915fb43b3c91842625c772', schematicName: 'Schematic2', pageName: 'P1' };
const STUB = 10;

const NC = null;
const G = 'GND';
const parts = [
  // MCU: ESP32-C3-MINI-1 (native USB on IO18/IO19, UART to GNSS on IO4/IO5, UART to 4G on IO7/IO8)
  { ref: 'U1', lcsc: 'C2838502', x: 1000, y: 2000, pins: { GND: G, '3V3': '+3V3', EN: 'EN', IO0: 'BOOT', IO1: 'BME_CS', IO2: 'FLASH_CS', IO3: 'PWRKEY', IO4: 'GNSS_RXD', IO5: 'GNSS_TXD', IO6: 'PPS', IO7: 'MCU_TX_4G', IO8: '4G_TX_MCU', IO9: 'IMU_CS', IO10: 'SCK', IO18: 'USB_DM', IO19: 'USB_DP', RXD0: 'MOSI', TXD0: 'MISO' } },
  // 4G: Quectel-compatible ML307R-DL (China Mobile, LTE Cat.1)
  { ref: 'U2', lcsc: 'C48982537', x: 3500, y: 2000, pins: { GND: G, VBAT: 'V4G', 'PWR_ON/OFF': 'PWRKEY', UART0_TXD: '4G_TX_MCU', UART0_RXD: 'MCU_TX_4G', NETLIGHT: 'NETLIGHT', ANT_MAIN: 'ANT4G', USIM_PWR: 'USIM_PWR', USIM_CLK: 'USIM_CLK', USIM_RESET: 'USIM_RST', USIM_DATA: 'USIM_DATA', USIM_DET: 'USIM_DET' } },
  // GNSS: u-blox MAX-M10S
  { ref: 'U3', lcsc: 'C4153167', x: 1000, y: 6000, pins: { GND: G, TXD: 'GNSS_TXD', RXD: 'GNSS_RXD', TIMEPULSE: 'PPS', EXTINT: G, V_BCKP: 'VBCKP', V_IO: '+3V3_GNSS', VCC: '+3V3_GNSS', RESET_N: 'GNSS_RST', RF_IN: 'GNSS_RF', VIO_SEL: G, SAFEBOOT_N: 'SAFEBOOT' } },
  // IMU: Bosch BMI270 in SPI mode
  { ref: 'U4', lcsc: 'C2836813', x: 2400, y: 6000, pins: { GND: G, GNDIO: G, VDD: '+3V3', VDDIO: '+3V3', SDO: 'MISO', CSB: 'IMU_CS', SCX: 'SCK', SDX: 'MOSI' } },
  // Environment: Bosch BME280 in SPI mode
  { ref: 'U5', lcsc: 'C92489', x: 2400, y: 7200, pins: { GND: G, CSB: 'BME_CS', SDI: 'MOSI', SCK: 'SCK', SDO: 'MISO', VDDIO: '+3V3', VDD: '+3V3' } },
  // Storage: Winbond W25Q128JVSIQ (SPI)
  { ref: 'U6', lcsc: 'C97521', x: 3600, y: 6000, pins: { 'CS#': 'FLASH_CS', DO: 'MISO', IO2: '+3V3', IO3: '+3V3', GND: G, DI: 'MOSI', CLK: 'SCK', VCC: '+3V3' } },
  // Charger: TI BQ25895RTWR (power path, 5A switch-mode)
  { ref: 'U7', lcsc: 'C80200', x: 6000, y: 2000, pins: { VBUS: 'VBUS', OTG: G, CE: G, STAT: 'CHG_STAT', TS: 'TS', BAT: 'VBAT', SYS: 'VSYS', PGND: G, SW: 'SW', BTST: 'BTST', REGN: 'REGN', PMID: 'PMID', DSEL: G, PAD: G } },
  // Boost: TI TPS63802 buck-boost, 3.9 V for 4G
  { ref: 'U8', lcsc: 'C1849531', x: 6000, y: 5000, pins: { EN: 'VSYS', MODE: G, AGND: G, FB: 'FB_V4G', VOUT: 'V4G', L2: 'L_BB2', GND: G, L1: 'L_BB1', VIN: 'VSYS' } },
  // LDO: TI TPS7A0233 3.3 V for MCU/sensors
  { ref: 'U10', lcsc: 'C3093665', x: 8000, y: 4500, pins: { IN: 'VSYS', GND: G, EN: 'VSYS', OUT: '+3V3' } },
  // LDO: TI TPS7A0233 3.3 V dedicated to GNSS
  { ref: 'U11', lcsc: 'C3093665', x: 8000, y: 6000, pins: { IN: 'VSYS', GND: G, EN: 'VSYS', OUT: '+3V3_GNSS' } },
  // USB-C receptacle (charging + ESP32 native USB)
  { ref: 'J1', lcsc: 'C2765186', x: 6000, y: 8500, pins: { A1B12: G, B1A12: G, A4B9: 'VBUS', B4A9: 'VBUS', A6: 'USB_DP', B6: 'USB_DP', A7: 'USB_DM', B7: 'USB_DM', A5: 'CC1', B5: 'CC2', A8: NC, B8: NC, 13: G, 14: G } },
  // Backup battery for GNSS ephemeris: SII MS421R rechargeable coin cell (4.8 x 2.1 mm, reflow). Pin 1 = +, pin 2 = -.
  // Charged from +3V3 through R14 (SII: charge voltage <= 3.3 V, series resistor >= 620 ohm at 3.3 V).
  { ref: 'BT2', lcsc: 'C5447781', x: 9000, y: 4000, pins: { 1: 'VBCKP', 2: G } },
  { ref: 'R14', lcsc: 'C21190', x: 9000, y: 4600, pins: { 1: '+3V3', 2: 'VBCKP' } },
  // Battery connector (PH2.0 2P, 103450 pack): pin 1 = B+, pin 2 = B-
  { ref: 'BT1', lcsc: 'C2842697', x: 9000, y: 2000, pins: { 1: 'VBAT', 2: G, '+': 'VBAT', '-': G } },
  // Power inductors (TDK VLS4012ET series, shielded): L1 = 2.2uH for BQ25895 (SW->VSYS), L2 = 1.0uH for TPS63802
  { ref: 'L1', lcsc: 'C76867', x: 11000, y: 2000, pins: { 1: 'SW', 2: 'VSYS' } },
  { ref: 'L2', lcsc: 'C5830019', x: 11000, y: 5000, pins: { 1: 'L_BB1', 2: 'L_BB2' } },
  // Built-in antennas (no connectors, for a sealed enclosure). GNSS: PULSE W3011 ceramic; 4G: MyAntenna ADCP001 SMD PCB antenna.
  { ref: 'ANT1', lcsc: 'C6604735', x: 13000, y: 2000, pins: { 1: 'GNSS_RF', 2: G } },
  { ref: 'ANT2', lcsc: 'C42414495', x: 13000, y: 4000, pins: { 1: 'ANT4G', 2: G, 5: G, 6: G, 7: G } },
  // Status LEDs: charge (BQ25895 STAT, active low) and GNSS fix (PPS pulses)
  { ref: 'R12', lcsc: 'C21190', x: 13000, y: 6000, pins: { 1: 'CHG_STAT', 2: 'LED_CHG' } },
  { ref: 'D3', lcsc: 'C2286', x: 13000, y: 6600, pins: { 1: 'LED_CHG', 2: G } },
  { ref: 'R13', lcsc: 'C21190', x: 13600, y: 6000, pins: { 1: 'PPS', 2: 'LED_FIX' } },
  { ref: 'D4', lcsc: 'C2286', x: 13600, y: 6600, pins: { 1: 'LED_FIX', 2: G } },
  // Nano-SIM socket (push-pull, removable physical SIM, no eSIM) for the 4G module. C1 VCC, C2 RST, C3 CLK, C5 GND, C6 VPP (NC), C7 I/O, EH = shell GND.
  { ref: 'U12', lcsc: 'C53207806', x: 3500, y: 9000, pins: { C1: 'USIM_PWR', C2: 'USIM_RST', C3: 'USIM_CLK', C5: G, C7: 'USIM_DATA', 1: G, 2: G } },
  // Tact switches: BOOT, RESET (EN), PWR (4G PWRKEY). Pins 1&2 are one terminal, 3&4 the other.
  { ref: 'SW1', lcsc: 'C55200590', x: 800, y: 900, pins: { 1: 'BOOT', 2: 'BOOT', 3: G, 4: G } },
  { ref: 'SW2', lcsc: 'C55200590', x: 800, y: 1300, pins: { 1: 'EN', 2: 'EN', 3: G, 4: G } },
  // Sealed tact switch for the power key (inside the sealed enclosure)
  { ref: 'SW3', lcsc: 'C49023761', x: 800, y: 1700, pins: { 1: 'PWRKEY', 2: 'PWRKEY', 3: G, 4: G } },
  // Resistors (0603). Values are carried by the LCSC device.
  { ref: 'R1', lcsc: 'C25804', x: 500, y: 10500, pins: { 1: '+3V3', 2: 'EN' } },
  { ref: 'R2', lcsc: 'C25804', x: 1200, y: 10500, pins: { 1: '+3V3', 2: 'BOOT' } },
  { ref: 'R3', lcsc: 'C25804', x: 1900, y: 10500, pins: { 1: '+3V3_GNSS', 2: 'GNSS_RST' } },
  { ref: 'R4', lcsc: 'C25804', x: 2600, y: 10500, pins: { 1: '+3V3_GNSS', 2: 'SAFEBOOT' } },
  { ref: 'R5', lcsc: 'C25804', x: 3300, y: 10500, pins: { 1: 'TS', 2: G } },
  { ref: 'R6', lcsc: 'C269697', x: 4000, y: 10500, pins: { 1: 'V4G', 2: 'FB_V4G' } },
  { ref: 'R7', lcsc: 'C21190', x: 4700, y: 10500, pins: { 1: 'FB_V4G', 2: G } },
  { ref: 'R8', lcsc: 'C269696', x: 5400, y: 10500, pins: { 1: 'CC1', 2: G } },
  { ref: 'R9', lcsc: 'C269696', x: 6100, y: 10500, pins: { 1: 'CC2', 2: G } },
  { ref: 'R10', lcsc: 'C21190', x: 6800, y: 10500, pins: { 1: 'NETLIGHT', 2: 'LED_NET' } },
  { ref: 'R11', lcsc: 'C21190', x: 7500, y: 10500, pins: { 1: '+3V3', 2: 'LED_PWR' } },
  // LEDs (0603 red): pin 1 = anode, pin 2 = cathode
  { ref: 'D1', lcsc: 'C2286', x: 500, y: 11100, pins: { 1: 'LED_NET', 2: G } },
  { ref: 'D2', lcsc: 'C2286', x: 1200, y: 11100, pins: { 1: 'LED_PWR', 2: G } },
  // Capacitors
  { ref: 'C1', lcsc: 'C15849', x: 1900, y: 11100, pins: { 1: 'EN', 2: G } },
  { ref: 'C2', lcsc: 'C15850', x: 2600, y: 11100, pins: { 1: 'VBUS', 2: G } },
  { ref: 'C3', lcsc: 'C15850', x: 3300, y: 11100, pins: { 1: 'PMID', 2: G } },
  { ref: 'C4', lcsc: 'C15850', x: 4000, y: 11100, pins: { 1: 'REGN', 2: G } },
  { ref: 'C5', lcsc: 'C14663', x: 4700, y: 11100, pins: { 1: 'BTST', 2: 'SW' } },
  { ref: 'C6', lcsc: 'C15850', x: 5400, y: 11100, pins: { 1: 'VBAT', 2: G } },
  { ref: 'C7', lcsc: 'C45783', x: 6100, y: 11100, pins: { 1: 'VSYS', 2: G } },
  { ref: 'C8', lcsc: 'C15850', x: 6800, y: 11100, pins: { 1: 'VSYS', 2: G } },
  { ref: 'C9', lcsc: 'C45783', x: 7500, y: 11100, pins: { 1: 'V4G', 2: G } },
  { ref: 'C10', lcsc: 'C45783', x: 8200, y: 11100, pins: { 1: 'V4G', 2: G } },
  { ref: 'C11', lcsc: 'C15849', x: 8900, y: 11100, pins: { 1: 'VSYS', 2: G } },
  { ref: 'C12', lcsc: 'C15849', x: 9600, y: 11100, pins: { 1: '+3V3', 2: G } },
  { ref: 'C13', lcsc: 'C15849', x: 10300, y: 11100, pins: { 1: '+3V3_GNSS', 2: G } },
  { ref: 'C14', lcsc: 'C14663', x: 500, y: 11700, pins: { 1: '+3V3', 2: G } },
  { ref: 'C15', lcsc: 'C14663', x: 1200, y: 11700, pins: { 1: '+3V3', 2: G } },
  { ref: 'C16', lcsc: 'C14663', x: 1900, y: 11700, pins: { 1: '+3V3', 2: G } },
  { ref: 'C17', lcsc: 'C14663', x: 2600, y: 11700, pins: { 1: '+3V3', 2: G } },
  { ref: 'C18', lcsc: 'C14663', x: 3300, y: 11700, pins: { 1: '+3V3_GNSS', 2: G } },
  { ref: 'C19', lcsc: 'C15850', x: 4000, y: 11700, pins: { 1: '+3V3_GNSS', 2: G } },
  { ref: 'C20', lcsc: 'C14663', x: 4700, y: 11700, pins: { 1: 'V4G', 2: G } },
];

const lib = {};
async function device(lcsc) {
  if (!lib[lcsc]) {
    const d = await eda.lib_Device.getByLcscIds(lcsc);
    if (!d) throw new Error('device not found ' + lcsc);
    const g = await eda.lib_Symbol.getGeometry(d.symbolUuid, d.libraryUuid);
    lib[lcsc] = { d, g };
  }
  return lib[lcsc];
}

function outward(p, bb) {
  const cx = (bb.minX + bb.maxX) / 2, cy = (bb.minY + bb.maxY) / 2;
  return p.side === 'left' || p.side === 'right' ? [p.side === 'left' ? -1 : 1, 0] : [0, Math.sign(p.y - cy) || 1];
}

const log = [];
const placed = [];
const done = (A.skip || []);
const only = A.only || null;
const subset = (MODE === 'test' ? parts.filter(p => p.ref === 'U1') : parts).filter(p => !done.includes(p.ref) && (!only || only.includes(p.ref)));
for (const part of subset) {
  const { d, g } = await device(part.lcsc);
  const add = await eda.sch_SourcePrimitiveComponent.add({ ...ctx, libraryUuid: d.libraryUuid, name: d.name, x: part.x, y: part.y, designator: part.ref, rotation: 0, mirror: false });
  if (!add || add.ok === false) { log.push({ ref: part.ref, err: add?.error ?? add }); continue; }
  const pinsGeo = g.pins;
  const bb = g.bodyBBox;
  const cnt = { stub: 0, skipped: [] };
  for (const pin of pinsGeo) {
    const net = part.pins[pin.pinNumber] !== undefined ? part.pins[pin.pinNumber] : part.pins[pin.pinName];
    if (net === undefined || net === null) continue;
    const ax = part.x + pin.x, ay = part.y + pin.y;
    const [dx, dy] = outward(pin, bb);
    const line = [ax, ay, ax + dx * STUB, ay + dy * STUB];
    const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line, net });
    if (w && w.ok === false) cnt.skipped.push(pin.pinNumber + ':' + JSON.stringify(w.error));
    else cnt.stub++;
  }
  placed.push({ ref: part.ref, name: d.name, stubs: cnt.stub, skipped: cnt.skipped, geo: pinsGeo.map(p => [p.pinNumber, p.pinName, part.x + p.x, part.y + p.y]) });
}
return { mode: MODE, placed, log };
