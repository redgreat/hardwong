const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const regs = await eda.pcb_PrimitiveRegion.getAll();
return (regs||[]).map(r => { const o={}; for (const k of Object.keys(r)) if (typeof r[k]!=='function'&&typeof r[k]!=='object') o[k]=r[k]; return o; });
