const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
// Rebuild all copper pour regions so GND connections heal into the pours
try { out.rebuild = (await eda.pcb_PrimitivePour.rebuildAllCopperRegions()) ?? true; } catch (e) { out.rebuild = 'ERR ' + e.message; }
// Route PMID: U7.23 (2189,1413) -> C3.1 (2538,1557), top layer, 20mil for power
try {
  await eda.pcb_PrimitiveLine.create('PMID', 1, 2189, 1413, 2538, 1413, 20);
  await eda.pcb_PrimitiveLine.create('PMID', 1, 2538, 1413, 2538, 1557, 20);
  out.pmid = 'routed';
} catch (e) { out.pmid = 'ERR ' + e.message; }
// List GND pads that have no line endpoint near them (isolated GND candidates)
const lines = await eda.pcb_PrimitiveLine.getAll();
const pts = [];
for (const l of lines || []) { const p = l.getState_Polyline ? l.getState_Polyline() : l.polyline; if (p && p.length >= 2) pts.push([Math.round(p[0]), Math.round(p[1])], [Math.round(p[p.length - 2]), Math.round(p[p.length - 1])]); }
const near = (x, y, d) => pts.some(p => Math.abs(p[0] - x) < d && Math.abs(p[1] - y) < d);
const comps = await eda.pcb_PrimitiveComponent.getAll();
const iso = [];
for (const c of comps || []) {
  const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
  for (const p of pins || []) { if ((p.getState_Net ? p.getState_Net() : p.net) === 'GND' && !near(Math.round(p.x), Math.round(p.y), 15)) iso.push(c.getState_Designator() + '.' + p.padNumber + ' @' + Math.round(p.x) + ',' + Math.round(p.y) + ' L' + p.layer); }
}
out.isolatedGnd = iso;
return out;
