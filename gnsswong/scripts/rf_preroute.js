// Manual RF pre-routing: GNSS feed + 4G feed, 14mil (~50R microstrip vs inner1 GND).
// Geometry corrections baked in:
//  - C22 moved east to x1940 so its GND pad does not sit on the x1900 feed line
//  - C23 moved to (905,378) rot270 next to the 4G feed vertical
//  - GNSS RF escapes west along y1160 before turning (avoids flanking GND pads)
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const log = [];

const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
const byDes = {};
for (const c of comps) byDes[c.getState_Designator ? c.getState_Designator() : c.designator] = c;

// reposition shunt capacitors
for (const [des, m] of Object.entries({
  C22: { x: 1940, y: 1005, layer: 1, rotation: 90 },
  C23: { x: 905, y: 378, layer: 1, rotation: 270 },
})) {
  const c = byDes[des];
  if (c) {
    await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), m);
    const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
    log.push(des + ' pins: ' + JSON.stringify((pins || []).map(p => ({ x: +p.x.toFixed(1), y: +p.y.toFixed(1), net: p.net }))));
  }
}

async function line(net, x1, y1, x2, y2, w) {
  try {
    await eda.pcb_PrimitiveLine.create(net, 1, x1, y1, x2, y2, w);
    log.push(`line ${net} (${x1},${y1})->(${x2},${y2}) w${w}: ok`);
  } catch (e) { log.push(`line ${net} (${x1},${y1})->(${x2},${y2}): ERR ${e.message}`); }
}
async function via(net, x, y) {
  try {
    await eda.pcb_PrimitiveVia.create(net, x, y, 12, 24);
    log.push(`via ${net} (${x},${y}): ok`);
  } catch (e) { log.push(`via ${net} (${x},${y}): ERR ${e.message}`); }
}

// ---- GNSS feed ----
// escape west along y1160 out of pad cluster, then diagonal into R15 east pad (2002,1065)
await line('GNSS_RF', 2073, 1160, 2018, 1160, 14);
await line('GNSS_RF', 2018, 1160, 2004, 1072, 14);
// antenna side: R15 west pad (1968,1065) -> feed pin edge -> vertical x1900 north to y1000 -> east stub into C22 ANT pad
await line('GNSS_RF_ANT', 1962, 1068, 1904, 1077, 14);
await line('GNSS_RF_ANT', 1904, 1077, 1900, 1002, 14);
await line('GNSS_RF_ANT', 1900, 1002, 1936, 1002, 14);
// C22 GND pad south (1940,1021): short stub east + via down
await line('GND', 1946, 1021, 1962, 1021, 10);
await via('GND', 1968, 1021);

// ---- 4G feed ----
// escape south from U2 pad (1579,1070)
await line('ANT4G', 1579, 1082, 1579, 1155, 14);
// diagonal SW around C18 west edge, then down to corridor y1265
await line('ANT4G', 1579, 1155, 1520, 1214, 14);
await line('ANT4G', 1520, 1214, 1520, 1265, 14);
// west corridor y1265
await line('ANT4G', 1520, 1265, 880, 1265, 14);
// north riser x880
await line('ANT4G', 880, 1265, 880, 460, 14);
// diagonal NE into L3 east pad (961.5,420)
await line('ANT4G', 880, 460, 950, 424, 14);
await line('ANT4G', 950, 424, 961, 420, 14);
// antenna side: L3 west pad (928.5,420) -> north to feed pad south edge
await line('ANT4G_ANT', 928, 412, 928, 340, 14);
await line('ANT4G_ANT', 928, 340, 930, 330, 14);
// shunt tap east to L4 ANT pad (1000,388.5)
await line('ANT4G_ANT', 928, 388, 992, 388, 14);
// L4 GND pad (1000,421.5): stub south + via
await line('GND', 1000, 428, 1000, 442, 10);
await via('GND', 1000, 448);
// C23 tap depends on measured pin positions - handled in pass 2
return log;
