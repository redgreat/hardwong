const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
// find layers: board outline usually on layer "BoardOutline" id varies; scan lines without nets on mech layers
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const byLayer = {};
for (const l of lines) byLayer[l.layer] = (byLayer[l.layer]||0)+1;
let boarder = null;
try { boarder = await eda.pcb_Document.getBoardSize ? await eda.pcb_Document.getBoardSize() : null; } catch(e) {}
let doc = {};
for (const k of Object.keys(eda.pcb_Document)) doc[k]=typeof eda.pcb_Document[k];
return { byLayer, boarder, docFns: doc };
