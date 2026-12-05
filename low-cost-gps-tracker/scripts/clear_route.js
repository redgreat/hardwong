const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const r = await eda.pcb_Document.clearRouting();
const lines = await eda.pcb_PrimitiveLine.getAll();
return { cleared: r ?? null, tracks: (lines || []).length };
