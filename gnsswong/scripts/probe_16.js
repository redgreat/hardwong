const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const regs = (await eda.pcb_PrimitiveRegion.getAll()) || [];
const detail = [];
for (const r of regs) {
  const o = {};
  for (const k of Object.keys(r)) if (typeof r[k] !== 'function') {
    try { const v = typeof r[k] === 'object' && r[k] !== null ? JSON.stringify(r[k]).slice(0,300) : r[k]; o[k] = v; } catch(e) {}
  }
  detail.push(o);
}
return detail;
