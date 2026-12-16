const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const pours = (await eda.pcb_PrimitivePour.getAll()) || [];
const out = [];
for (const p of pours) {
  const poly = p.complexPolygon || p.getState_ComplexPolygon?.();
  out.push({
    id: p.primitiveId, layer: p.layer, net: p.net,
    fill: p.pourFillMethod, priority: p.pourPriority, lineWidth: p.lineWidth,
    poly: poly ? JSON.stringify(poly).slice(0, 1500) : null,
  });
}
return out;
