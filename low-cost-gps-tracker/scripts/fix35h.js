const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();
const boxes = [[2145, 1420, 2230, 1480], [2500, 1430, 2560, 1510]];
const inBox = (x, y) => boxes.some(([x0, y0, x1, y1]) => x > x0 && x < x1 && y > y0 && y < y1);
const delL = (lines || []).filter(l => inBox(l.startX, l.startY) || inBox(l.endX, l.endY)).map(l => l.primitiveId);
const delV = (vias || []).filter(v => inBox(v.x, v.y)).map(v => v.primitiveId);
try { if (delL.length) await eda.pcb_PrimitiveLine.delete(delL); } catch (e) { out.e1 = e.message; }
try { if (delV.length) await eda.pcb_PrimitiveVia.delete(delV); } catch (e) { out.e2 = e.message; }
out.cleared = { lines: delL.length, vias: delV.length };
try {
  await eda.pcb_PrimitiveLine.create('PMID', 1, 2189, 1413, 2189, 1448, 8);
  await eda.pcb_PrimitiveVia.create('PMID', 2189, 1448, 12, 24);
  await eda.pcb_PrimitiveLine.create('PMID', 16, 2189, 1448, 2538, 1448, 10);
  await eda.pcb_PrimitiveVia.create('PMID', 2538, 1448, 12, 24);
  await eda.pcb_PrimitiveLine.create('PMID', 1, 2538, 1448, 2538, 1557, 8);
  out.pmid = 'ok';
} catch (e) { out.pmid = 'ERR ' + e.message; }
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
const grp = {};
for (const v of r.violations || []) { const k = v.ruleName + '|' + v.errorType; grp[k] = (grp[k] || 0) + 1; }
out.drc = { total: r.totalCount, groups: grp, items: (r.violations || []).slice(0, 30).map(v => `${v.ruleName}|${v.errorType}|L${v.layerIds}|@${Math.round(v.position.x)},${Math.round(v.position.y)}|${v.obj1Type}-${v.obj2Type}`) };
return out;
