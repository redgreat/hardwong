const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const strs = await eda.pcb_PrimitiveString.getAll();
return (strs||[]).map(s => ({ id: s.primitiveId, layer: s.layer, x: Math.round(s.x), y: Math.round(s.y), text: s.text || s.content || s.str, size: s.textHeight || s.size }));
