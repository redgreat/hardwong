const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const lines = await eda.pcb_PrimitiveLine.getAll();
const nets = {};
const pts = [];
for (const l of lines || []) { const n = l.getState_Net ? l.getState_Net() : l.net; nets[n] = (nets[n] || 0) + 1; const p = l.getState_Polyline ? l.getState_Polyline() : l.polyline; if (p && p.length >= 2) pts.push([Math.round(p[0]), Math.round(p[1])], [Math.round(p[p.length - 2]), Math.round(p[p.length - 1])]); }
const near = (x, y, d) => pts.some(p => Math.abs(p[0] - x) < d && Math.abs(p[1] - y) < d);
const comps = await eda.pcb_PrimitiveComponent.getAll();
const iso = [];
for (const c of comps || []) {
  const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
  for (const p of pins || []) { if ((p.getState_Net ? p.getState_Net() : p.net) === 'GND' && !near(Math.round(p.x), Math.round(p.y), 15)) iso.push(c.getState_Designator() + '.' + p.padNumber + ' @' + Math.round(p.x) + ',' + Math.round(p.y) + ' L' + p.layer); }
}
return { pmidLines: nets.PMID || 0, isolatedGnd: iso.slice(0, 12) };
