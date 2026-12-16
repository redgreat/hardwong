const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const v1 = vias.find(v => v.net === 'GND' && Math.abs(v.x - 905) < 1 && Math.abs(v.y - 338) < 1);
if (v1) { await eda.pcb_PrimitiveVia.modify(v1.primitiveId, { y: 348 }); out.v1 = 'y348'; }
const v2 = vias.find(v => v.net === 'GND' && Math.abs(v.x - 1080) < 1 && Math.abs(v.y - 490) < 1);
if (v2) { await eda.pcb_PrimitiveVia.modify(v2.primitiveId, { x: 1068 }); out.v2 = 'x1068'; }
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
out.total = r.totalCount;
out.spacing = (r.violations || []).filter(v => /Spacing/i.test(v.errorType || '')).map(v => `@${Math.round(v.position.x)},${Math.round(v.position.y)}`);
out.noConn = (r.violations || []).filter(v => /No Connection/i.test(v.errorType || '')).length;
return out;
