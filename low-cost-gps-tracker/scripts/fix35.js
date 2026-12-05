const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const pours = await eda.pcb_PrimitivePour.getAll();
const info = (pours || []).map(p => ({ id: p.getState_PrimitiveId(), layer: p.getState_Layer ? p.getState_Layer() : p.layer }));
const inner = info.filter(p => p.layer === 15).map(p => p.id);
if (inner.length) await eda.pcb_PrimitivePour.delete(inner);
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
// Check spacing around the manually added objects: PMID lines and the 3 GND vias
const lines = await eda.pcb_PrimitiveLine.getAll();
const pmid = (lines || []).filter(l => (l.getState_Net ? l.getState_Net() : l.net) === 'PMID').map(l => ({ id: l.getState_PrimitiveId(), w: l.getState_LineWidth ? l.getState_LineWidth() : l.lineWidth }));
return { deleted: inner.length, poursLeft: (await eda.pcb_PrimitivePour.getAll()).length, pmid };
