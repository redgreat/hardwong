const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const lines = await eda.pcb_PrimitiveLine.getAll();
const out = { pmid: [], gndLines: [] };
for (const l of lines || []) {
  const net = l.getState_Net ? l.getState_Net() : l.net;
  if (net === 'PMID') out.pmid.push({ id: l.getState_PrimitiveId(), pts: (l.getState_Polyline ? l.getState_Polyline() : l.polyline) });
  if (net === 'GND' && out.gndLines.length < 8) { const pts = l.getState_Polyline ? l.getState_Polyline() : l.polyline; if (pts) out.gndLines.push({ id: l.getState_PrimitiveId(), from: pts.slice(0, 2) }); }
}
// Pads on PMID net: find via U7 pins
const comps = await eda.pcb_PrimitiveComponent.getAll();
for (const c of comps || []) {
  const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
  for (const p of pins || []) { if ((p.getState_Net ? p.getState_Net() : p.net) === 'PMID') out.pmidPads = out.pmidPads || []; if ((p.getState_Net ? p.getState_Net() : p.net) === 'PMID') out.pmidPads.push(c.getState_Designator() + '.' + p.padNumber + ' @' + Math.round(p.x) + ',' + Math.round(p.y)); }
}
return out;
