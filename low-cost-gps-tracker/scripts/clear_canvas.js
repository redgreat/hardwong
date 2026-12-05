// Remove every wire and component on the schematic page (used before a clean rebuild).
const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
const pg = (pages || []).find(p => p.name === 'P1' && p.parentSchematicUuid === 'b402dfb684414985');
if (pg) await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.sch_Document.waitForAllDocsConsistent();
const ws = await eda.sch_PrimitiveWire.getAll();
const wIds = (ws || []).map(w => w.primitiveId).filter(Boolean);
const dw = wIds.length ? await eda.sch_PrimitiveWire.delete(wIds) : null;
const cs = await eda.sch_PrimitiveComponent.getAll();
const cIds = (cs || []).map(c => c.getState_PrimitiveId?.() ?? c.primitiveId).filter(Boolean);
const dc = cIds.length ? await eda.sch_PrimitiveComponent.delete(cIds) : null;
await eda.sch_Document.waitForAllDocsConsistent();
const ws2 = await eda.sch_PrimitiveWire.getAll();
const cs2 = await eda.sch_PrimitiveComponent.getAll();
return { wires: wIds.length, comps: cIds.length, dw: dw ?? null, dc: dc ?? null, after: { wires: (ws2 || []).length, comps: (cs2 || []).length } };
