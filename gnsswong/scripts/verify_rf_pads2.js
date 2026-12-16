// Verify pad nets spatially around RF components.
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
const allPads = (await eda.pcb_PrimitivePad.getAll()) || [];
const targets = { ANT1: 520, ANT2: 300, R15: 60, C21: 80, C22: 60, C23: 60, L3: 60, L4: 60 };
const out = {};
for (const c of comps) {
  const des = c.designator;
  if (!(des in targets)) continue;
  const r = targets[des];
  const pads = allPads.filter(p => Math.abs(p.x - c.x) <= r && Math.abs(p.y - c.y) <= r)
    .map(p => ({ num: p.padNumber, net: p.net, x: Math.round(p.x * 10) / 10, y: Math.round(p.y * 10) / 10, layer: p.layer, dx: Math.round((p.x - c.x) * 10) / 10, dy: Math.round((p.y - c.y) * 10) / 10 }));
  out[des] = { cx: c.x, cy: c.y, layer: c.layer, pads };
}
return out;
