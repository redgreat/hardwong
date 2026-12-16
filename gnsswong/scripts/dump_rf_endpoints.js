// Extract exact pad coordinates for all RF path endpoints.
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
const want = ['U3', 'R15', 'C22', 'ANT1', 'U2', 'L3', 'C23', 'L4', 'ANT2', 'USB1', 'J1', 'U1'];
const out = {};
for (const c of comps) {
  const des = c.getState_Designator ? c.getState_Designator() : c.designator;
  if (!want.includes(des)) continue;
  const id = c.getState_PrimitiveId ? c.getState_PrimitiveId() : c.primitiveId;
  const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(id);
  out[des] = {
    x: c.getState_X(), y: c.getState_Y(), layer: c.getState_Layer ? c.getState_Layer() : c.layer,
    rot: c.getState_Rotation ? c.getState_Rotation() : c.rotation,
    pins: (pins || []).map(p => ({
      n: p.pinNumber ?? p.number ?? p.n,
      x: +p.x.toFixed(1), y: +p.y.toFixed(1),
      w: p.pad ? +Number(p.pad[1]).toFixed(1) : null, h: p.pad ? +Number(p.pad[2]).toFixed(1) : null,
      net: p.net || p.netName, shape: p.pad?.[0], layer: p.layer, hole: p.pad?.[4],
    })),
  };
}
return out;
