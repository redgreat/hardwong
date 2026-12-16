const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
for (const k of Object.keys(eda)) if (/text|Text/.test(k)) out[k] = typeof eda[k];
// try common getters
const tries = {};
for (const fn of ['pcb_PrimitiveText','pcb_PrimitiveSilkscreenText']) {
  if (eda[fn]) { try { const r = await eda[fn].getAll(); tries[fn] = (r||[]).length; } catch(e){ tries[fn]='ERR '+e.message; } }
}
return { keys: Object.keys(out), tries };
