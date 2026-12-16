// Dump full layout state: components with pin pads and nets, for offline placement planning.
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
const out = [];
for (const c of comps) {
  const des = c.getState_Designator ? c.getState_Designator() : c.designator;
  const cid = c.getState_PrimitiveId ? c.getState_PrimitiveId() : (c.primitiveId || c.id);
  const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(cid).catch(() => null);
  const pinList = (pins || []).map(p => {
    const sh = p.getState_Pad ? p.getState_Pad() : p.pad;
    return {
      num: p.getState_Number ? p.getState_Number() : p.padNumber,
      net: p.getState_Net ? p.getState_Net() : p.net,
      x: p.getState_X ? p.getState_X() : p.x,
      y: p.getState_Y ? p.getState_Y() : p.y,
      w: Array.isArray(sh) ? sh[1] : undefined,
      h: Array.isArray(sh) ? sh[2] : undefined,
      layer: p.getState_LayerId ? p.getState_LayerId() : p.layer,
    };
  });
  out.push({
    des, cid,
    x: c.getState_X ? c.getState_X() : c.x,
    y: c.getState_Y ? c.getState_Y() : c.y,
    layer: c.getState_Layer ? c.getState_Layer() : c.layer,
    rot: c.getState_Rotation ? c.getState_Rotation() : c.rotation,
    fp: c.footprint && c.footprint.name,
    mpn: c.manufacturerId,
    pins: pinList,
  });
}
// also dump pours and board outline
const pours = (await eda.pcb_PrimitivePour.getAll().catch(() => [])) || [];
const polys = (await eda.pcb_PrimitivePolyline.getAll().catch(() => [])) || [];
return {
  comps: out,
  pours: pours.map(p => ({ id: p.getState_PrimitiveId ? p.getState_PrimitiveId() : p.primitiveId, layer: p.getState_Layer ? p.getState_Layer() : p.layer, net: p.getState_NetName ? p.getState_NetName() : p.netName })),
  outline: polys.filter(p => (p.getState_Layer ? p.getState_Layer() : p.layer) === 11).length,
};
