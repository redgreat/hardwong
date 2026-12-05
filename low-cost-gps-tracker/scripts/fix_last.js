const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();
// delete my conflicting via at 1137,808
const del = (vias || []).filter(v => Math.abs(v.x - 1137) < 6 && Math.abs(v.y - 808) < 6).map(v => v.primitiveId);
if (del.length) await eda.pcb_PrimitiveVia.delete(del);
out.delVia = del.length;
// survey candidate spots for the GND via along the stubs: (1011,856), (1100,808), (1070,830)
const busy = (x, y) => {
  for (const l of lines || []) { for (const [px, py] of [[l.startX, l.startY], [l.endX, l.endY]]) if (Math.abs(px - x) < 16 && Math.abs(py - y) < 16) return 'line@' + Math.round(px) + ',' + Math.round(py) + ' net=' + l.net; }
  for (const v of vias || []) { if (Math.abs(v.x - x) < 16 && Math.abs(v.y - y) < 16) return 'via@' + Math.round(v.x) + ',' + Math.round(v.y) + ' net=' + v.net; }
  return null;
};
const cands = [[1011, 856], [1100, 808], [1070, 830], [1059, 830], [1137, 830]];
out.check = cands.map(([x, y]) => x + ',' + y + ':' + (busy(x, y) || 'free'));
// place via at the first free spot, then join it to the stub cluster with a top track
const free = cands.find(([x, y]) => !busy(x, y));
if (free) {
  try {
    await eda.pcb_PrimitiveVia.create('GND', free[0], free[1], 12, 24);
    await eda.pcb_PrimitiveLine.create('GND', 1, 1059, 808, free[0], free[1], 8);
    out.fix = 'via@' + free;
  } catch (e) { out.fix = 'ERR ' + e.message; }
}
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
out.drc = { total: r.totalCount, items: (r.violations || []).slice(0, 12).map(v => `${v.ruleName}|${v.errorType}|L${v.layerIds}|@${Math.round(v.position.x)},${Math.round(v.position.y)}|${v.obj1Type}-${v.obj2Type}`) };
return out;
