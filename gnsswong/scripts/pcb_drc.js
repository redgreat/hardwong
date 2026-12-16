const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const errs = await eda.pcb_Drc.check(false, true, false);
const list = Array.isArray(errs) ? errs : [];
const byType = {};
for (const e of list) { const k = (e.type ?? '?') + '|' + (e.rule ?? e.code ?? ''); byType[k] = (byType[k] || 0) + 1; }
const saved = await eda.pcb_Document.save().catch(e => 'ERR ' + e.message);
return { total: list.length, byType, sample: list.slice(0, 12).map(e => String(e.message ?? e.msg ?? JSON.stringify(e)).slice(0, 180)), saved: typeof saved === 'string' ? saved : (saved ?? null) };
