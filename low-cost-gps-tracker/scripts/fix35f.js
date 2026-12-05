const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = await eda.pcb_PrimitiveLine.getAll();
// delete L16 orphan PMID track (midpoint ~2363,1490)
const del = (lines || []).filter(l => l.net === 'PMID' && l.layer === 16).map(l => l.primitiveId);
if (del.length) await eda.pcb_PrimitiveLine.delete(del);
out.delL16 = del.length;
// delete my via-in-pad pair (spacing vs neighbor pads)
const vias = await eda.pcb_PrimitiveVia.getAll();
const vDel = (vias || []).filter(v => (Math.abs(v.getState_X() - 2189) < 4 && Math.abs(v.getState_Y() - 1413) < 4) || (Math.abs(v.getState_X() - 2538) < 4 && Math.abs(v.getState_Y() - 1557) < 4)).map(v => v.getState_PrimitiveId());
if (vDel.length) await eda.pcb_PrimitiveVia.delete(vDel);
// Also delete L2 PMID tracks (reroute via L16 corridor instead: stub from pad down to 1460, vias, L16 link, stubs up)
const delL2 = (lines || []).filter(l => l.net === 'PMID' && l.layer === 2).map(l => l.primitiveId);
if (delL2.length) await eda.pcb_PrimitiveLine.delete(delL2);
out.delL2 = delL2.length;
// PMID: top stubs into the gap row, via, L16 link, via, stub to C3.1
try {
  await eda.pcb_PrimitiveLine.create('PMID', 1, 2189, 1413, 2189, 1447, 6);
  await eda.pcb_PrimitiveVia.create('PMID', 2189, 1447, 10, 20);
  await eda.pcb_PrimitiveLine.create('PMID', 16, 2189, 1447, 2538, 1447, 10);
  await eda.pcb_PrimitiveVia.create('PMID', 2538, 1447, 10, 20);
  await eda.pcb_PrimitiveLine.create('PMID', 1, 2538, 1447, 2538, 1557, 6);
  out.pmid = 'L16 corridor';
} catch (e) { out.pmid = 'ERR ' + e.message; }
// ANT2 stubs: vias at stub ends into L15 pour (after recreation below)
// Move GND pour from bottom to inner1 (L15): delete L2 pour, create on L15
const pours = await eda.pcb_PrimitivePour.getAll();
const pIds = (pours || []).map(p => p.getState_PrimitiveId());
if (pIds.length) await eda.pcb_PrimitivePour.delete(pIds);
const W = 2700, H = 1950, top = 430;
const poly = eda.pcb_MathPolygon.createPolygon([0, top, 'L', W - 420, top, W - 420, 1220, W, 1220, W, H, 0, H, 0, top]);
await eda.pcb_PrimitivePour.create('GND', 15, poly, 'solid', false, 'GND', 0, 10, false);
// vias at the two ANT2 GND stub ends
try {
  await eda.pcb_PrimitiveVia.create('GND', 1232, 465, 12, 24);
  await eda.pcb_PrimitiveVia.create('GND', 1304, 490, 12, 24);
  out.stubs = 'vias ok';
} catch (e) { out.stubs = 'ERR ' + e.message; }
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
const grp = {};
for (const v of r.violations || []) { const k = v.ruleName + '|' + v.errorType; grp[k] = (grp[k] || 0) + 1; }
out.drc = { total: r.totalCount, groups: grp, items: (r.violations || []).slice(0, 25).map(v => `${v.ruleName}|${v.errorType}|L${v.layerIds}|@${Math.round(v.position.x)},${Math.round(v.position.y)}|${v.obj1Type}-${v.obj2Type}`) };
return out;
