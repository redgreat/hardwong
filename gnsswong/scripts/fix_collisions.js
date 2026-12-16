// Fix real collisions found in the RF-era layout:
// C21 too close to J1 shell -> east; C14 under U1 module body -> south of body edge;
// L4 overlaps U2 north edge -> north; C18 too close to U3 castellated pads -> west.
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
const byDes = {};
for (const c of comps) byDes[c.getState_Designator ? c.getState_Designator() : c.designator] = c;
const changes = {
  C21: { x: 530, y: 1485, layer: 2, rotation: 0 },
  C14: { x: 1725, y: 960, layer: 1, rotation: 0 },
  L4: { x: 1000, y: 450, layer: 1, rotation: 90 },
  C18: { x: 1585, y: 1180, layer: 1, rotation: 0 },
};
const res = {};
for (const [des, m] of Object.entries(changes)) {
  const c = byDes[des];
  if (!c) { res[des] = 'MISSING'; continue; }
  const id = c.getState_PrimitiveId ? c.getState_PrimitiveId() : (c.primitiveId || c.id);
  try { await eda.pcb_PrimitiveComponent.modify(id, m); res[des] = 'ok'; }
  catch (e) { res[des] = 'ERR ' + e.message; }
}
return res;
