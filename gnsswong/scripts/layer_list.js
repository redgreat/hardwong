const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
for (const k of Object.keys(eda.pcb_Layer)) out[k] = typeof eda.pcb_Layer[k];
let names = null;
try { names = await eda.pcb_Layer.getAllLayers(); } catch(e) { names = 'ERR '+e.message; }
try { if (!names) names = await eda.pcb_Layer.getLayerList(); } catch(e) {}
return { fns: out, names };
