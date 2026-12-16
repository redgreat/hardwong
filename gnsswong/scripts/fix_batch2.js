const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
for (const l of lines.filter(x => x.net === 'PMID')) {
  // L16 diagonal: extend backwards NW so it overshoots the via at (2335,1288)
  if (l.layer === 16 && Math.abs(l.startX - 2335) < 1.5 && Math.abs(l.startY - 1288) < 1.5) {
    await eda.pcb_PrimitiveLine.modify(l.primitiveId, { startX: 2329, startY: 1282 });
    out.diagExt = true;
  }
  // L2 x2482: start north of via (2482,838)
  if (l.layer === 2 && Math.abs(l.startX - 2482) < 1.5 && Math.abs(l.startY - 844) < 2) {
    await eda.pcb_PrimitiveLine.modify(l.primitiveId, { startY: 830 });
    out.l2Ext = true;
  }
}
// move GND stitch via further south away from VSYS vertical
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const gnd = vias.find(v => v.net === 'GND' && Math.abs(v.x - 2380) < 2 && Math.abs(v.y - 1185) < 2);
if (gnd) { await eda.pcb_PrimitiveVia.modify(gnd.primitiveId, { x: 2380, y: 1215 }); out.gndMoved = true; }
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
out.total = r.totalCount;
out.noConn = (r.violations || []).filter(v => /No Connection/i.test(v.errorType || '')).map(v => `@${Math.round(v.position.x)},${Math.round(v.position.y)}`);
out.viol = (r.violations || []).filter(v => !/No Connection|Track Error|Via Size|Differential/i.test(v.errorType || '')).map(v => `${v.errorType}|@${Math.round(v.position.x)},${Math.round(v.position.y)}`);
return out;
