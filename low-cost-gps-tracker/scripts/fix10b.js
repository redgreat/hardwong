const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = await eda.pcb_PrimitiveLine.getAll();
// remove my diagonal REGN line
const diag = (lines || []).filter(l => l.net === 'REGN' && l.layer === 1 && (Math.abs(l.startX - 2208) < 8 && Math.abs(l.startY - 1413) < 8 || Math.abs(l.endX - 2208) < 8 && Math.abs(l.endY - 1413) < 8)).map(l => l.primitiveId);
if (diag.length) await eda.pcb_PrimitiveLine.delete(diag);
out.diagDel = diag.length;
// REGN via at (2208,1445) inside cleared zone + bottom track to the existing L2 segment endpoint (1887,1472)
try {
  await eda.pcb_PrimitiveLine.create('REGN', 1, 2208, 1413, 2208, 1445, 6);
  await eda.pcb_PrimitiveVia.create('REGN', 2208, 1445, 12, 24);
  await eda.pcb_PrimitiveLine.create('REGN', 2, 2208, 1445, 1887, 1445, 8);
  await eda.pcb_PrimitiveLine.create('REGN', 2, 1887, 1445, 1887, 1472, 8);
  out.regn = 'ok';
} catch (e) { out.regn = 'ERR ' + e.message; }
// check pour fills structure for island handling
const pours = await eda.pcb_PrimitivePour.getAll();
const p0 = (pours || [])[0];
out.pourKeys = p0 ? Object.keys(p0).filter(k => /fill|silo|region|island|state/i.test(k)).slice(0, 20) : null;
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
const grp = {};
for (const v of r.violations || []) { const k = v.ruleName + '|' + v.errorType; grp[k] = (grp[k] || 0) + 1; }
out.drc = { total: r.totalCount, groups: grp, items: (r.violations || []).slice(0, 15).map(v => `${v.ruleName}|${v.errorType}|L${v.layerIds}|@${Math.round(v.position.x)},${Math.round(v.position.y)}|${v.obj1Type}-${v.obj2Type}`) };
return out;
