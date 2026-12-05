// GND copper pours on the bottom layer (2) and inner layer 1 (15). Antenna keep-outs are cut out of the pour:
// top strip (4G PCB antenna, y < 420) and the right side under the GNSS ceramic antenna (x > 2280, y < 1160). Units mil.
const W = 2700, H = 1950;
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const poly = () => eda.pcb_MathPolygon.createPolygon([0, 420, 'L', 2280, 420, 2280, 1160, 2700, 1160, 2700, H, 0, H, 0, 420]);
const res = {};
for (const layer of [2, 15]) {
  try {
    const p = await eda.pcb_PrimitivePour.create('GND', layer, poly(), undefined, 'GND', 0, undefined, false);
    res['L' + layer] = p ? 'ok' : 'null';
  } catch (e) { res['L' + layer] = 'ERR ' + e.message; }
}
const pours = await eda.pcb_PrimitivePour.getAll().catch(() => []);
res.pours = (pours || []).length;
return res;
