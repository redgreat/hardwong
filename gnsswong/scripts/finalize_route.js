const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const before = {
  lines: ((await eda.pcb_PrimitiveLine.getAll()) || []).length,
  vias: ((await eda.pcb_PrimitiveVia.getAll()) || []).length,
  pours: ((await eda.pcb_PrimitivePour.getAll()) || []).length,
};
const firstSave = await eda.pcb_Document.save().catch(e => 'ERR ' + e.message);
let rebuild = null;
try {
  const r = await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
  rebuild = { ok: true, resultType: Array.isArray(r) ? 'array' : typeof r, count: Array.isArray(r) ? r.length : undefined };
} catch (e) {
  rebuild = { ok: false, error: e.message };
}
const secondSave = await eda.pcb_Document.save().catch(e => 'ERR ' + e.message);
let pouredCount = null;
try { pouredCount = ((await eda.pcb_PrimitivePoured.getAll()) || []).length; } catch (e) {}
return {
  before,
  firstSave,
  rebuild,
  secondSave,
  after: {
    lines: ((await eda.pcb_PrimitiveLine.getAll()) || []).length,
    vias: ((await eda.pcb_PrimitiveVia.getAll()) || []).length,
    pours: ((await eda.pcb_PrimitivePour.getAll()) || []).length,
    pouredCount,
  },
};
