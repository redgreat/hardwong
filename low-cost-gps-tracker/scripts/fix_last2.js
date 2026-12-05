const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const vias = await eda.pcb_PrimitiveVia.getAll();
const lines = await eda.pcb_PrimitiveLine.getAll();
const delV = (vias || []).filter(v => Math.abs(v.x - 1100) < 6 && Math.abs(v.y - 808) < 6).map(v => v.primitiveId);
if (delV.length) await eda.pcb_PrimitiveVia.delete(delV);
const delL = (lines || []).filter(l => l.net === 'GND' && l.layer === 1 && Math.abs(l.startX - 1059) < 6 && Math.abs(l.startY - 808) < 6 && Math.abs(l.endX - 1100) < 6 && Math.abs(l.endY - 808) < 6).map(l => l.primitiveId);
if (delL.length) await eda.pcb_PrimitiveLine.delete(delL);
try { await eda.pcb_PrimitiveVia.create('GND', 1059, 808, 12, 24); out.fix = 'via-in-pad'; } catch (e) { out.fix = 'ERR ' + e.message; }
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
out.drc = { total: r.totalCount, items: (r.violations || []).slice(0, 12).map(v => `${v.ruleName}|${v.errorType}|L${v.layerIds}|@${Math.round(v.position.x)},${Math.round(v.position.y)}|${v.obj1Type}-${v.obj2Type}`) };
return out;
