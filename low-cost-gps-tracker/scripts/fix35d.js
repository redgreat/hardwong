const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = await eda.pcb_PrimitiveLine.getAll();
// Delete my earlier manual lines by segment midpoint proximity (bad leftovers)
const spots = [[2189, 1450], [2538, 1520], [1232, 430], [2500, 960], [2400, 1100], [2510, 1200]];
const ids = (lines || []).filter(l => {
  const p = l.getState_Polyline ? l.getState_Polyline() : l.polyline;
  if (!p) return false;
  for (let i = 0; i + 1 < p.length; i += 2) for (const [sx, sy] of spots) if (Math.abs(p[i] - sx) < 18 && Math.abs(p[i + 1] - sy) < 18) return true;
  return false;
}).map(l => ({ id: l.getState_PrimitiveId(), net: l.getState_Net ? l.getState_Net() : l.net, pts: (l.getState_Polyline ? l.getState_Polyline() : l.polyline) }));
out.found = ids;
if (ids.length) await eda.pcb_PrimitiveLine.delete(ids.map(i => i.id));
// Fix via-in-pad sizes: delete 10/20 pair, recreate 12/24
const vias = await eda.pcb_PrimitiveVia.getAll();
const vIds = (vias || []).filter(v => (Math.abs(v.getState_X() - 2189) < 4 && Math.abs(v.getState_Y() - 1413) < 4) || (Math.abs(v.getState_X() - 2538) < 4 && Math.abs(v.getState_Y() - 1557) < 4)).map(v => v.getState_PrimitiveId());
if (vIds.length) await eda.pcb_PrimitiveVia.delete(vIds);
try {
  await eda.pcb_PrimitiveVia.create('PMID', 2189, 1413, 12, 24);
  await eda.pcb_PrimitiveVia.create('PMID', 2538, 1557, 12, 24);
  out.pmidVias = 'resized 12/24';
} catch (e) { out.pmidVias = 'ERR ' + e.message; }
// Stub at 2453,1376: locate its net among all lines within 25mil
let stubNet = null, stubPts = null;
for (const l of lines || []) {
  const p = l.getState_Polyline ? l.getState_Polyline() : l.polyline;
  if (!p) continue;
  for (let i = 0; i + 1 < p.length; i += 2) if (Math.abs(p[i] - 2453) < 25 && Math.abs(p[i + 1] - 1376) < 25) { stubNet = l.getState_Net ? l.getState_Net() : l.net; stubPts = p.slice(0, 6); }
}
out.stubNet = stubNet; out.stubPts = stubPts;
// pad 2546,1327: identify owner component
const comps = await eda.pcb_PrimitiveComponent.getAll();
for (const c of comps || []) {
  const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
  for (const p of pins || []) if (Math.abs(p.x - 2546) < 6 && Math.abs(p.y - 1327) < 6) out.pad = c.getState_Designator() + '.' + p.padNumber + ' net=' + (p.getState_Net ? p.getState_Net() : p.net);
}
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
const grp = {};
for (const v of r.violations || []) { const k = v.ruleName + '|' + v.errorType; grp[k] = (grp[k] || 0) + 1; }
out.drc = { total: r.totalCount, groups: grp };
return out;
